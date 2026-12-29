"""Labeled made-up fixtures only. Read-only Atlas imports, writes only pytest scratch."""
import copy
import json
import os
import pickle
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

@pytest.fixture(scope='module')
def atlas():
    value=os.environ.get('ATLAS_READ_ONLY_DIR')
    if not value:pytest.skip('Set ATLAS_READ_ONLY_DIR to run actual Atlas fixture tests')
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(Path(value)/'src'))
    from creditrisk import features,models
    return Path(value),features,models

def made_up(features,n=400,seed=72):
    rng=np.random.default_rng(seed)
    data={c:np.full(n,5.) for c in features.RAW_APPROVED}
    data.update(annual_inc=rng.uniform(20000,120000,n),dti=rng.uniform(0,40,n),emp_length=['< 1 year']*n,earliest_credit_line_date=pd.to_datetime(['2000-01-01']*n),issue_date=pd.to_datetime(['2010-01-01']*n),open_acc=rng.integers(1,12,n),total_acc=np.full(n,20),revol_bal=rng.uniform(0,10000,n),revol_util=rng.uniform(0,130,n),home_ownership=np.where(np.arange(n)%2,'RENT','MORTGAGE'),purpose=['credit_card']*n,fico_range_low=np.full(n,660),fico_range_high=np.full(n,664),int_rate=np.full(n,12),loan_amnt=np.full(n,5000),installment=np.full(n,200),grade=['B']*n,verification_status=['Verified']*n)
    raw=pd.DataFrame(data)
    raw.loc[::7,'dti']=np.nan
    y=(rng.random(n)<(.15+.5*raw.dti.fillna(20)/40)).astype(int)
    return raw,pd.Series(y)

def test_actual_row_local_features_and_governance(atlas):
    _,f,_=atlas
    raw,y=made_up(f)
    later=raw.copy();later.loc[200:,'annual_inc']=1e12;later['y']=1-y
    pd.testing.assert_frame_equal(f.engineer(raw).iloc[:200],f.engineer(later).iloc[:200])
    assert f.engineer(raw).emp_years.eq(0).all()
    with pytest.raises(ValueError):f.assert_feature_matrix(f.matrix(f.engineer(raw),'A').assign(fico_mid=662),'A')

def test_actual_frozen_preprocessing_and_scorecard(atlas):
    _,f,m=atlas
    raw,y=made_up(f);X=f.matrix(f.engineer(raw),'A')
    pre=m.prep(f.A_NUM,f.A_CAT).fit(X.iloc[:240])
    baseline=copy.deepcopy(pre.named_transformers_['num'].named_steps['impute'].statistics_)
    changed=X.iloc[240:].copy();changed['dti']=1e9;changed['purpose']='new_later_category'
    frozen_pre=pickle.dumps(pre)
    pre.transform(changed)
    assert pickle.dumps(pre)==frozen_pre
    np.testing.assert_array_equal(baseline,pre.named_transformers_['num'].named_steps['impute'].statistics_)
    before=pre.transform(X.iloc[:20])
    other=m.prep(f.A_NUM,f.A_CAT).fit(pd.concat([X.iloc[:240],changed]))
    contaminated=other.transform(X.iloc[:20])
    assert before.shape!=contaminated.shape or not np.allclose(before,contaminated)
    score=m.make_model('scorecard','A',{'C':1.}).fit(X.iloc[:240],y.iloc[:240])
    state=copy.deepcopy(score.spec);coef=score.model.coef_.copy()
    frozen_score=pickle.dumps(score)
    score.predict_proba(changed)
    assert pickle.dumps(score)==frozen_score
    for col in score.spec:
        if 'cuts' in state[col]:np.testing.assert_array_equal(state[col]['cuts'],score.spec[col]['cuts'])
        assert state[col]['map']==score.spec[col]['map']
    np.testing.assert_array_equal(coef,score.model.coef_)
    # Positive control: intentionally refitting with later rows and altered labels changes coefficients.
    leaky=m.make_model('scorecard','A',{'C':1.}).fit(pd.concat([X.iloc[:240],changed]),pd.concat([y.iloc[:240],1-y.iloc[240:]]))
    assert not np.allclose(coef,leaky.model.coef_)

def test_actual_calibration_frozen_after_fit(atlas):
    _,_,m=atlas
    p=np.linspace(.01,.95,200);y=(np.arange(200)%3==0).astype(int)
    ca=m.calibrator_fit('sigmoid',p,y);coef=ca.coef_.copy()
    baseline=m.calibrate('sigmoid',ca,p)
    m.calibrate('sigmoid',ca,np.full(200,.99))
    np.testing.assert_array_equal(coef,ca.coef_)
    np.testing.assert_array_equal(baseline,m.calibrate('sigmoid',ca,p))
    corrupted=m.calibrator_fit('sigmoid',p,1-y)
    assert not np.allclose(coef,corrupted.coef_)

def test_actual_train_orchestration_never_reads_holdout(atlas,tmp_path,monkeypatch):
    root,f,m=atlas
    config=json.loads((root/'configs/research_protocol.json').read_text())
    frames={}
    for j,name in enumerate(['train','tune','calibration','policy','holdout']):
        raw,y=made_up(f,400,100+j)
        engineered=f.engineer(raw)
        engineered['y']=y
        engineered['loan_id']=np.arange(400)+j*1000
        engineered['loan_amnt']=5000
        engineered['issue_date']=pd.Timestamp(['2011-01-01','2013-01-01','2013-07-01','2014-01-01','2014-07-01'][j])
        if name=='train':engineered.loc[200:,'issue_date']=pd.Timestamp('2012-01-01')
        frames[name]=engineered
    original=m.make_model
    # Keep the production grid and orchestration, reduce tree counts only in these made-up fixtures.
    def factory(kind,protocol,params,seed=42):
        model=original(kind,protocol,params,seed)
        if kind in ['forest','boosting']:model.named_steps['model'].set_params(n_estimators=8,n_jobs=1)
        return model
    monkeypatch.setattr(m,'make_model',factory)
    decisions=[]
    for run in range(2):
        target=tmp_path/str(run)
        (target/'configs').mkdir(parents=True)
        (target/'artifacts/private').mkdir(parents=True)
        (target/'configs/research_protocol.json').write_text(json.dumps(config))
        (target/'artifacts/private/split_manifest.json').write_text('{}')
        if run:
            frames['holdout'].loc[:,'y']=1-frames['holdout'].y
            frames['holdout'].loc[:,'dti']=1e12
        reads=[]
        def get_part(_root,name):
            reads.append(name)
            assert name!='holdout','Forbidden holdout access before lock'
            return frames[name].copy()
        monkeypatch.setattr(m,'get_part',get_part)
        m.train(target)
        lock=json.loads((target/'artifacts/private/model_lock.json').read_text())
        assert reads==['train','tune','calibration','policy']
        decisions.append(lock['models'])
    assert decisions[0]==decisions[1]
