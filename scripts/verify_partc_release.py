"""Verify complete Part C accounting, preservation and optional clone reproduction."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

BASE='6afbe520b541e421f6bd1a91ef2aaaffe9476c08'
T=Path('reports/tables/part_c/results')

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()


def check_results():
    accounting=pd.read_csv(T/'accounting.csv');m=pd.read_csv(T/'metrics.csv');checks=pd.read_csv(T/'independent_checks.csv');intervals=pd.read_csv(T/'sampling_intervals.csv')
    expected={(s,k) for s in ['s1','s2','hard'] for k in range(1001,1021)}
    assert set(zip(accounting.scenario,accounting.seed))==expected and len(accounting)==60
    assert len(m)==720 and not m.duplicated(['scenario','seed','model','group']).any()
    assert len(checks)==720 and checks.point_and_1000_bootstrap_metrics.eq('PASS').all()
    assert checks.max_absolute_error.le(1e-10).all()
    assert len(intervals)==5040 and intervals.valid_replicates.ge(950).all()
    assert len(pd.read_csv(T/'paired_contrasts.csv'))==6300
    for _,g in m.groupby(['scenario','seed','model']):
        g=g.set_index('group')
        assert g.loc['all','n']==g.loc['approved','n']+g.loc['rejected','n']==211405
        assert g.loc['all','events']==g.loc['approved','events']+g.loc['rejected','events']
        assert np.isclose(g.loc['all','brier'],np.average(g.loc[['approved','rejected'],'brier'],weights=g.loc[['approved','rejected'],'n']),rtol=0,atol=1e-12)
    hard=m[m.scenario=='hard']
    for _,g in hard.groupby(['model','group']):
        assert (g[['auc','gini','ks','brier','predicted','observed']].max()-g[['auc','gini','ks','brier','predicted','observed']].min()).abs().max()==0
    assert accounting[accounting.scenario=='hard'].deterministic.all()
    calibration=pd.read_csv(T/'calibration_bins.csv')
    assert calibration.loc[~calibration.supported,['events','predicted','observed']].isna().all().all()
    if (T/'composition_complete.csv').exists():
        composition=pd.read_csv(T/'composition_complete.csv')
        for _,g in composition.groupby(['scenario','seed','period','group','field']):
            assert g.n.sum()==g.total.iloc[0]
            assert {'missing','invalid'}.issubset(set(g.band))
    manifest=json.loads((T/'run_manifest.json').read_text())
    assert manifest['plan_commit']==BASE and manifest['plan_sha256']==sha('docs/PHASE2_PLAN.md')
    assert manifest['bootstrap_replicates']==1000 and manifest['independent_max_error']<=1e-10
    assert manifest['metric_rows']==720 and len(manifest['records'])==41
    # Original plan and all previous tracked numerical evidence are preserved in Git.
    previous=subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'reports/tables'],text=True).splitlines()
    subprocess.run(['git','diff','--exit-code',BASE,'--','docs/PHASE2_PLAN.md',*previous],check=True)
    return dict(complete_configurations=60,scorecard_group_rows=720,per_seed_metric_intervals=5040,paired_metric_contrasts=6300,prior_tracked_evidence_files_unchanged=len(previous),independent_max_absolute_error=manifest['independent_max_error'],plan_preserved=True)


def check_preservation(root,atlas,data):
    old=json.loads((Path(root)/'preservation_snapshot.json').read_text())
    ingestion=json.loads((Path(root)/'ingestion.json').read_text())
    for period,record in ingestion['periods'].items():
        assert sha(Path(root)/(period+'_X.parquet'))==record['X_sha256']
        assert sha(Path(root)/(period+'_Y.npy'))==record['outcome_vault_sha256']
    actual_names={p.relative_to(atlas).as_posix() for p in Path(atlas).rglob('*') if p.is_file() and '.git' not in p.relative_to(atlas).parts}
    assert actual_names==set(old['atlas']),'Original Atlas file inventory changed'
    for name,digest in old['atlas'].items():assert sha(Path(atlas)/name)==digest,name
    for name,digest in old['raw'].items():assert sha(Path(data)/name)==digest,name
    for name,digest in old['prior_evidence'].items():assert sha(name)==digest,name
    return dict(original_atlas_files_unchanged=len(old['atlas']),raw_archives_unchanged=len(old['raw']),prior_evidence_files_byte_unchanged=len(old['prior_evidence']))


def compare_clone(directory):
    names=['metrics.csv','sampling_intervals.csv','paired_contrasts.csv','seed_averaged_contrasts.csv','h3.csv','independent_checks.csv','propensity_diagnostics.csv','calibration_bins.csv','composition.csv','accounting.csv','seed_variation.csv','fuzzy_diagnostics.csv']
    max_error=0.
    for name in names:
        assert (T/name).read_bytes()==(Path(directory)/name).read_bytes(),name+' byte mismatch'
        a=pd.read_csv(T/name);b=pd.read_csv(Path(directory)/name)
        assert list(a.columns)==list(b.columns) and a.shape==b.shape,name
        for col in a:
            if pd.api.types.is_numeric_dtype(a[col]) and pd.api.types.is_numeric_dtype(b[col]) and not pd.api.types.is_bool_dtype(a[col]):
                np.testing.assert_allclose(a[col],b[col],rtol=0,atol=1e-10,equal_nan=True,err_msg=name+'/'+col)
                if a[col].notna().any():max_error=max(max_error,float(np.nanmax(np.abs(a[col]-b[col]))))
            else:assert a[col].fillna('__missing__').equals(b[col].fillna('__missing__')),name+'/'+col
    return dict(tables_reproduced=len(names),tables_byte_identical=len(names),maximum_absolute_difference=max_error,scope='Fresh local clone, same pinned installed dependencies, complete raw ingestion/development/evaluation repeated')

def check_frozen(root,clone_scratch):
    from src.partc.run import validated_lock
    from src.figure_validation import validate_figures
    locks=[validated_lock(p) for p in [root,clone_scratch]]
    assert locks[0]['records']==locks[1]['records']
    assert locks[0]['benchmark_sha256']==locks[1]['benchmark_sha256']
    for lock in locks:
        assert lock['test_evidence_sha256']==sha('reports/tables/part_c/prefit_tests.json')
    manifest=json.loads((T/'run_manifest.json').read_text())
    assert manifest['global_lock_sha256']==sha(Path(root)/'global_lock.json')
    catalog=json.loads(Path('reports/tables/part_c/closeout_frozen_hashes.json').read_text())
    for name,expected in catalog['sha256'].items():assert sha(name)==expected,name
    arrays=sorted(Path(root).glob('bootstrap_*.npy'))
    assert len(arrays)==492
    array_hashes={}
    for path in arrays:
        expected=sha(path)
        assert sha(Path(clone_scratch)/path.name)==expected,path.name
        array_hashes[path.name]=expected
    figure_result=validate_figures(Path('reports/figures'),json.loads(Path('reports/tables/part_c/figure_validation.json').read_text()))
    original=subprocess.check_output(['git','show','1e4eef6238f49deaade70f2dfbe797ec8794ba53:tests/test_phase1.py'],text=True)
    old_line='    assert len(list((ROOT/"reports/figures").glob("*.png")))==6'
    new_lines='    from src.figure_validation import validate_figures\n    catalog=json.loads((T/"part_c"/"figure_validation.json").read_text())\n    validate_figures(ROOT/"reports"/"figures",catalog)'
    assert Path('tests/test_phase1.py').read_text()==original.replace(old_line,new_lines)
    return dict(result='PASS',plan_and_experimental_source_hashes_match_both_global_locks=True,
        fitted_configuration_packets_matching=len(locks[0]['records']),benchmark_hash_matches=True,
        frozen_public_files_unchanged=len(catalog['sha256']),
        original_failed_test_sha256=sha('reports/tables/part_c/final_tests.json'),
        other_original_test_assertions_preserved=True,real_model_refits_in_closeout=0,
        figure_regeneration_in_closeout=0,figures=figure_result,
        private_bootstrap_arrays_byte_identical=len(arrays),private_bootstrap_sha256=array_hashes)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--scratch',type=Path,required=True)
    p.add_argument('--atlas',type=Path,required=True)
    p.add_argument('--data',type=Path,required=True)
    p.add_argument('--clone-results',type=Path)
    p.add_argument('--clone-scratch',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    record={**check_results(),**check_preservation(a.scratch,a.atlas,a.data),
        'gate_c':'PENDING full frozen verification','part_d_started':False}
    if a.clone_results:
        if a.clone_scratch is None:p.error('--clone-scratch is required for full closeout')
        record['clone']=compare_clone(a.clone_results)
        frozen=check_frozen(a.scratch,a.clone_scratch)
        Path('reports/tables/part_c/frozen_verification.json').write_text(json.dumps(frozen,indent=2)+'\n')
        tests=json.loads(Path('reports/tables/part_c/closeout_tests.json').read_text())
        assert tests['result']=='PASS' and tests['failed']==0
        record.update(gate_c='PASS',automated_tests=tests,figures=frozen['figures'],fitted_configuration_hashes_matched=frozen['fitted_configuration_packets_matching'],benchmark_hash_matched=True)
    a.out.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))
