"""Private ingestion/development and post-lock evaluation orchestration."""
import argparse
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import pickle
import time
import numpy as np
import pandas as pd
from src.partc.core import PERIODS,SEEDS,Selection,fit_selected,fit_benchmark,fingerprint
from src.partc.data import ingest,load_features,sha
from src.partc.metrics import NAMES,all_metrics,draws
from src.partc.verify import direct,bootstrap,independent_draws,approval

SCENARIOS=['s1','s2','hard'];PAIRS=[(2,1),(3,1),(4,1),(3,2),(4,2)]
PLAN_COMMIT='6afbe520b541e421f6bd1a91ef2aaaffe9476c08'

def save(path,obj):
    path=Path(path)
    if path.exists():raise FileExistsError('Immutable run artifact exists: '+path.name)
    path.write_bytes(pickle.dumps(obj,protocol=5))

def load(path):return pickle.loads(Path(path).read_bytes())

def csv(out,name,rows):pd.DataFrame(rows).to_csv(Path(out)/name,index=False,float_format='%.17g')

def code_hashes():return {p.as_posix():sha(p) for p in sorted(Path('src/partc').glob('*.py'))}

def develop(scratch,test_evidence):
    scratch=Path(scratch)
    evidence=json.loads(Path(test_evidence).read_text())
    if evidence.get('result')!='PASS' or evidence.get('code_sha256')!=code_hashes():raise ValueError('Implementation test gate failed or source changed')
    start=time.monotonic();X,F,vault=load_features(scratch)
    selection=Selection().fit(X['train'],F['train']);save(scratch/'selection.pkl',selection)
    records=[]
    for scenario in SCENARIOS:
        for seed in ([1001] if scenario=='hard' else SEEDS):
            print('Developing',scenario,seed,flush=True)
            A={p:selection.approve(X[p],F[p],scenario,seed,p) for p in PERIODS[:-1]}
            views={p:vault.view(p,A[p]) for p in PERIODS[:-1]}
            cards,prop,q=fit_selected(X,views,A)
            filename=f'{scenario}_{seed}.pkl';save(scratch/filename,(cards,prop,q))
            records.append(dict(scenario=scenario,seed=seed,artifact=filename,sha256=sha(scratch/filename),selected_C={k:card.C for k,card in cards.items()}))
    # Privileged benchmark is isolated and runs only after all selected-method decisions.
    print('Developing isolated benchmark',flush=True)
    views={p:vault.view(p,role='benchmark') for p in PERIODS[:-1]}
    benchmark=fit_benchmark(X,views);save(scratch/'benchmark.pkl',benchmark)
    assert all(event['period']!='holdout' for event in vault.events)
    manifest={'complete':True,'plan_commit':PLAN_COMMIT,'plan_sha256':sha('docs/PHASE2_PLAN.md'),'code_sha256':code_hashes(),'ingestion_sha256':sha(scratch/'ingestion.json'),'test_evidence_sha256':sha(test_evidence),'records':records,'benchmark_sha256':sha(scratch/'benchmark.pkl'),'selection_sha256':sha(scratch/'selection.pkl'),'selection_normalizers':selection.stats,'selection_intercepts':selection.alpha,'hard_cutoff':selection.cut,'access_events':vault.events,'development_seconds':time.monotonic()-start,'versions':{k:version(k) for k in ['numpy','pandas','scipy','scikit-learn','joblib']}}
    assert len(records)==41
    manifest['development_sha256']=hashlib.sha256(json.dumps(records,sort_keys=True).encode()).hexdigest()
    p=scratch/'global_lock.json'
    if p.exists():raise FileExistsError('Global lock already exists')
    p.write_text(json.dumps(manifest,indent=2)+'\n')
    print('Global development lock written, no final labels accessed',flush=True)
    return manifest

def validated_lock(scratch):
    root=Path(scratch);lock=json.loads((root/'global_lock.json').read_text())
    assert lock['complete'] and lock['code_sha256']==code_hashes()
    assert lock['plan_sha256']==sha('docs/PHASE2_PLAN.md')
    assert lock['ingestion_sha256']==sha(root/'ingestion.json')
    assert lock['benchmark_sha256']==sha(root/'benchmark.pkl') and lock['selection_sha256']==sha(root/'selection.pkl')
    assert {(r['scenario'],r['seed']) for r in lock['records']}=={(s,k) for s in ['s1','s2'] for k in SEEDS}|{('hard',1001)}
    for row in lock['records']:assert sha(root/row['artifact'])==row['sha256']
    return lock

