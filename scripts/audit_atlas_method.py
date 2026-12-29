"""Read-only Atlas evidence extraction. No real-data models are fitted."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import pandas as pd
import pyarrow.parquet as pq

OUT=Path('reports/tables/atlas_method_audit')

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()

def snapshot(atlas,data):
    return {'atlas':{p.relative_to(atlas).as_posix():digest(p) for p in sorted(atlas.rglob('*')) if p.is_file() and '.git' not in p.relative_to(atlas).parts},'raw':{n:digest(data/n) for n in ['accepted_2007_to_2018Q4.csv.gz','rejected_2007_to_2018Q4.csv.gz']},'existing_evidence':{p.as_posix():digest(p) for p in sorted(Path('reports/tables').rglob('*')) if p.is_file() and 'atlas_method_audit' not in p.parts}}

def clean(text):
    return text.replace(chr(8212),',').replace(';',',').replace('\n',' ')[:1800]

def extract(atlas):
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(atlas/'src'))
    from creditrisk.features import A_NUM,A_CAT,engineer,RAW_APPROVED
    manifest=json.loads((atlas/'artifacts/private/split_manifest.json').read_text())
    protocol=json.loads((atlas/'configs/research_protocol.json').read_text())
    periods=[];missing=[];seen=set()
    for name,rec in manifest['splits'].items():
        path=atlas/'data/processed/splits'/f'{name}.parquet'
        assert digest(path)==rec['private_split_sha256']
        frame=pd.read_parquet(path)
        ids=set(frame.loan_id)
        duplicates=len(frame)-len(ids)
        crossing=len(seen&ids)
        assert duplicates==crossing==0
        seen.update(ids)
        first=frame.issue_date.min().strftime('%Y-%m');last=frame.issue_date.max().strftime('%Y-%m')
        assert (len(frame),first,last)==(rec['rows'],rec['first_issue_month'],rec['last_issue_month'])
        periods.append(dict(period=name,loans=len(frame),percent_cohort=100*len(frame)/manifest['resolved_rows'],first_issue_month=first,last_issue_month=last,duplicate_ids_within=duplicates,duplicate_ids_prior_periods=crossing))
        for feature in A_NUM+A_CAT:
            n=int(frame[feature].isna().sum())
            missing.append(dict(period=name,feature=feature,records=len(frame),missing=n,missing_percent=100*n/len(frame)))
        # Re-engineer raw staging fields and compare all A feature values to the saved split.
        raw=pq.read_table(atlas/'data/processed/accepted_loans_staging.parquet',columns=list(dict.fromkeys(['loan_id','loan_status',*RAW_APPROVED])),filters=[('issue_date','>=',frame.issue_date.min().date()),('issue_date','<=',frame.issue_date.max().date()),('term_months','=',36)]).to_pandas()
        raw=raw[raw.loan_status.isin(['Fully Paid','Charged Off'])].set_index('loan_id')
        expected=frame.set_index('loan_id')[A_NUM+A_CAT].sort_index()
        actual=engineer(raw)[A_NUM+A_CAT].sort_index()
        pd.testing.assert_frame_equal(actual,expected,check_dtype=False,check_names=False)
    assert len(seen)==manifest['resolved_rows']
    pd.DataFrame(periods).to_csv(OUT/'periods.csv',index=False)
    pd.DataFrame(missing).to_csv(OUT/'feature_missingness.csv',index=False)
    stage_tree=ast.parse((atlas/'scripts/prepare_lendingclub.py').read_text())
    env={}
    for node in stage_tree.body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ['NUMERIC','CATEGORICAL','DATE']:
            env[node.targets[0].id]=ast.literal_eval(node.value)
    fields=['id',*env['DATE'],'term',*env['CATEGORICAL'],*env['NUMERIC']]
    pd.DataFrame([dict(source_field=f,parse_kind='numeric' if f in env['NUMERIC'] else 'date' if f in env['DATE'] else 'term' if f=='term' else 'identifier' if f=='id' else 'categorical') for f in fields]).to_csv(OUT/'staging_fields.csv',index=False)
    nb=json.loads((atlas/'notebooks/00_creditrisk_atlas_research.ipynb').read_text())
    inventory=[]
    for i,cell in enumerate(nb['cells']):
        if cell['cell_type']=='markdown':
            text=''.join(cell['source'])
            blocks=re.findall(r'(?:^\|.*\n){2,}',text,re.M)
            for j,block in enumerate(blocks):
                inventory.append(dict(cell_index_zero_based=i,kind='markdown_table',artifact=f'markdown_table_{i}_{j}',executed=True,error_outputs=0,output_count=0,section_question=clean(text.split(block)[0]),accompanying_interpretation=clean(text.split(block)[-1]),source='scripts/build_notebook.py:build',validation_status='Partly documented'))
            continue
        code=''.join(cell['source']);tree=ast.parse(code)
        refs=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ['figure','table','read_json'] and node.args and isinstance(node.args[0],ast.Constant):refs.append((node.func.id,str(node.args[0].value)))
        for name in re.findall(r'["\']([A-Za-z0-9_]+)\.csv["\']',code):
            if not any(ref[1]==name for ref in refs):refs.append(('direct_csv',name))
        # Include custom displays that are not helper calls, one row per displayed output.
        if not refs and cell.get('outputs'):refs=[('custom_display','setup_or_registry' if i<30 else 'custom_display')]
        before=next((''.join(nb['cells'][j]['source']) for j in range(i-1,-1,-1) if nb['cells'][j]['cell_type']=='markdown'),'')
        after=next((''.join(nb['cells'][j]['source']) for j in range(i+1,len(nb['cells'])) if nb['cells'][j]['cell_type']=='markdown'),'')
        for kind,name in refs:
            inventory.append(dict(cell_index_zero_based=i,kind=kind,artifact=name,executed=cell.get('execution_count') is not None,error_outputs=sum(o.get('output_type')=='error' for o in cell.get('outputs',[])),output_count=len(cell.get('outputs',[])),section_question=clean(before),accompanying_interpretation=clean(after),source='scripts/build_notebook.py:build',validation_status='Partly documented' if kind=='custom_display' else 'Verified'))
    pd.DataFrame(inventory).to_csv(OUT/'notebook_inventory.csv',index=False)
    (OUT/'extraction.json').write_text(json.dumps(dict(split_hashes_verified=True,partition_membership_disjoint=True,raw_staging_reengineering_matches_all_protocol_a_values=True,feature_count=len(A_NUM+A_CAT),feature_period_rows=len(missing),notebook_cells=len(nb['cells']),inventory_rows=len(inventory),protocol_sha256=digest(atlas/'configs/research_protocol.json')),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--atlas',required=True,type=Path);p.add_argument('--data',required=True,type=Path);p.add_argument('--snapshot',required=True,type=Path);p.add_argument('--check',action='store_true');a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if a.check:
        old=json.loads(a.snapshot.read_text());new=snapshot(a.atlas,a.data)
        assert old==new,'Preservation check failed'
        (OUT/'preservation.json').write_text(json.dumps(dict(atlas_files_verified=len(old['atlas']),raw_files_verified=len(old['raw']),part_a_b_evidence_files_unchanged=len(old['existing_evidence']),all_unchanged=True,raw_sha256=old['raw']),indent=2)+'\n')
    else:
        if a.snapshot.exists():raise FileExistsError('Use a new private scratch snapshot')
        a.snapshot.write_text(json.dumps(snapshot(a.atlas,a.data)))
        extract(a.atlas)
