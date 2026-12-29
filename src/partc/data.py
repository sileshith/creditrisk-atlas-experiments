"""Isolated accepted-archive eligibility ingestion and private label storage."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from src.partc.core import FEATURES,NUM,PERIODS,Vault
from src.phase1 import EMPLOYMENT_MAP

BOUNDS=['2009-01-01','2013-01-01','2013-07-01','2014-01-01','2014-07-01','2015-07-01']
EXPECTED=[70753,41124,59298,71955,211405]
COLS=['id','issue_d','term','loan_status','annual_inc','dti','emp_length','earliest_cr_line','delinq_2yrs','inq_last_6mths','open_acc','pub_rec','revol_bal','revol_util','total_acc','home_ownership','purpose','fico_range_low','fico_range_high']

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()

def parse_number(s):
    t=s.str.strip().str.replace(r'%$','',regex=True)
    good=t.str.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?')
    n=pd.to_numeric(t.where(good),errors='coerce')
    return n.where(np.isfinite(n))

def engineer(frame):
    x=pd.DataFrame(index=frame.index)
    def nonnegative(s):return s.where(np.isfinite(s)&s.ge(0))
    income=nonnegative(frame.annual_inc).where(frame.annual_inc.gt(0))
    x['log_income']=np.log1p(income);x['dti']=nonnegative(frame.dti)
    e=frame.emp_length.str.strip()
    x['emp_years']=pd.to_numeric(e.str.extract(r'(\d+)',expand=False),errors='coerce').astype(float)
    x.loc[e.str.contains('<',regex=False,na=False),'emp_years']=0.
    x['emp_years']=x.emp_years.where(x.emp_years.between(0,10))
    first=pd.to_datetime(frame.earliest_cr_line.str.strip(),format='%b-%Y',errors='coerce')
    issue=frame.issue_date
    x['credit_age_months']=nonnegative((issue.dt.year-first.dt.year)*12+issue.dt.month-first.dt.month)
    for k in ['delinq_2yrs','inq_last_6mths','open_acc','pub_rec','revol_util','total_acc']:x[k]=nonnegative(frame[k])
    x['log_revol_bal']=np.log1p(nonnegative(frame.revol_bal))
    ratio=nonnegative(frame.open_acc)/nonnegative(frame.total_acc).where(frame.total_acc.gt(0))
    x['open_to_total_ratio']=ratio.where(ratio.le(1))
    for k in ['home_ownership','purpose']:x[k]=frame[k].str.strip().replace('',np.nan)
    return x[FEATURES]

def ingest(source,scratch,atlas,verify=True):
    source=Path(source);scratch=Path(scratch);atlas=Path(atlas)
    if source.name!='accepted_2007_to_2018Q4.csv.gz':raise PermissionError('Only accepted archive allowed')
    digest=sha(source)
    expected='55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d'
    if verify and digest!=expected:raise ValueError('Raw source hash gate failed')
    if (scratch/'ingestion.json').exists():raise FileExistsError('Use a new private ingestion folder')
    pieces=[];before=source.stat()
    for frame in pd.read_csv(source,usecols=COLS,dtype=str,keep_default_na=False,chunksize=200000):
        frame=frame[frame.id.str.strip().str.fullmatch(r'\d+')].copy()
        frame['issue_date']=pd.to_datetime(frame.issue_d.str.strip(),format='%b-%Y',errors='coerce')
        term=pd.to_numeric(frame.term.str.strip().str.extract(r'^(\d{1,3})\s+months?$',expand=False),errors='coerce')
        keep=frame.issue_date.ge(BOUNDS[0])&frame.issue_date.lt(BOUNDS[-1])&term.eq(36)&frame.loan_status.str.strip().isin(['Fully Paid','Charged Off'])
        frame=frame[keep].copy()
        if not len(frame):continue
        frame['loan_id']=frame.id.str.strip().astype('int64')
        raw_dti=frame.dti.str.strip();raw_emp=frame.emp_length.str.strip().str.lower()
        missing_tokens=['','na','n/a','null','nan','none','#n/a']
        parsed_dti=parse_number(raw_dti)
        dtiband=pd.cut(parsed_dti,[0,10,20,30,40,50,100,np.inf],right=False,labels=['[0,10)','[10,20)','[20,30)','[30,40)','[40,50)','[50,100)','100+']).astype(object).fillna('invalid').mask(raw_dti.str.lower().isin(missing_tokens),'missing')
        empband=raw_emp.map(EMPLOYMENT_MAP).fillna('invalid').mask(raw_emp.isin(missing_tokens),'missing')
        for k in ['annual_inc','dti','delinq_2yrs','inq_last_6mths','open_acc','pub_rec','revol_bal','revol_util','total_acc','fico_range_low','fico_range_high']:frame[k]=parse_number(frame[k])
        x=engineer(frame);x['dti_segment']=dtiband;x['employment_segment']=empband;x['loan_id']=frame.loan_id;x['issue_date']=frame.issue_date
        x['Y']=frame.loan_status.str.strip().eq('Charged Off').astype(int)
        fico=(frame.fico_range_low+frame.fico_range_high)/2
        x['F']=fico.where(fico.between(300,850)&frame.fico_range_low.le(frame.fico_range_high))
        pieces.append(x)
    full=pd.concat(pieces,ignore_index=True).sort_values(['issue_date','loan_id']).reset_index(drop=True)
    if full.loan_id.duplicated().any():raise ValueError('Duplicate cohort ID gate failed')
    scratch.mkdir(parents=True,exist_ok=True);records={}
    for i,p in enumerate(PERIODS):
        frame=full[full.issue_date.ge(BOUNDS[i])&full.issue_date.lt(BOUNDS[i+1])].reset_index(drop=True)
        if verify:
            if len(frame)!=EXPECTED[i]:raise ValueError('Cohort count gate failed')
            original=pd.read_parquet(atlas/'data/processed/splits'/f'{p}.parquet').sort_values(['issue_date','loan_id']).reset_index(drop=True)
            np.testing.assert_array_equal(frame.loan_id,original.loan_id)
            np.testing.assert_array_equal(frame.issue_date,original.issue_date)
            pd.testing.assert_frame_equal(frame[FEATURES],original[FEATURES],check_dtype=False)
        frame[FEATURES].to_parquet(scratch/(p+'_X.parquet'),index=False)
        frame[['dti_segment','employment_segment']].to_parquet(scratch/(p+'_segments.parquet'),index=False)
        np.save(scratch/(p+'_Y.npy'),frame.Y.to_numpy())
        np.save(scratch/(p+'_F.npy'),frame.F.to_numpy())
        np.save(scratch/(p+'_month.npy'),frame.issue_date.dt.month.to_numpy() + 12*frame.issue_date.dt.year.to_numpy())
        order_hash=hashlib.sha256(frame[['issue_date','loan_id']].to_csv(index=False).encode()).hexdigest()
        records[p]={'rows':len(frame),'order_sha256':order_hash,'X_sha256':sha(scratch/(p+'_X.parquet')),'outcome_vault_sha256':sha(scratch/(p+'_Y.npy'))}
    after=source.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
    record={'source_sha256':digest,'periods':records,'feature_and_membership_validation':'PASS' if verify else 'synthetic fixture'}
    (scratch/'ingestion.json').write_text(json.dumps(record,indent=2)+'\n')
    return record

def load_features(scratch):
    root=Path(scratch)
    X={p:pd.read_parquet(root/(p+'_X.parquet')) for p in PERIODS}
    F={p:np.load(root/(p+'_F.npy')) for p in PERIODS}
    def lazy(period):return lambda:np.load(root/(period+'_Y.npy'))
    vault=Vault({p:lazy(p) for p in PERIODS})
    return X,F,vault
