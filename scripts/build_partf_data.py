"""Prepare presentation content from frozen aggregates, without model access."""
import csv
from decimal import Decimal,localcontext
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/tables/part_f'
CLAIMS=[]


def source(file,where,column):
    return dict(kind='csv',file=file,where=where,column=column)


def read(spec):
    if spec['kind']=='csv':
        rows=list(csv.DictReader((ROOT/spec['file']).open()))
        rows=[r for r in rows if all(r[k]==str(v) for k,v in spec['where'].items())]
        assert len(rows)==1
        return float(rows[0][spec['column']])
    if spec['kind']=='json':
        value=json.loads((ROOT/spec['file']).read_text())
        for key in spec['path']:value=value[key]
        return value
    if spec['kind']=='plan':
        assert spec['token'] in (ROOT/spec['file']).read_text()
        return float(spec['token'])
    args=[read(s) for s in spec['args']]
    if spec['kind']=='sub':return args[0]-args[1]
    if spec['kind']=='neg':return -args[0]
    if spec['kind']=='sum':return sum(args)
    if spec['kind']=='percent':return args[0]*100
    raise ValueError(spec)


def claim(key,slide,spec,fmt='.6f'):
    value=read(spec)
    reported=format(int(value),',d') if fmt=='n' else format(value,fmt)
    CLAIMS.append(dict(id=key,slide=slide,spec=spec,format=fmt,reported=reported,value=value))
    return reported


