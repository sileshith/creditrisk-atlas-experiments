"""Explicitly made-up fixtures exercise the actual registered experiment code."""
import copy
import pickle
import numpy as np
import pandas as pd
import pytest
from scipy.special import expit
from src.partc.core import (FEATURES,NUM,PERIODS,SEEDS,Selection,Vault,Bins,Woe,Propensity,fit_selected,fit_benchmark,fingerprint,logistic)
from src.partc.metrics import all_metrics,draws,point
from src.partc.verify import direct,bootstrap,independent_draws


def fixture(seed=7001,n=500):
    rng=np.random.default_rng(seed);X={};F={};Y={}
    for period in PERIODS:
        frame=pd.DataFrame({k:rng.normal(size=n) for k in NUM})
        frame['dti']=rng.uniform(0,40,n);frame['log_income']=rng.normal(11,1,n)
        frame['revol_util']=rng.uniform(0,120,n);frame['inq_last_6mths']=rng.integers(0,10,n)
        frame['home_ownership']=np.where(np.arange(n)%2,'RENT','MORTGAGE');frame['purpose']='credit_card'
        frame.loc[::9,'dti']=np.nan;frame.loc[::11,'purpose']=None
        X[period]=frame[FEATURES];F[period]=rng.uniform(600,800,n)
        Y[period]=(rng.random(n)<expit(-1+frame.dti.fillna(20)/40)).astype(int)
    selection=Selection().fit(X['train'],F['train'])
    A={p:selection.approve(X[p],F[p],'s1',1001,p) for p in PERIODS}
    return X,F,Y,selection,A

def fit(X,Y,A):
    vault=Vault(Y);views={p:vault.view(p,A[p]) for p in PERIODS[:-1]}
    result=fit_selected(X,views,A)
    assert all(e['period']!='holdout' for e in vault.events)
    return result,vault


def test_ingestion_vault_boundary_and_positive_control():
    X,F,Y,s,A=fixture();v=Vault(Y)
    assert len(v.view('train',A['train']).y)==A['train'].sum()
    with pytest.raises(PermissionError):v.view('holdout',role='benchmark')
    with pytest.raises(PermissionError):v.view('train')
    with pytest.raises(PermissionError):v.forbidden_request('train',np.flatnonzero(~A['train']),A['train'])
    with pytest.raises(PermissionError):Vault(Y,source='rejected')
    with pytest.raises(PermissionError):v.unlock({'complete':False})
    v.unlock({'complete':True});assert len(v.view('holdout',role='evaluation').y)==len(Y['holdout'])


def test_actual_hidden_label_and_final_label_perturbation():
    X,F,Y,s,A=fixture();original,v=fit(X,Y,A)
    for mode in ['complement','permutation']:
        changed=copy.deepcopy(Y)
        for p in PERIODS:
            hidden=np.flatnonzero(~A[p]);changed[p][hidden]=1-changed[p][hidden] if mode=='complement' else np.random.default_rng(7002).permutation(changed[p][hidden])
        changed['holdout']=1-Y['holdout']
        other,_=fit(X,changed,A)
        assert fingerprint(original)==fingerprint(other)
    p=original[0][2].predict(X['holdout'])
    assert point(Y['holdout'],p)['brier']!=point(1-Y['holdout'],p)['brier']


def test_frozen_preprocessing_and_fico_exclusion():
    X,F,Y,s,A=fixture();result,_=fit(X,Y,A);cards,prop,q=result
    changed=copy.deepcopy(X)
    for period in PERIODS[1:]:changed[period]['dti']=np.nan;changed[period]['purpose']='__UNSEEN__'
    before=fingerprint((s,[c.woe for c in cards.values()],prop))
    for p in PERIODS[1:]:
        for card in cards.values():card.predict(changed[p])
        prop.predict(changed[p])
    assert fingerprint((s,[c.woe for c in cards.values()],prop))==before
    assert fingerprint(Bins().fit(pd.concat([X['train'],changed['tune']])) )!=fingerprint(Bins().fit(X['train']))
    for obj in [Bins(),Propensity()]:
        with pytest.raises(ValueError):
            if isinstance(obj,Propensity):obj.fit(X['train'].assign(fico_mid=700),A['train'])
            else:obj.fit(X['train'].assign(fico_mid=700))
    altered=copy.deepcopy(F);altered['train']+=100
    assert not np.array_equal(s.probability(X['train'],F['train'],'s2'),s.probability(X['train'],altered['train'],'s2'))
    other,_=fit(X,Y,A);assert fingerprint(other)==fingerprint(result)