def intervals(values):
    finite=np.isfinite(values);n=int(finite.sum())
    return (float(np.quantile(values[finite],.025)),float(np.quantile(values[finite],.975)),n) if n>=950 else (np.nan,np.nan,n)

def diagnostics(selection,prop,X,F,scenario,seed,period,A):
    p=selection.probability(X,F,scenario);e=prop.predict(X);w=prop.weights(X)
    rows=[]
    for group,mask in [('all',np.ones(len(X),bool)),('approved',A),('rejected',~A)]:
        z=w[mask];estimated=e[mask];known=p[mask]
        row=dict(scenario=scenario,seed=seed,period=period,group=group,n=int(mask.sum()),approval_share=float(A.mean()),true_zero_support_share=float((known==0).mean()),ess=float(z.sum()**2/np.dot(z,z)),cap_share=float((z>=20).mean()),propensity_clip_share=float(((estimated<.01)|(estimated>.99)).mean()),weight_mean=float(z.mean()),selection_brier=float(np.mean((estimated-A[mask])**2)),known_estimated_mse=float(np.mean((estimated-known)**2)))
        for q in [0,.01,.1,.5,.9,.99,1]:
            for name,a in [('known_p',known),('estimated_p',estimated),('weight',z)]:row[f'{name}_q{q}']=float(np.quantile(a,q))
        rows.append(row)
    return rows

