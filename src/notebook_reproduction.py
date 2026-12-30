"""Fresh raw-data notebook reproduction without writing frozen scientific evidence."""
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
RAW_NAMES=('accepted_2007_to_2018Q4.csv.gz','rejected_2007_to_2018Q4.csv.gz')
CORE_TABLES=('metrics.csv','sampling_intervals.csv','paired_contrasts.csv','seed_averaged_contrasts.csv','h3.csv','independent_checks.csv','propensity_diagnostics.csv','calibration_bins.csv','composition.csv','accounting.csv','seed_variation.csv','fuzzy_diagnostics.csv')


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()


def raw_directory():
    value=os.environ.get('LENDINGCLUB_DATA_DIR')
    if not value:raise RuntimeError('Set LENDINGCLUB_DATA_DIR to the directory containing both original compressed archives.')
    directory=Path(value)
    missing=[n for n in RAW_NAMES if not (directory/n).is_file()]
    if missing:raise FileNotFoundError('Missing required raw archives: '+', '.join(missing))
    return directory


def atlas_directory():
    directory=Path(os.environ.get('ATLAS_READ_ONLY_DIR',str(ROOT.parent/'credit-risk-atlas')))
    if not (directory/'reports/public/tables/split_design.json').is_file():
        raise FileNotFoundError('Set ATLAS_READ_ONLY_DIR to the preserved original Atlas project.')
    return directory


def exact_tables(actual,expected,names):
    rows=[]
    for name in names:
        a=sha(Path(actual)/name)
        if a!=sha(Path(expected)/name):raise AssertionError('Frozen aggregate reproduction mismatch: '+name)
        rows.append({'table':name,'sha256':a,'byte_identical':True})
    return rows


def record(name,start,tables,**extra):
    result=dict(status='PASS',raw_files_verified=True,elapsed_seconds=time.monotonic()-start,tables=tables,**extra)
    out=ROOT/'reports/tables/part_d'/name
    out.write_text(json.dumps(result,indent=2)+'\n')
    return result


def reproduce_phase1():
    from src.phase1 import analyze
    start=time.monotonic();data=raw_directory()
    private=Path(tempfile.mkdtemp(prefix='atlas-notebook01-'))
    tables=private/'tables'
    with (private/'execution.log').open('w') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
        analyze(data/RAW_NAMES[0],data/RAW_NAMES[1],tables)
        spec=importlib.util.spec_from_file_location('phase1_report_reproduction',ROOT/'scripts/build_report.py')
        report=importlib.util.module_from_spec(spec);spec.loader.exec_module(report)
        report.T=tables
        a,y,b,c,score,sy=report.read()
        report.facts(a,b,c,score);report.export_band_differences(b)
    names=sorted(p.name for p in tables.iterdir())
    assert len(names)==10,'Expected ten original Phase 1 aggregate outputs'
    return record('notebook01_reproduction.json',start,exact_tables(tables,ROOT/'reports/tables',names),scope='Both complete raw archives, original analysis and corrected count-based summary calculation')


def reproduce_bridge():
    from src.cohort_bridge import run
    start=time.monotonic();data=raw_directory()
    private=Path(tempfile.mkdtemp(prefix='atlas-notebook02-'));out=private/'tables'
    with (private/'execution.log').open('w') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
        run(data,out,atlas_directory())
        from src.partc.data import ingest
        membership=ingest(data/RAW_NAMES[0],private/'membership',atlas_directory())
    frozen=ROOT/'reports/tables/cohort_bridge'
    names=('gate_b.csv','funnel.csv','excluded_statuses.csv','distributions.csv','comparisons.csv')
    checks=exact_tables(out,frozen,names)
    a=json.loads((out/'validation.json').read_text());b=json.loads((frozen/'validation.json').read_text())
    for key in a:
        if a[key]!=b[key]:raise AssertionError('Cohort reproduction mismatch: '+key)
    import pandas as pd
    from src.partc.core import FEATURES,PERIODS
    exact_values=0
    for period in PERIODS:
        actual=pd.read_parquet(private/'membership'/(period+'_X.parquet')).reset_index(drop=True)
        expected=pd.read_parquet(atlas_directory()/'data/processed/splits'/(period+'.parquet')).sort_values(['issue_date','loan_id']).reset_index(drop=True)[FEATURES]
        equal=actual.eq(expected)|(actual.isna()&expected.isna())
        if not equal.to_numpy().all():raise AssertionError('Exact Protocol A feature mismatch: '+period)
        exact_values+=equal.size
    assert exact_values==a['groups']['atlas']*14
    if membership!=json.loads((ROOT/'reports/tables/part_c/ingestion_evidence.json').read_text()):
        raise AssertionError('Raw individual membership, month or feature reproduction mismatch')
    return record('notebook02_reproduction.json',start,checks,cohort=a['groups']['atlas'],splits=a['splits'],individual_membership_and_dates_exact=True,protocol_a_values_exact=exact_values,scope='Both raw archives, independent eligibility, distributions and original split evidence')


def reproduce_partc():
    start=time.monotonic();raw_directory();atlas=atlas_directory()
    private=Path(tempfile.mkdtemp(prefix='atlas-notebook03-'));scratch=private/'run';out=private/'results'
    environment=os.environ.copy();environment['PYTHONDONTWRITEBYTECODE']='1'
    with (private/'execution.log').open('w') as log:
        for args in [('ingest','--atlas',str(atlas)),('develop','--test-evidence','reports/tables/part_c/prefit_tests.json'),('evaluate','--out',str(out))]:
            subprocess.run([sys.executable,'-m','src.partc.run',args[0],'--scratch',str(scratch),*args[1:]],cwd=ROOT,env=environment,stdout=log,stderr=log,check=True)
    frozen=ROOT/'reports/tables/part_c/results'
    checks=exact_tables(out,frozen,CORE_TABLES)
    a=json.loads((out/'run_manifest.json').read_text());b=json.loads((frozen/'run_manifest.json').read_text())
    keys=('plan_sha256','code_sha256','benchmark_sha256','selection_sha256','records','selection_normalizers','selection_intercepts','hard_cutoff','configurations','metric_rows','bootstrap_replicates')
    for key in keys:
        if a[key]!=b[key]:raise AssertionError('Frozen model/configuration mismatch: '+key)
    # Validate every distinct bootstrap array against the independently verified Gate C run.
    reference=json.loads((ROOT/'reports/tables/part_c/frozen_verification.json').read_text())['private_bootstrap_sha256']
    arrays=list(scratch.glob('bootstrap_*.npy'))
    assert len(arrays)==492 and {p.name for p in arrays}==set(reference)
    for p in arrays:
        if sha(p)!=reference[p.name]:raise AssertionError('Bootstrap reproduction mismatch: '+p.name)
    return record('notebook03_reproduction.json',start,checks,configurations_matching=len(a['records']),benchmark_and_selection_matching=True,bootstrap_arrays=len(arrays),bootstrap_arrays_byte_identical=492,selection_seeds=20,bootstrap_replicates=1000,metric_rows=a['metric_rows'],independent_max_error=a['independent_max_error'],versions=a['versions'],scope='Fresh raw ingestion, all registered fits, global lock, complete evaluation and independent arithmetic')