def test_selection_monotonicity_coupling_and_weights():
    X,F,Y,s,A=fixture()
    assert len(SEEDS)==20 and SEEDS==list(range(1001,1021))
    for scenario in ['s1','s2']:
        p=s.probability(X['train'],F['train'],scenario)
        assert abs(p.mean()-.6)<1e-12 and np.all((p>=.05)&(p<=.95))
        changed=X['train'].copy();changed.dti=changed.dti+5
        assert np.all(s.probability(changed,F['train'],scenario)<=p+1e-15)
        uniforms=np.random.Generator(np.random.PCG64(np.random.SeedSequence([1001,0]))).random(len(p))
        assert np.array_equal(s.approve(X['train'],F['train'],scenario,1001,'train'),uniforms<=p)
    assert np.array_equal(s.approve(X['train'],F['train'],'hard',1001,'train'),s.approve(X['train'],F['train'],'hard',1020,'train'))
    hard=s.probability(X['train'],F['train'],'hard');assert (hard==0).any() and (hard==1).any()
    prop=Propensity().fit(X['train'],A['train']);w=prop.weights(X['train'])
    assert np.allclose(w,np.minimum(1/np.clip(prop.predict(X['train']),.01,.99),20))
    assert w.max()<=20


def test_fuzzy_provenance_and_stationary_solution():
    X,F,Y,s,A=fixture();cards,_,q=fit(X,Y,A)[0]
    np.testing.assert_array_equal(q,np.clip(cards[2].raw(X['train']),1e-6,1-1e-6))
    assert fingerprint(cards[2].woe)==fingerprint(cards[4].woe)
    # Match regularization with no source clipping, actual frozen WoE transform.
    Z=cards[2].woe.transform(X['train']);ia=np.flatnonzero(A['train']);ir=np.flatnonzero(~A['train'])
    source=cards[2].model;prob=source.predict_proba(Z)[:,1]
    ZZ=np.r_[Z[ia],Z[ir],Z[ir]];yy=np.r_[Y['train'][ia],np.ones(len(ir)),np.zeros(len(ir))]
    ww=np.r_[np.ones(len(ia)),prob[ir],1-prob[ir]]
    assert np.allclose(ww[len(ia):len(ia)+len(ir)]+ww[len(ia)+len(ir):],1)
    # Rejected pairs add exactly zero likelihood gradient at the source coefficients.
    residual=(source.predict_proba(ZZ)[:,1]-yy)*ww
    source_residual=source.predict_proba(Z[ia])[:,1]-Y['train'][ia]
    assert np.max(np.abs(ZZ.T@residual-Z[ia].T@source_residual))<1e-10
    fitted=logistic(ZZ,yy,source.C,ww)
    assert np.max(np.abs(source.predict_proba(Z)-fitted.predict_proba(Z)))<1e-5
    clipped=np.clip(prob,1e-6,1-1e-6)
    assert np.max(np.abs(clipped-prob))<=1e-6


def test_exact_bootstrap_known_answers_ties_and_pairing():
    y=np.array([0,1,0,1]);p=np.array([.1,.8,.2,.9]);m=np.array([0,0,1,1]);D=np.array([[1,1],[2,0],[0,2]])
    actual=all_metrics(y,p,m,D)
    assert actual[0,0]==1 and actual[0,2]==1 and np.isclose(actual[0,3],.025)
    for i,w in enumerate(D):np.testing.assert_allclose(actual[i],direct(y,p,w[m]),atol=1e-12,rtol=0,equal_nan=True)
    np.testing.assert_allclose(actual,bootstrap(y,p,m,D),atol=1e-12,rtol=0,equal_nan=True)
    assert np.array_equal(draws(),independent_draws())
    rng=np.random.default_rng(7002);y=rng.integers(0,2,100);p=np.round(rng.random(100),1);m=rng.integers(0,4,100);D=draws(4,1000)
    out=all_metrics(y,p,m,D)
    independent=bootstrap(y,p,m,D)
    np.testing.assert_allclose(out,independent,rtol=0,atol=1e-12,equal_nan=True)
    for i in [0,1,57,999]:np.testing.assert_allclose(out[i],direct(y,p,D[i][m]),atol=1e-12,rtol=0,equal_nan=True)
    assert np.isnan(point(np.ones(3),np.ones(3)*.5)['auc'])
    assert point(np.array([0,1]),np.array([.5,.5]))['auc']==.5
    # H3 retains matched seed and replicate axes before scenario subtraction.
    scenario1=np.array([[1.,2.],[3.,4.]]);scenario2=scenario1+np.array([[.1,.2],[.3,.4]])
    np.testing.assert_allclose((scenario2-scenario1).mean(axis=0),[.2,.3])

def test_lazy_final_file_vault_and_ingestion_source_allowlist(tmp_path):
    from src.partc.data import ingest,load_features
    with pytest.raises(PermissionError):ingest(tmp_path/'rejected_2007_to_2018Q4.csv.gz',tmp_path,tmp_path)
    calls=[];X,F,Y,s,A=fixture()
    def fetch(period):
        def get():calls.append(period);return Y[period]
        return get
    v=Vault({p:fetch(p) for p in PERIODS})
    for p in PERIODS[:-1]:v.view(p,A[p])
    assert 'holdout' not in calls
    with pytest.raises(PermissionError):v.view('holdout',role='evaluation')
    assert 'holdout' not in calls
    v.unlock({'complete':True});v.view('holdout',role='evaluation');assert calls[-1]=='holdout'