def evaluate(scratch,out):
    start=time.monotonic();root=Path(scratch);out=Path(out)
    if out.exists():raise FileExistsError('Use new aggregate evaluation directory')
    lock=validated_lock(root);X,F,vault=load_features(root)
    vault.unlock(lock)
    y=vault.view('holdout',role='evaluation').y
    months=np.load(root/'holdout_month.npy');_,months=np.unique(months,return_inverse=True)
    assert len(np.unique(months))==12
    D=draws();assert np.array_equal(D,independent_draws())
    M=np.vstack([np.ones(12,int),D]);out.mkdir(parents=True)
    selection=load(root/'selection.pkl');benchmark=load(root/'benchmark.pkl')
    bm=benchmark.predict(X['holdout']);bm_raw=benchmark.raw(X['holdout'])
    point_rows=[];uncertainty=[];contrasts=[];seed_means=[];verifications=[];diags=[];calibration=[];composition=[];accounting=[]
    sample_arrays={};production={};independent_arrays={};boot_cache={};h3={};independent_h3={};raw_checks=[];fuzzy_diagnostics=[]
    max_point_error=0.;max_boot_error=0.
    for scenario in SCENARIOS:
        for seed in ([1001] if scenario=='hard' else SEEDS):
            print('Evaluate/verify bootstrap',scenario,seed,flush=True)
            cards,prop,q=load(root/f'{scenario}_{seed}.pkl');cards={1:benchmark,**cards}
            A={p:selection.approve(X[p],F[p],scenario,seed,p) for p in PERIODS}
            for p in PERIODS:diags.extend(diagnostics(selection,prop,X[p],F[p],scenario,seed,p,A[p]))
            final=A['holdout']
            independent_mask=approval(X['holdout'],F['holdout'],scenario,seed,4,selection.stats,selection.alpha,selection.cut)
            np.testing.assert_array_equal(final,independent_mask)
            predictions={k:card.predict(X['holdout']) for k,card in cards.items()}
            raw={k:card.raw(X['holdout']) for k,card in cards.items()}
            source_q=cards[2].raw(X['train'])
            fuzzy_diagnostics.append(dict(scenario=scenario,seed=seed,model2_C=cards[2].C,model4_C=cards[4].C,training_probability_clipped=int(((source_q<1e-6)|(source_q>1-1e-6)).sum()),inherited_maps_identical=fingerprint(cards[2].woe)==fingerprint(cards[4].woe),final_raw_max_difference=float(np.abs(raw[4]-raw[2]).max())))
            save(root/f'predictions_{scenario}_{seed}.pkl',dict(predictions=predictions,raw=raw,A=final))
            arrays={}
            for group,mask in [('all',np.ones(len(y),bool)),('approved',final),('rejected',~final)]:
                for k,prediction in predictions.items():
                    key=(k,group)
                    if k==1 and group=='all' and 'benchmark_all' in boot_cache:
                        actual,verified=boot_cache['benchmark_all']
                    else:
                        actual=all_metrics(y[mask],prediction[mask],months[mask],M)
                        verified=np.vstack([direct(y[mask],prediction[mask]),bootstrap(y[mask],prediction[mask],months[mask],independent_draws())])
                        if k==1 and group=='all':boot_cache['benchmark_all']=(actual,verified)
                    if not np.array_equal(np.isnan(actual),np.isnan(verified)):raise ValueError('Independent undefined metric discrepancy')
                    error=np.nanmax(np.abs(actual-verified))
                    if error>1e-10:raise ValueError(f'Independent metric gate failed: {error}')
                    max_boot_error=max(max_boot_error,float(error));arrays[key]=actual;production[scenario,seed,k,group]=actual;independent_arrays[scenario,seed,k,group]=verified
                    bootfile=root/f'bootstrap_{scenario}_{seed}_{k}_{group}.npy';np.save(bootfile,actual)
                    header=dict(scenario=scenario,seed=seed,model=k,group=group)
                    row={**header,'n':int(mask.sum()),'events':int(y[mask].sum()),'nonevents':int((1-y[mask]).sum()),**dict(zip(NAMES,actual[0]))}
                    raw_metric=direct(y[mask],raw[k][mask])
                    for name,value in zip(NAMES,raw_metric):row['raw_'+name]=value
                    point_rows.append(row)
                    for i,name in enumerate(NAMES):
                        lo,hi,n=intervals(actual[1:,i]);vlo,vhi,vn=intervals(verified[1:,i])
                        if not np.allclose([lo,hi],[vlo,vhi],rtol=0,atol=1e-10,equal_nan=True) or n!=vn:raise ValueError('Independent interval gate failed')
                        uncertainty.append({**header,'metric':name,'lower':lo,'upper':hi,'valid_replicates':n,'replicates':1000})
                    verifications.append({**header,'point_and_1000_bootstrap_metrics':'PASS','max_absolute_error':error,'counts_exact':True})
                    # Fixed-bin calibration display evidence, no model refitting.
                    bins=np.minimum((prediction[mask]*10).astype(int),9);yy=y[mask];pp=prediction[mask]
                    for band in range(10):
                        b=bins==band;n=int(b.sum());ev=int(yy[b].sum());supported=n>=100 and ev>=10 and n-ev>=10
                        calibration.append({**header,'bin':band,'n':n,'events':ev if supported else np.nan,'supported':supported,'predicted':float(pp[b].mean()) if supported else np.nan,'observed':float(yy[b].mean()) if supported else np.nan})
            for group in ['all','approved','rejected']:
                for a,b in PAIRS:
                    delta=arrays[a,group]-arrays[b,group]
                    independent_delta=independent_arrays[scenario,seed,a,group]-independent_arrays[scenario,seed,b,group]
                    np.testing.assert_allclose(delta,independent_delta,rtol=0,atol=1e-10,equal_nan=True)
                    for i,name in enumerate(NAMES):
                        lo,hi,n=intervals(delta[1:,i]);contrasts.append(dict(scenario=scenario,seed=seed,group=group,model_a=a,model_b=b,metric=name,difference=delta[0,i],lower=lo,upper=hi,valid_replicates=n))
                    if group=='rejected' and (a,b)==(3,1):
                        h3[scenario,seed]=delta[:,3];independent_h3[scenario,seed]=independent_delta[:,3]
            # Label-free fixed segment composition by period and selected group.
            for period in PERIODS:
                frame=X[period]
                segments=pd.read_parquet(root/(period+'_segments.parquet'))
                for field,column in [('dti','dti_segment'),('employment','employment_segment')]:
                    labels=segments[column]
                    for group,mask in [('all',np.ones(len(frame),bool)),('approved',A[period]),('rejected',~A[period])]:
                        for band,n in labels[mask].value_counts().items():composition.append(dict(scenario=scenario,seed=seed,period=period,group=group,field=field,band=band,n=int(n),total=int(mask.sum())))
            accounting.append(dict(scenario=scenario,seed=seed,models=4,groups=3,replicates=1000,fit_source_seed=seed,deterministic=False))
    # Expand deterministic stress configuration accounting without pretending repeats are independent fits.
    def repeat(rows):
        hard=[r for r in rows if r.get('scenario')=='hard']
        return rows+[{**r,'seed':seed} for seed in SEEDS[1:] for r in hard]
    point_rows=repeat(point_rows);uncertainty=repeat(uncertainty);contrasts=repeat(contrasts);verifications=repeat(verifications);diags=repeat(diags);calibration=repeat(calibration);composition=repeat(composition)
    accounting=[r for r in accounting if r['scenario']!='hard']+[dict(scenario='hard',seed=seed,models=4,groups=3,replicates=1000,fit_source_seed=1001,deterministic=True) for seed in SEEDS]
    # Shared replicate axes are averaged across seeds before percentile intervals.
    for scenario in SCENARIOS:
        for group in ['all','approved','rejected']:
            for a,b in PAIRS:
                values=np.stack([production[scenario,1001 if scenario=='hard' else seed,a,group]-production[scenario,1001 if scenario=='hard' else seed,b,group] for seed in SEEDS])
                for i,name in enumerate(NAMES):
                    independently=np.stack([independent_arrays[scenario,1001 if scenario=='hard' else seed,a,group]-independent_arrays[scenario,1001 if scenario=='hard' else seed,b,group] for seed in SEEDS])
                    np.testing.assert_allclose(values,independently,rtol=0,atol=1e-10,equal_nan=True)
                    mean=values[:,:,i].mean(axis=0);lo,hi,n=intervals(mean[1:]);pts=values[:,0,i]
                    seed_means.append(dict(scenario=scenario,group=group,model_a=a,model_b=b,metric=name,mean=pts.mean(),selection_sd=pts.std(ddof=1),minimum=pts.min(),maximum=pts.max(),sampling_lower=lo,sampling_upper=hi,valid_replicates=n))
    # H3 preserves scenario, seed and shared month-replicate pairing.
    values=np.stack([h3['s2',seed]-h3['s1',seed] for seed in SEEDS]);mean=values.mean(axis=0);lo,hi,n=intervals(mean[1:])
    independent_values=np.stack([independent_h3['s2',seed]-independent_h3['s1',seed] for seed in SEEDS])
    np.testing.assert_allclose(values,independent_values,rtol=0,atol=1e-10,equal_nan=True)
    h3row=dict(hypothesis='H3',mean=mean[0],selection_sd=values[:,0].std(ddof=1),sampling_lower=lo,sampling_upper=hi,valid_replicates=n)
    csv(out,'fuzzy_diagnostics.csv',repeat(fuzzy_diagnostics));csv(out,'metrics.csv',point_rows);csv(out,'sampling_intervals.csv',uncertainty);csv(out,'paired_contrasts.csv',contrasts);csv(out,'seed_averaged_contrasts.csv',seed_means);csv(out,'h3.csv',[h3row]);csv(out,'independent_checks.csv',verifications);csv(out,'propensity_diagnostics.csv',diags);csv(out,'calibration_bins.csv',calibration);csv(out,'composition.csv',composition);csv(out,'accounting.csv',accounting)
    summary=pd.DataFrame(point_rows).groupby(['scenario','model','group'])[NAMES].agg(['mean','std','min','max']);summary.columns=['_'.join(c) for c in summary.columns];summary.to_csv(out/'seed_variation.csv',float_format='%.17g')
    public={k:v for k,v in lock.items() if k not in ['records','access_events']};public['records']=[{k:v for k,v in r.items() if k!='artifact'} for r in lock['records']]
    public.update(global_lock_sha256=sha(root/'global_lock.json'),evaluation_seconds=time.monotonic()-start,gate_c_numeric='PASS',independent_max_error=max_boot_error,configurations=60,metric_rows=len(point_rows),bootstrap_replicates=1000,access_events=vault.events)
    (out/'run_manifest.json').write_text(json.dumps(public,indent=2)+'\n')
    print('Evaluation and independent arithmetic complete',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['ingest','develop','evaluate']);p.add_argument('--scratch',required=True,type=Path);p.add_argument('--atlas',type=Path);p.add_argument('--out',type=Path);p.add_argument('--test-evidence',type=Path);a=p.parse_args()
    if a.command=='ingest':ingest(Path(os.environ['LENDINGCLUB_DATA_DIR'])/'accepted_2007_to_2018Q4.csv.gz',a.scratch,a.atlas)
    elif a.command=='develop':develop(a.scratch,a.test_evidence)
    else:evaluate(a.scratch,a.out)
