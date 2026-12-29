"""Training-only registered selection, propensity and four scorecards."""
import copy
import hashlib
import pickle
import warnings
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.exceptions import ConvergenceWarning

NUM=['log_income','dti','emp_years','credit_age_months','delinq_2yrs','inq_last_6mths','open_acc','pub_rec','log_revol_bal','revol_util','total_acc','open_to_total_ratio']
CAT=['home_ownership','purpose']; FEATURES=NUM+CAT
PERIODS=['train','tune','calibration','policy','holdout']
SEEDS=list(range(1001,1021)); GRID=[.01,.1,1.,10.]

def schema(X):
    if list(X)!=FEATURES:raise ValueError('Exact Protocol A schema required')

def fingerprint(obj):return hashlib.sha256(pickle.dumps(obj,protocol=5)).hexdigest()

def logistic(X,y,C=1.,w=None):
    if len(np.unique(y))!=2:raise ValueError('Required two-class view absent')
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        return LogisticRegression(C=C,penalty='l2',solver='lbfgs',max_iter=2000,tol=1e-8).fit(X,y,sample_weight=w)

class Selection:
    def fit(self,X,F):
        schema(X);self.stats={}
        for k,v in list((c,X[c].to_numpy(float)) for c in ['dti','revol_util','inq_last_6mths','log_income'])+[('F',np.asarray(F,float))]:
            v=v[np.isfinite(v)]
            m=float(np.median(v)) if len(v) else 0.
            s=float(np.quantile(v,.75)-np.quantile(v,.25)) if len(v) else 1.
            self.stats[k]=(m,s if s else 1.,not len(v))
        self.alpha={}
        for scenario in ['s1','s2']:
            r=self.risk(X,F,scenario);lo,hi=-40.,40.
            assert (.05+.9*expit(lo-r)).mean()<.6<(.05+.9*expit(hi-r)).mean()
            for _ in range(200):
                mid=(lo+hi)/2;value=(.05+.9*expit(mid-r)).mean()
                if abs(value-.6)<=1e-12:break
                if value<.6:lo=mid
                else:hi=mid
            else:raise ValueError('Intercept did not converge')
            self.alpha[scenario]=mid
        self.cut=float(np.quantile(self.risk(X,F,'s1'),.6,method='higher'))
        return self
    def z(self,k,v):
        m,s,_=self.stats[k];v=np.asarray(v,float)
        return np.where(np.isfinite(v),np.clip((v-m)/s,-3,3),0)
    def risk(self,X,F,scenario):
        schema(X)
        r=.45*self.z('dti',X.dti)+.25*self.z('revol_util',X.revol_util)+.15*self.z('inq_last_6mths',X.inq_last_6mths)-.15*self.z('log_income',X.log_income)
        return r-.75*self.z('F',F) if scenario=='s2' else r
    def probability(self,X,F,scenario):
        r=self.risk(X,F,scenario)
        return (r<=self.cut).astype(float) if scenario=='hard' else .05+.9*expit(self.alpha[scenario]-r)
    def approve(self,X,F,scenario,seed,period):
        p=self.probability(X,F,scenario)
        if scenario=='hard':return p.astype(bool)
        u=np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed,PERIODS.index(period)]))).random(len(X))
        return u<=p

class Bins:
    def fit(self,X):
        schema(X);self.spec={}
        for k in NUM:
            a=X[k].to_numpy(float);a=a[np.isfinite(a)]
            cuts=np.unique(np.quantile(a,[.2,.4,.6,.8])) if len(a) else np.array([])
            if len(a):cuts=cuts[(cuts>a.min())&(cuts<a.max())]
            self.spec[k]=('numeric',cuts,len(cuts)+2)
        for k in CAT:
            s=X[k].dropna().astype(str);known=sorted(s.value_counts()[lambda n:n>=100].index)
            self.spec[k]=('categorical',known,len(known)+2)
        return self
    def codes(self,X):
        schema(X);cols=[]
        for k in FEATURES:
            kind,spec,K=self.spec[k]
            if kind=='numeric':
                a=X[k].to_numpy(float);v=np.searchsorted(spec,a,side='right');v[~np.isfinite(a)]=K-1
            else:
                mapping={v:i for i,v in enumerate(spec)}
                v=X[k].astype('object').map(lambda a:K-2 if pd.isna(a) else mapping.get(str(a),K-1)).to_numpy(int)
            cols.append(v)
        return np.column_stack(cols)

class Woe:
    def fit(self,bins,X,y,w=None):
        self.bins=copy.deepcopy(bins);code=bins.codes(X);y=np.asarray(y,int)
        w=np.ones(len(y)) if w is None else np.asarray(w,float)
        self.maps=[];self.counts=[]
        for j,k in enumerate(FEATURES):
            K=bins.spec[k][2];bad=np.bincount(code[:,j],weights=w*y,minlength=K);good=np.bincount(code[:,j],weights=w*(1-y),minlength=K)
            values=np.log(((good+.5)/(good.sum()+.5*K))/((bad+.5)/(bad.sum()+.5*K)))
            values[(bad+good)==0]=0
            self.maps.append(values);self.counts.append((good,bad))
        return self
    def transform(self,X):
        codes=self.bins.codes(X)
        return np.column_stack([v[codes[:,i]] for i,v in enumerate(self.maps)])