def test_benchmark_is_separate_and_independent_approval_masks():
    from src.partc.verify import approval
    X,F,Y,s,A=fixture()
    for scenario in ['s1','s2','hard']:
        for period_index,period in enumerate(PERIODS):
            actual=s.approve(X[period],F[period],scenario,1001,period)
            expected=approval(X[period],F[period],scenario,1001,period_index,s.stats,s.alpha,s.cut)
            np.testing.assert_array_equal(actual,expected)
    v=Vault(Y)
    views={p:v.view(p,role='benchmark') for p in PERIODS[:-1]}
    bm=fit_benchmark(X,views)
    assert bm.C in [.01,.1,1.,10.]
    assert all(e['period']!='holdout' for e in v.events)

def test_refit_pipeline_keeps_training_representation_frozen():
    X,F,Y,s,A=fixture();first,_=fit(X,Y,A)
    changed=copy.deepcopy(X)
    for period in PERIODS[1:]:
        changed[period]['dti']=np.nan;changed[period]['purpose']='new_later_category'
    second,_=fit(changed,Y,A)
    for k in [2,3,4]:assert fingerprint(first[0][k].woe)==fingerprint(second[0][k].woe)
    assert fingerprint(first[1])==fingerprint(second[1])


def test_actual_raw_ingestion_is_isolated_and_outcomes_not_features(tmp_path):
    import gzip
    from src.partc.data import COLS,ingest,load_features
    rows=[]
    for i,issue in enumerate(['Jan-2010','Jan-2013','Jul-2013','Jan-2014','Jul-2014']):
        row={k:'5' for k in COLS};row.update(id=str(i+1),issue_d=issue,term='36 months',loan_status='Fully Paid',annual_inc='50000',emp_length='< 1 year',earliest_cr_line='Jan-2000',home_ownership='RENT',purpose='credit_card',fico_range_low='660',fico_range_high='664');rows.append(row)
    excluded={**rows[0],'id':'99','loan_status':'Current'};rows.append(excluded)
    source=tmp_path/'accepted_2007_to_2018Q4.csv.gz'
    pd.DataFrame(rows).to_csv(source,index=False,compression='gzip')
    record=ingest(source,tmp_path/'vault',tmp_path,verify=False)
    assert record['feature_and_membership_validation']=='synthetic fixture'
    X,F,v=load_features(tmp_path/'vault')
    assert sum(len(frame) for frame in X.values())==5
    for frame in X.values():assert list(frame)==FEATURES and frame.emp_years.eq(0).all()
    with pytest.raises(PermissionError):v.view('holdout',role='evaluation')


def test_full_synthetic_registered_orchestration_and_global_lock(tmp_path):
    import json
    from src.partc import run
    X,F,Y,s,A=fixture(n=240)
    scratch=tmp_path/'synthetic_private';scratch.mkdir()
    for period in PERIODS:
        X[period].to_parquet(scratch/(period+'_X.parquet'),index=False)
        pd.DataFrame({'dti_segment':pd.cut(X[period].dti,[0,10,20,30,40,50,100,np.inf],right=False).astype(str),'employment_segment':'made-up fixture category'}).to_parquet(scratch/(period+'_segments.parquet'),index=False)
        np.save(scratch/(period+'_F.npy'),F[period]);np.save(scratch/(period+'_Y.npy'),Y[period])
        np.save(scratch/(period+'_month.npy'),np.arange(len(X[period]))%12)
    (scratch/'ingestion.json').write_text(json.dumps({'source':'explicitly made-up synthetic fixture'}))
    evidence=tmp_path/'synthetic_test_marker.json';evidence.write_text(json.dumps({'result':'PASS','code_sha256':run.code_hashes(),'scope':'synthetic fixture only'}))
    run.develop(scratch,evidence)
    lock=run.validated_lock(scratch)
    assert lock['complete'] and len(lock['records'])==41
    assert not any(e['period']=='holdout' for e in lock['access_events'])
    out=tmp_path/'synthetic_aggregates';run.evaluate(scratch,out)
    metrics=pd.read_csv(out/'metrics.csv');assert len(metrics)==720
    checks=pd.read_csv(out/'independent_checks.csv');assert (checks.point_and_1000_bootstrap_metrics=='PASS').all()
    calibration=pd.read_csv(out/'calibration_bins.csv')
    assert calibration.loc[~calibration.supported,['events','predicted','observed']].isna().all().all()
    accounting=pd.read_csv(out/'accounting.csv');assert len(accounting)==60
    assert accounting[accounting.scenario=='hard'].deterministic.all()
    # Altering an artifact after lock must fail the same verifier used before real evaluation.
    path=scratch/'benchmark.pkl';path.write_bytes(path.read_bytes()+b'changed')
    with pytest.raises(AssertionError):run.validated_lock(scratch)
