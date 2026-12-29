"""Independent metric arithmetic. Does not import production metric code."""
import numpy as np
from scipy.stats import rankdata

NAMES=['auc','gini','ks','brier','predicted','observed','gap']

def direct(y,p,w=None):
    y=np.asarray(y);p=np.asarray(p);w=np.ones(len(y)) if w is None else np.asarray(w,float)
    total=w.sum();bad=np.dot(w,y);good=total-bad
    r=np.full(7,np.nan)
    if not total:return r
    r[3]=np.dot(w,(y-p)**2)/total;r[4]=np.dot(w,p)/total;r[5]=bad/total;r[6]=r[4]-r[5]
    if not bad or not good:return r
    order=np.argsort(p,kind='stable');scores=p[order];ys=y[order];ws=w[order]
    ends=np.r_[np.flatnonzero(np.diff(scores)),len(scores)-1]
    starts=np.r_[0,ends[:-1]+1]
    ev=np.add.reduceat(ws*ys,starts);no=np.add.reduceat(ws*(1-ys),starts)
    rank=(np.cumsum(no)-no/2)
    r[0]=np.dot(ev,rank)/(bad*good);r[1]=2*r[0]-1
    r[2]=np.max(np.abs(np.cumsum(ev)/bad-np.cumsum(no)/good))
    return r

def independent_draws(M=12,B=1000):
    rng=np.random.Generator(np.random.PCG64(82026))
    samples=rng.integers(0,M,size=(B,M))
    return (samples[:,:,None]==np.arange(M)[None,None,:]).sum(axis=1)

def bootstrap(y,p,months,weights):
    """Descending weighted-rank/ECDF implementation, independent of production grouping."""
    M=weights.shape[1];order=np.argsort(-p,kind='stable')
    s=p[order];yy=y[order];mm=months[order]
    starts=np.r_[0,np.flatnonzero(np.diff(s))+1]
    # independently sum event/nonevent month indicators in descending score groups
    event=np.add.reduceat((mm[:,None]==np.arange(M))*yy[:,None],starts,axis=0).astype(float)
    nonevent=np.add.reduceat((mm[:,None]==np.arange(M))*(1-yy[:,None]),starts,axis=0).astype(float)
    ec=np.cumsum(event,axis=0);nc=np.cumsum(nonevent,axis=0)
    event_total=event.sum(axis=0);non_total=nonevent.sum(axis=0)
    n=event_total+non_total
    sums=np.array([np.bincount(months,weights=(y-p)**2,minlength=M),np.bincount(months,weights=p,minlength=M)])
    N=weights@n;E=weights@event_total;G=weights@non_total
    out=np.full((len(weights),7),np.nan);valid=(E>0)&(G>0);nonempty=N>0
    out[nonempty,3:5]=(weights@sums.T)[nonempty]/N[nonempty,None]
    out[nonempty,5]=E[nonempty]/N[nonempty];out[:,6]=out[:,4]-out[:,5]
    # AUC counts higher-scored events against each descending nonevent group.
    K=(ec-.5*event).T@nonevent
    numerator=((weights@K)*weights).sum(axis=1)
    out[valid,0]=numerator[valid]/(E[valid]*G[valid]);out[valid,1]=2*out[valid,0]-1
    ids=np.flatnonzero(valid)
    for start in range(0,len(ids),16):
        ix=ids[start:start+16];m=weights[ix].T
        out[ix,2]=np.max(np.abs(ec@(m/E[ix])-nc@(m/G[ix])),axis=0)
    return out

def approval(X,F,scenario,seed,period_index,statistics,intercepts,cutoff):
    def z(name,values):
        center,scale,_=statistics[name];values=np.asarray(values,float)
        return np.where(np.isfinite(values),np.maximum(-3,np.minimum(3,(values-center)/scale)),0)
    risk=.45*z('dti',X.dti)+.25*z('revol_util',X.revol_util)+.15*z('inq_last_6mths',X.inq_last_6mths)-.15*z('log_income',X.log_income)
    if scenario=='s2':risk=risk-.75*z('F',F)
    if scenario=='hard':return risk<=cutoff
    probability=.05+.90/(1+np.exp(-(intercepts[scenario]-risk)))
    uniforms=np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed,period_index]))).uniform(size=len(X))
    return uniforms<=probability
