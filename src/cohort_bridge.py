"""Read-only raw-archive cohort bridge. Writes aggregate results only."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
from src.phase1 import BINS, EMPLOYMENT_MAP, STATE_TO_REGION

PARTS = [('train','2009-01-01','2013-01-01'),('tune','2013-01-01','2013-07-01'),('calibration','2013-07-01','2014-01-01'),('policy','2014-01-01','2014-07-01'),('holdout','2014-07-01','2015-07-01')]
GROUPS = ['accepted_all','accepted_window','atlas','rejected_window']

def masks(frame):
    date=pd.to_datetime(frame.issue_d,format='%b-%Y',errors='coerce')
    window=date.ge('2009-01-01') & date.lt('2015-07-01')
    term=frame.term.str.strip()
    parsed=pd.to_numeric(term.str.replace(r'\s+months?$','',regex=True).where(term.str.fullmatch(r'\d{1,3}\s+months?')),errors='coerce')
    eligible=window & parsed.eq(36)
    resolved=eligible & frame.loan_status.str.strip().isin(['Fully Paid','Charged Off'])
    return date,window,eligible,resolved

def categorize(frame,source):
    columns=['dti','emp_length','addr_state','zip_code'] if source=='accepted' else ['Debt-To-Income Ratio','Employment Length','State','Zip Code']
    raw={k:frame[c].str.strip().mask(frame[c].str.strip().str.lower().isin(['','na','n/a','null','nan','none','#n/a'])) for k,c in zip(['dti','employment','region','zip_first_digit'],columns)}
    d=raw['dti'].str.replace(r'\s*%$','',regex=True)
    n=pd.to_numeric(d.where(d.str.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?').fillna(False)),errors='coerce')
    values={'dti':pd.cut(n.where(np.isfinite(n)),[0,10,20,30,40,50,100,np.inf],right=False,labels=BINS['dti']).astype(object),
            'employment':raw['employment'].str.lower().map(EMPLOYMENT_MAP), 'region':raw['region'].str.upper().map(STATE_TO_REGION)}
    z=raw['zip_first_digit']
    values['zip_first_digit']=z.str[0].where(z.str.fullmatch(r'\d{3}(?:xx)?').fillna(False))
    return {k:v.fillna('invalid').mask(raw[k].isna(),'missing') for k,v in values.items()}

def run(data,out,atlas):
    out=Path(out)
    if out.exists(): raise FileExistsError('Use a new aggregate output directory')
    counts=Counter(); sizes=Counter(); funnel=Counter(); splits=Counter(); statuses=Counter(); hashes={}
    for source in ['accepted','rejected']:
        path=Path(data)/f'{source}_2007_to_2018Q4.csv.gz'
        if not path.is_file(): raise FileNotFoundError('Missing archive: '+path.name)
        h=hashlib.sha256()
        with path.open('rb') as handle:
            for block in iter(lambda:handle.read(8*1024*1024),b''):h.update(block)
        hashes[source]=h.hexdigest()
        expected=json.loads(Path('reports/tables/archive_audit.json').read_text())[source]['sha256']
        if hashes[source]!=expected:raise ValueError('Raw hash mismatch')
        cols=['id','issue_d','term','loan_status','dti','emp_length','addr_state','zip_code'] if source=='accepted' else ['Application Date','Debt-To-Income Ratio','Employment Length','State','Zip Code']
        for frame in pd.read_csv(path,usecols=cols,dtype=str,keep_default_na=False,chunksize=200000):
            if source=='accepted':
                frame=frame[frame.id.str.strip().str.fullmatch(r'\d+')].copy()
                date,window,eligible,resolved=masks(frame)
                for key,m in [('accepted_all',date.notna() | date.isna()),('accepted_window',window),('eligible_36',eligible),('atlas',resolved)]:funnel[key]+=int(m.sum())
                statuses.update(frame.loc[eligible & ~resolved,'loan_status'].value_counts().to_dict())
                for name,start,end in PARTS:splits[name]+=int((resolved & date.ge(start)&date.lt(end)).sum())
                groups={'accepted_all':pd.Series(True,index=frame.index),'accepted_window':window,'atlas':resolved}
            else:
                date=pd.to_datetime(frame['Application Date'],format='%Y-%m-%d',errors='coerce')
                groups={'rejected_window':date.ge('2009-01-01')&date.lt('2015-07-01')}
            cats=categorize(frame,source)
            for group,mask in groups.items():
                for year,sub in [('ALL',mask)]+[(str(y),mask & date.dt.year.eq(y)) for y in range(2007,2019)]:
                    sizes[group,year]+=int(sub.sum())
                    for field,values in cats.items():
                        counts.update({(group,year,field,b):int(n) for b,n in values[sub].value_counts().items()})
        print(source+' scanned',flush=True)
    design=json.loads((Path(atlas)/'reports/public/tables/split_design.json').read_text())
    checks=[('source_rows',funnel['accepted_all'],design['source_rows']),('eligible_before_status_filter',funnel['eligible_36'],design['eligible_before_status_filter']),('resolved_rows',funnel['atlas'],design['resolved_rows']),('excluded_status_or_legacy',funnel['eligible_36']-funnel['atlas'],design['excluded_status_or_legacy'])]+[(name,splits[name],design['splits'][name]['rows']) for name,_,_ in PARTS]
    out.mkdir(parents=True)
    pd.DataFrame([dict(check=k,observed=v,expected=e,status='PASS' if v==e else 'FAIL') for k,v,e in checks]).to_csv(out/'gate_b.csv',index=False)
    if any(v!=e for _,v,e in checks):raise ValueError('Gate B failed. Stop.')
    pd.DataFrame([dict(stage=k,records=v) for k,v in funnel.items()]).to_csv(out/'funnel.csv',index=False)
    pd.DataFrame([dict(status=k,records=v) for k,v in statuses.items()]).to_csv(out/'excluded_statuses.csv',index=False)
    rows=[]
    for (group,year),total in sizes.items():
        if not total:continue
        for field,bins in BINS.items():
            valid=sum(counts[group,year,field,b] for b in bins)
            for band in bins+['missing','invalid']:
                n=counts[group,year,field,band]
                rows.append(dict(group=group,year=year,coverage='January to June' if year=='2015' and group!='accepted_all' else 'all available months',field=field,band=band,records=n,total=total,valid=valid,share_all=n/total,share_valid=n/valid if valid and band in bins else None))
    pd.DataFrame(rows).to_csv(out/'distributions.csv',index=False)
    comparisons=[]
    for left,right,label in [('accepted_all','accepted_window','date_window_difference'),('accepted_window','atlas','atlas_rules_difference'),('atlas','rejected_window','atlas_vs_rejected'),('accepted_window','rejected_window','window_accepted_vs_rejected')]:
        for year in ['ALL']+list(map(str,range(2007,2019))):
            for field,bins in BINS.items():
                a=np.array([counts[left,year,field,b] for b in bins]);b=np.array([counts[right,year,field,b] for b in bins])
                if not a.sum() or not b.sum():continue
                overlap=np.minimum(a/a.sum(),b/b.sum()).sum()
                for band,na,nb in zip(bins,a,b):comparisons.append(dict(comparison=label,left=left,right=right,year=year,field=field,band=band,left_count=na,left_valid=a.sum(),right_count=nb,right_valid=b.sum(),right_minus_left_pp=100*(nb/b.sum()-na/a.sum()),binned_overlap=overlap))
    pd.DataFrame(comparisons).to_csv(out/'comparisons.csv',index=False)
    provenance={p:hashlib.sha256((Path(atlas)/p).read_bytes()).hexdigest() for p in ['src/creditrisk/cohort.py','scripts/prepare_lendingclub.py','configs/research_protocol.json','reports/public/tables/split_design.json']}
    (out/'validation.json').write_text(json.dumps(dict(gate_b='PASS',raw_sha256=hashes,atlas_reference_sha256=provenance,splits=dict(splits),groups={g:sizes[g,'ALL'] for g in GROUPS}),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--atlas',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    run(os.environ['LENDINGCLUB_DATA_DIR'],a.out,a.atlas)