def main():
    CLAIMS.clear()
    funnel='reports/tables/cohort_bridge/funnel.csv'
    periods='reports/tables/atlas_method_audit/periods.csv'
    summary='reports/tables/part_c/results/model_summary.csv'
    contrasts='reports/tables/part_c/results/seed_averaged_contrasts.csv'
    dist='reports/tables/cohort_bridge/distributions.csv'
    manifest='reports/tables/part_c/results/run_manifest.json'
    cohort=claim('cohort',3,source(funnel,dict(stage='atlas'),'records'),'n')
    counts=[claim('funnel_'+stage,3,source(funnel,dict(stage=stage),'records'),'n') for stage in ['accepted_all','accepted_window','eligible_36','atlas']]
    excluded=claim('excluded',3,dict(kind='sub',args=[source(funnel,dict(stage='eligible_36'),'records'),source(funnel,dict(stage='atlas'),'records')]),'n')
    part=[]
    for period,label,dates,purpose in [('train','Training','Jan 2009 to Dec 2012','Fit maps and coefficients'),('tune','Tuning','Jan to Jun 2013','Choose regularization'),('calibration','Calibration','Jul to Dec 2013','Fit probability calibration'),('policy','Policy','Jan to Jun 2014','Frozen diagnostics'),('holdout','Evaluation','Jul 2014 to Jun 2015','Final comparison')]:
        n=claim('period_'+period,3,source(periods,dict(period=period),'loans'),'n')
        part.append(dict(label=label,dates=dates,n=n,purpose=purpose))
    groups=['accepted_all','accepted_window','atlas','rejected_window']
    population=[]
    for group,label in zip(groups,['All accepted loans','Window accepted loans','Atlas cohort','Window rejected applications']):
        where=dict(group=group,year='ALL',field='dti')
        rows=[r for r in csv.DictReader((ROOT/dist).open()) if all(r[k]==v for k,v in where.items())]
        high=[r for r in rows if r['band'] in ['[30,40)','[40,50)','[50,100)','100+']]
        # Preserve the exact original Phase 1 band names rather than recutting.
        if not high:raise AssertionError('DTI bands not found')
        spec=dict(kind='percent',args=[dict(kind='sum',args=[source(dist,dict(where,band=r['band']),'share_valid') for r in high])])
        pct=claim('dti_'+group,4,spec,'.2f')
        one=rows[0]
        n=claim('population_'+group,4,source(dist,dict(where,band=one['band']),'total'),'n')
        valid=claim('valid_'+group,4,source(dist,dict(where,band=one['band']),'valid'),'n')
        population.append(dict(label=label,pct=pct,n=n,valid=valid,value=read(spec)/100))
    comparisons=[]
    for scenario in ['s1','s2','hard']:
        models=[]
        for model in [1,2,3,4]:
            where=dict(scenario=scenario,model=model,group='rejected')
            brier=claim(f'brier_{scenario}_{model}',6,source(summary,where,'brier'))
            if model==2:delta=0;lo=0;hi=0
            else:
                w=dict(scenario=scenario,group='rejected',model_a=2 if model==1 else model,model_b=1 if model==1 else 2,metric='brier')
                def cs(column):
                    s=source(contrasts,w,column)
                    return dict(kind='neg',args=[s]) if model==1 else s
                delta=float(claim(f'delta_{scenario}_{model}',6,cs('mean'),'.8f'))
                lo=float(claim(f'lower_{scenario}_{model}',6,cs('sampling_upper' if model==1 else 'sampling_lower'),'.8f'))
                hi=float(claim(f'upper_{scenario}_{model}',6,cs('sampling_lower' if model==1 else 'sampling_upper'),'.8f'))
            models.append(dict(model=model,brier=brier,delta=delta,lower=lo,upper=hi))
        ns=[]
        for col in ['n_min','n_max']:ns.append(claim(f'n_{scenario}_{col}',6,source(summary,dict(scenario=scenario,model=2,group='rejected'),col),'n'))
        comparisons.append(dict(scenario=scenario,models=models,n=ns))
    rates=[]
    for scenario in ['s1','s2','hard']:
        where=dict(scenario=scenario,model=2,group='rejected')
        pred=claim('pred_'+scenario,7,dict(kind='percent',args=[source(summary,where,'predicted')]),'.2f')
        obs=claim('obs_'+scenario,7,dict(kind='percent',args=[source(summary,where,'observed')]),'.2f')
        rates.append(dict(scenario=scenario,predicted=float(pred)/100,observed=float(obs)/100,pred=pred,obs=obs))
    gap=claim('hard_gap',7,dict(kind='percent',args=[dict(kind='sub',args=[source(summary,dict(scenario='hard',model=2,group='rejected'),'observed'),source(summary,dict(scenario='hard',model=2,group='rejected'),'predicted')])]),'.2f')
    params={}
    for key,path in [('a1',['selection_intercepts','s1']),('a2',['selection_intercepts','s2']),('cutoff',['hard_cutoff'])]:
        params[key]=read(dict(kind='json',file=manifest,path=path))
    threshold=claim('threshold',6,dict(kind='plan',file='docs/PHASE2_PLAN.md',token='0.001'),'.3f')
    cutoff=claim('cutoff',5,dict(kind='json',file=manifest,path=['hard_cutoff']),'.4f')
    lower=claim('smooth_lower',5,dict(kind='percent',args=[dict(kind='plan',file='docs/PHASE2_PLAN.md',token='0.05')]),'.0f')
    upper=claim('smooth_upper',5,dict(kind='percent',args=[dict(kind='plan',file='docs/PHASE2_PLAN.md',token='0.95')]),'.0f')
    numerator=source('reports/tables/part_c/results/hypotheses.csv',dict(hypothesis='H2',scenario='s1'),'estimate')
    denominator=dict(kind='plan',file='docs/PHASE2_PLAN.md',token='0.001')
    with localcontext() as context:
        context.prec=60
        rows=[r for r in csv.DictReader((ROOT/numerator['file']).open()) if r['hypothesis']=='H2' and r['scenario']=='s1']
        assert len(rows)==1
        ratio=-Decimal(rows[0]['estimate'])/Decimal(denominator['token'])*100
        fraction=format(ratio,'.2f')
    CLAIMS.append(dict(id='primary_threshold_fraction',slide=6,spec=dict(kind='threshold_percentage',numerator=numerator,denominator=denominator),format='.2f',reported=fraction,value=str(ratio)))
    data=dict(cohort=cohort,funnel=counts,excluded=excluded,periods=part,population=population,comparisons=comparisons,rates=rates,gap=gap,params=params,threshold=threshold,cutoff=cutoff,lower=lower,upper=upper,primary_fraction=fraction)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'content.json').write_text(json.dumps(data,indent=2)+'\n')
    (OUT/'numerical_claims.json').write_text(json.dumps(CLAIMS,indent=2)+'\n')


if __name__=='__main__':main()