class Propensity:
    def fit(self,X,A):
        schema(X);self.median=np.array([float(X[k].median()) if X[k].notna().any() else 0 for k in NUM])
        self.groups=Bins().fit(X);self.scaler=StandardScaler().fit(self.numeric(X))
        self.model=logistic(self.transform(X),A)
        return self
    def numeric(self,X):
        a=X[NUM].to_numpy(float);missing=~np.isfinite(a)
        return np.column_stack([np.where(missing,self.median,a),missing.astype(float)])
    def transform(self,X):
        schema(X);parts=[self.scaler.transform(self.numeric(X))]
        codes=self.groups.codes(X)
        for j,k in enumerate(CAT,start=len(NUM)):
            K=self.groups.spec[k][2]
            parts.append(np.eye(K)[codes[:,j]])
        return np.column_stack(parts)
    def predict(self,X):return self.model.predict_proba(self.transform(X))[:,1]
    def weights(self,X):return np.minimum(1/np.clip(self.predict(X),.01,.99),20)

@dataclass
class Labels:
    indices:np.ndarray
    y:np.ndarray

class Vault:
    def __init__(self,outcomes,source='accepted'):
        if source!='accepted':raise PermissionError('Genuine rejected source forbidden')
        self.__outcomes={p:v if callable(v) else np.array(v,int) for p,v in outcomes.items()};self.events=[];self.lock=None
    def view(self,period,approved=None,role='selected'):
        if period=='holdout':
            if role!='evaluation' or self.lock is None:raise PermissionError('Final labels require global lock')
        elif role=='evaluation':
            if self.lock is None:raise PermissionError('Evaluation labels require global lock')
        elif role not in ['selected','benchmark']:raise PermissionError('Unknown label role')
        outcomes=self.__outcomes[period]() if callable(self.__outcomes[period]) else self.__outcomes[period]
        if role=='selected':
            if approved is None:raise PermissionError('Approved mask required')
            indices=np.flatnonzero(approved)
        else:indices=np.arange(len(outcomes))
        self.events.append(dict(period=period,role=role,rows=len(indices)))
        return Labels(indices,outcomes[indices].copy())
    def forbidden_request(self,period,indices,approved):
        if not np.asarray(approved)[indices].all():raise PermissionError('Rejected outcome access blocked')
        return self.view(period,approved)
    def unlock(self,lock):
        if not lock or lock.get('complete') is not True:raise PermissionError('Incomplete global lock')
        self.lock=copy.deepcopy(lock)

@dataclass
class Scorecard:
    woe:Woe
    model:object
    C:float
    calibrator:object
    tuning:dict
    def raw(self,X):return self.model.predict_proba(self.woe.transform(X))[:,1]
    def predict(self,X):
        z=logit(np.clip(self.raw(X),1e-6,1-1e-6)).reshape(-1,1)
        return self.calibrator.predict_proba(z)[:,1]

def choose(woe,Xt,y,Xu,yu,w=None,wu=None,fuzzy=None):
    Z=woe.transform(Xt);V=woe.transform(Xu)
    if fuzzy is not None:
        approved,q=fuzzy;ia=np.flatnonzero(approved);ir=np.flatnonzero(~approved)
        Z=np.concatenate([Z[ia],Z[ir],Z[ir]])
        y=np.concatenate([y,np.ones(len(ir),int),np.zeros(len(ir),int)])
        w=np.concatenate([np.ones(len(ia)),q[ir],1-q[ir]])
    candidates=[];scores={}
    for C in GRID:
        model=logistic(Z,y,C,w);p=model.predict_proba(V)[:,1]
        score=float(np.average((p-yu)**2,weights=wu));scores[C]=score;candidates.append((score,C,model))
    _,C,model=min(candidates,key=lambda item:(item[0],item[1]))
    return Scorecard(woe,model,C,None,scores)

def calibrate(card,X,y,w=None):
    z=logit(np.clip(card.raw(X),1e-6,1-1e-6)).reshape(-1,1)
    card.calibrator=logistic(z,y,10000.,w)
    return card

def fit_selected(X,views,A):
    """No vault or full label vector is accepted by this modeling entry point."""
    for p in ['train','tune','calibration']:
        assert np.array_equal(views[p].indices,np.flatnonzero(A[p]))
    t,u,c=[views[p] for p in ['train','tune','calibration']]
    T=X['train'].iloc[t.indices];U=X['tune'].iloc[u.indices];C=X['calibration'].iloc[c.indices]
    propensity=Propensity().fit(X['train'],A['train'])
    bins=Bins().fit(T);woe=Woe().fit(bins,T,t.y)
    m2=choose(woe,T,t.y,U,u.y)
    raw_weights={p:propensity.weights(X[p].iloc[views[p].indices]) for p in ['train','tune','calibration']}
    weights={p:w/w.mean() for p,w in raw_weights.items()}
    m3=choose(Woe().fit(bins,T,t.y,weights['train']),T,t.y,U,u.y,weights['train'],weights['tune'])
    q=np.clip(m2.raw(X['train']),1e-6,1-1e-6)
    m4=choose(copy.deepcopy(woe),X['train'],t.y,U,u.y,fuzzy=(A['train'],q))
    for card,k in [(m2,2),(m3,3),(m4,4)]:calibrate(card,C,c.y,weights['calibration'] if k==3 else None)
    return {2:m2,3:m3,4:m4},propensity,q

def fit_benchmark(X,views):
    t,u,c=[views[p] for p in ['train','tune','calibration']]
    for p in ['train','tune','calibration']:assert len(views[p].indices)==len(X[p])
    T=X['train'];woe=Woe().fit(Bins().fit(T),T,t.y)
    return calibrate(choose(woe,T,t.y,X['tune'],u.y),X['calibration'],c.y)
