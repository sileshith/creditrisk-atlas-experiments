"""Generate Part C handoff and three figures from saved aggregates only."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

T=Path('reports/tables/part_c/results');F=Path('reports/figures');F.mkdir(exist_ok=True)

def md(frame):
    def value(v):
        if isinstance(v,(float,np.floating)):return f'{v:.6g}'
        return str(v).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+['| '+' | '.join(value(v) for v in row)+' |' for row in frame.itertuples(index=False,name=None)])

composition_raw=pd.read_csv(T/'composition.csv')
composition_rows=[]
keys=['scenario','seed','period','group','field']
for identity,frame in composition_raw.groupby(keys,sort=False):
    bands=['[0,10)','[10,20)','[20,30)','[30,40)','[40,50)','[50,100)','100+'] if identity[-1]=='dti' else ['<1 year','1-4 years','5-9 years','10+ years']
    counts=frame.set_index('band').n.reindex(bands+['missing','invalid'],fill_value=0)
    total=int(frame.total.iloc[0]);valid=int(counts.reindex(bands).sum())
    assert counts.sum()==total
    for band,n in counts.items():
        composition_rows.append(dict(zip(keys,identity)) | dict(band=band,n=int(n),total=total,valid=valid,share_all=n/total if total else np.nan,share_valid=n/valid if valid and band in bands else np.nan))
pd.DataFrame(composition_rows).to_csv(T/'composition_complete.csv',index=False,float_format='%.17g')

m=pd.read_csv(T/'metrics.csv');d=pd.read_csv(T/'propensity_diagnostics.csv');c=pd.read_csv(T/'seed_averaged_contrasts.csv');h3=pd.read_csv(T/'h3.csv');fuzzy=pd.read_csv(T/'fuzzy_diagnostics.csv');manifest=json.loads((T/'run_manifest.json').read_text())
summary=m.groupby(['scenario','model','group']).agg(n_min=('n','min'),n_max=('n','max'),auc=('auc','mean'),gini=('gini','mean'),ks=('ks','mean'),brier=('brier','mean'),brier_selection_sd=('brier','std'),predicted=('predicted','mean'),observed=('observed','mean')).reset_index()
summary.to_csv(T/'model_summary.csv',index=False,float_format='%.17g')
primary=c[(c.group=='rejected')&(c.metric=='brier')].copy()
primary['interpretation']=primary.apply(lambda r:'interval includes zero' if r.sampling_lower<=0<=r.sampling_upper else 'negative difference' if r['mean']<0 else 'positive difference',axis=1)
primary['practical_0_001_change']=primary['mean'].abs()>=.001
hypotheses=[]
for scenario in ['s1','s2']:
 row=primary[(primary.scenario==scenario)&(primary.model_a==2)&(primary.model_b==1)].iloc[0]
 hypotheses.append(dict(hypothesis='H1',scenario=scenario,contrast='M2 minus M1 rejected Brier',estimate=row['mean'],sampling_lower=row.sampling_lower,sampling_upper=row.sampling_upper,predicted_direction='positive',direction_observed=bool(row['mean']>0)))
for name,model in [('H2',3),('H4',4)]:
 row=primary[(primary.scenario=='s1')&(primary.model_a==model)&(primary.model_b==2)].iloc[0]
 hypotheses.append(dict(hypothesis=name,scenario='s1',contrast=f'M{model} minus M2 rejected Brier',estimate=row['mean'],sampling_lower=row.sampling_lower,sampling_upper=row.sampling_upper,predicted_direction='negative',direction_observed=bool(row['mean']<0)))
r=h3.iloc[0];hypotheses.append(dict(hypothesis='H3',scenario='s2 minus s1',contrast='M3 minus M1 rejected Brier gap',estimate=r['mean'],sampling_lower=r.sampling_lower,sampling_upper=r.sampling_upper,predicted_direction='positive',direction_observed=bool(r['mean']>0)))
hyp=pd.DataFrame(hypotheses);hyp.to_csv(T/'hypotheses.csv',index=False,float_format='%.17g')
# An inherited-map matched-C deviation must respect the prefit stationary-solution check.
same=fuzzy[(fuzzy.model2_C==fuzzy.model4_C)&(fuzzy.training_probability_clipped==0)]
if not fuzzy.inherited_maps_identical.all():raise ValueError('Fuzzy map provenance gate failed')
if len(same) and (same.final_raw_max_difference>1e-5).any():raise ValueError('Unexplained fuzzy stationary-solution deviation')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':140})
# Figure 1: approval by period and propensity/weight stability, no outcome-based rule selection.
fig,axes=plt.subplots(1,2,figsize=(12,4.6),layout='constrained')
q=d[d.group=='all'];periods=['train','tune','calibration','policy','holdout']
for scenario,label in [('s1','Observed selection'),('s2','Hidden FICO selection'),('hard','Hard cutoff')]:
 g=q[q.scenario==scenario].groupby('period').approval_share.mean().reindex(periods)
 axes[0].plot(periods,g,marker='o',label=label)
 w=d[(d.scenario==scenario)&(d.group=='approved')&(d.period=='holdout')]
 axes[1].scatter(np.repeat(label,len(w)),w.ess/w.n,s=15,alpha=.5)
axes[0].set(ylabel='Simulated approval proportion',ylim=(0,1));axes[0].tick_params(axis='x',rotation=25);axes[0].legend(fontsize=8)
axes[1].set(ylabel='Weighted ESS / approved count');axes[1].tick_params(axis='x',rotation=15)
training_approval=q[(q.scenario=='s1')&(q.period=='train')].approval_share.mean()
fig.suptitle(f'Observed-feature rule approves {100*training_approval:.1f}% of training loans')
fig.savefig(F/'p2c_01_selection.png');plt.close(fig)
# Figure 2 uses paired sampling intervals of seed-average differences, selection SD separate in tables.
fig,axes=plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
for ax,scenario in zip(axes,['s1','s2','hard']):
 rows=primary[(primary.scenario==scenario)&(primary.model_b==2)&primary.model_a.isin([3,4])].sort_values('model_a')
 x=rows['mean'].to_numpy();lo=rows.sampling_lower.to_numpy();hi=rows.sampling_upper.to_numpy()
 ax.hlines([0,1],lo,hi);ax.plot(x,[0,1],'o')
 ax.axvline(0,color='gray',linestyle='--');ax.set_yticks([0,1],['Estimated IPW','Fuzzy']);ax.set_title(scenario);ax.set_xlabel('Difference in Brier')
 ax.ticklabel_format(axis='x',style='sci',scilimits=(0,0));ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
primary_value=primary[(primary.scenario=='s1')&(primary.model_a==3)&(primary.model_b==2)]['mean'].iloc[0]
fig.suptitle(f'Scenario 1 weighting changes rejected Brier by {primary_value:+.5f}')
fig.savefig(F/'p2c_02_corrections.png');plt.close(fig)
# Figure 3 exposes mean prediction versus observed frequency in the primary group.
fig,axes=plt.subplots(1,3,figsize=(13,4.4),layout='constrained')
for ax,scenario in zip(axes,['s1','s2','hard']):
 rows=summary[(summary.scenario==scenario)&(summary.group=='rejected')].sort_values('model');x=np.arange(4)
 ax.bar(x-.18,rows.predicted,.36,label='Predicted');ax.bar(x+.18,rows.observed,.36,label='Observed')
 ax.set_xticks(x,['All-loan','Approved','IPW','Fuzzy'],rotation=20);ax.set_title(scenario);ax.set_ylabel('Charge-off probability / share');ax.set_ylim(0,1.15*summary[summary.group=='rejected'][['predicted','observed']].max().max())
axes[0].legend(fontsize=8)
rejected_summary=summary[summary.group=='rejected']
largest_gap=(rejected_summary.predicted-rejected_summary.observed).abs().max()
fig.suptitle(f'For simulated rejections, largest mean rate gap is {100*largest_gap:.2f} percentage points')
fig.savefig(F/'p2c_03_group_rates.png');plt.close(fig)
benchmark=summary[(summary.scenario=='s1')&(summary.model==1)&(summary.group=='all')].iloc[0]
text='''# Part C: Mock rejection experiment

This is a chronological simulation within already accepted Atlas loans, not real reject inference validation. The preregistered design and all scientific constants were fixed before real fitting. No Part D notebook or later phase is included.

## Design, access and lock evidence

- [Preregistered plan](PHASE2_PLAN.md), commit `6afbe520b541e421f6bd1a91ef2aaaffe9476c08`.
- [Prospective access clarification](PART_C_ACCESS_CLARIFICATION.md): isolated ingestion can establish eligibility and populate a vault. Models 2-4 receive approved labels only, while final labels are denied before the global lock.
- [Prefit implementation tests](../reports/tables/part_c/prefit_tests.json), including a complete synthetic run, preceded real fitting.
- [Global-lock and runtime manifest](../reports/tables/part_c/results/run_manifest.json), [configuration accounting](../reports/tables/part_c/results/accounting.csv) and [independent checks](../reports/tables/part_c/results/independent_checks.csv).

The four methods are the idealized all-loan benchmark, approved-only fitting, estimated inverse probability weighting, and fuzzy augmentation. Preprocessing and coefficient fitting use training only. Tuning selects regularization, calibration fits the registered sigmoid, and policy does not choose anything. Original Atlas instead refitted on train plus tune. The benchmark's privileged development labels were isolated until all selected-method development choices were complete.

## Scientific findings

The following hypotheses were registered, not selected after seeing results. Negative Brier differences favor the first method. Sampling intervals use shared month-block draws, averaged over matched selection seeds. Their approximate interpretation is separate from variation between selection seeds.

'''+md(hyp)+'''

The direction flag reports the point-estimate prediction, not a significance claim. An interval containing zero is inconclusive about direction. An absolute Brier difference below the preregistered practical threshold is small even if its interval excludes zero. No negative or inconclusive result was removed and no setting was changed to make a correction look successful.

### All models, scenarios and evaluation groups

'''+md(summary)+'''

This table shows each method's seed-average metrics and actual subgroup-count range. Full and approved groups are reported alongside simulated-rejected loans. Brier selection SD describes variation across random selections of the same archive. Predicted and observed refer to the canonical final charge-off outcome, not a fixed-horizon default rate. [Full per-seed metrics](../reports/tables/part_c/results/metrics.csv) and [per-seed sampling intervals](../reports/tables/part_c/results/sampling_intervals.csv) retain every registered result.

### Paired probability-error comparisons

'''+md(primary[['scenario','model_a','model_b','mean','selection_sd','sampling_lower','sampling_upper','interpretation','practical_0_001_change']])+'''

The table separates selection variation from paired sampling intervals. The primary correction contrast is Scenario 1 estimated IPW minus approved-only Brier among simulated-rejected loans. H3 subtracts the two scenario benchmark gaps within the same seed and shared bootstrap replicate before averaging. It is not a pure causal FICO effect because the selected populations differ. [All metric contrasts](../reports/tables/part_c/results/paired_contrasts.csv) and [seed-averaged contrasts](../reports/tables/part_c/results/seed_averaged_contrasts.csv) also cover AUC, Gini, KS and calibration rates.

### Benchmark comparison

'''+f'The new all-loan benchmark has full-period ROC-AUC {benchmark.auc:.8f} and Brier {benchmark.brier:.8f}. The frozen original Atlas reference is ROC-AUC 0.6249 and Brier 0.1231, at its published precision. Differences are expected from the registered T-only fit, quantile-only cuts without monotone pooling, distinct reserved missing categories, C selection and fixed sigmoid calibration. The experiment was not changed to match Atlas. These procedural differences are verified, but no factorial ablation identifies each separate contribution to the metric difference.\n\n'+'''
### Selection, weighting and fuzzy behavior

![Simulated selection and weight support](../reports/figures/p2c_01_selection.png)

The chart shows simulated approval by chronological period and the effective weighted sample fraction. This matters because rules fixed on training can transfer differently to later populations. Finite estimated weights do not establish actual support under the hard cutoff. [Propensity and weight diagnostics](../reports/tables/part_c/results/propensity_diagnostics.csv) include known/estimated probability quantiles, clipping/cap fractions, ESS, approval proportions and true zero-support mass. Known simulator probabilities never replace estimated propensities in Model 3.

![Paired correction comparisons](../reports/figures/p2c_02_corrections.png)

The chart shows paired Brier differences for corrections relative to approved-only fitting, with sampling intervals. Selection variability is reported separately in the tables. It answers whether these registered corrections helped under the simulated mechanisms. It does not establish real rejection performance, universal correction effectiveness or business savings.

![Predicted versus observed charge-off](../reports/figures/p2c_03_group_rates.png)

The chart compares mean predictions with observed charge-off shares among simulated-rejected loans. Calibration and discrimination are different properties. Aggregate agreement does not prove individual probabilities are correct. [Supported calibration bins](../reports/tables/part_c/results/calibration_bins.csv) use fixed bins with unsupported outcome cells suppressed. [Composition tables](../reports/tables/part_c/results/composition_complete.csv) retain Phase 1 DTI and employment bands, including missing and invalid categories, by period and simulated selection group.

The hard-cutoff case has true zero approval probability outside its boundary. IPW there is explicitly a misspecified extrapolation diagnostic, not a justified support correction. Its identical fits are cached and repeated only for configuration accounting. Benchmark fits are also cached rather than presented as independent fits. Both smooth mechanisms use every registered seed and coupled uniforms.

Fuzzy augmentation inherits approved-only maps and uses the source model's raw probabilities. At matching regularization with unclipped probabilities, its added rows have zero likelihood gradient at the source coefficients. Near-identical predictions are therefore expected in that case. [Fuzzy diagnostics](../reports/tables/part_c/results/fuzzy_diagnostics.csv) record C differences, probability clipping, inherited-map equality and raw-prediction deviations. A matched-C unclipped deviation beyond the prefit numerical check stops reporting rather than being tuned away.

## Numerical verification and uncertainty limits

Independent arithmetic uses weighted tied ranks and descending grouped ECDFs without importing production metric functions. It reconstructs final masks and the same month draws independently, checks counts and all calibrated point/replicate metric arrays within the registered tolerance, and checks percentile intervals. Pairing remains intact across models, selection seeds and scenarios. This verifies arithmetic and bookkeeping, not historical data availability or estimator validity.

The sample has few month blocks, is retrospective and cannot reliably identify repeat borrowers. Bootstrap intervals are exploratory. Selection SD is conditional on this observed cohort. It is not a confidence interval over future people and is not combined with sampling variation into a single interval. Undefined or unavailable results are disclosed rather than replaced by zero.

## Beginner-friendly explanation and limitations

A chronological split asks whether patterns learned from earlier origination periods transfer to later loans. Leakage means letting information influence a decision when that step is not allowed to see it. The vault and actual-pipeline perturbation tests enforce the registered computational boundary, not a verified historical as-of replay.

A WoE scorecard bins predictors and compares good/bad class shares, then logistic regression combines those features into probabilities. Missing categories remain explicit. Selection bias arises when observed training outcomes come from a selected subset. Selective labels are outcomes missing because those people were not approved. Here the missingness is simulated among loans whose repayment outcomes are already known to the private evaluator.

A propensity is an estimated simulated approval probability. IPW gives more influence to approved loans that are less likely to be observed, subject to estimated-model error and weight caps. Fuzzy augmentation supplies fractional good/bad copies using another model's guesses. It adds assumptions, not independent outcome observations. AUC measures ranking, Gini rescales AUC, KS measures class separation along scores, and Brier measures probability error. Calibration compares probabilities with outcome frequencies. Drift describes changing populations or scores over time.

Every original limitation remains. All loans were accepted by LendingClub and then selected for final resolved status. The target is not a twelve-month PD. Exact historical feature snapshots and outcome availability are unverified, contractual terms can overlap later periods, and repeated borrowers cannot reliably be identified. The original final period has already been reported, so this is not a newly untouched population. Hidden FICO, model misspecification, clipping and support failure limit correction claims. Employment length remains a data quality warning. No causal effect, real approval rate, accounting loss, savings, production readiness or FICO affiliation is established.

AI assisted implementation, validation and writing. Numerical findings come from saved aggregate files. Dataset credit and the original AI-assistance disclosure remain in the README. The independent metric verifier does not constitute an independent scientific review of the conclusions.

Part C must receive independent Gate C review before Part D is authorized. No push or original Atlas modification is part of this work.
'''
Path('docs/PART_C_RESULTS.md').write_text(text)
private=Path('private');private.mkdir(exist_ok=True)
notes='''# Private credit-risk interview preparation

## Thirty-second explanation

I tested how artificial approval selection changes what a scorecard learns from previously accepted loans. I compared all-loan, approved-only, weighting and fuzzy scorecards using chronological periods. I preregistered the design, kept rejected labels behind a vault and verified metrics separately. The simulation does not validate performance for real rejected applicants.

## Two-minute explanation

Atlas maps borrower populations, eligibility boundaries and uncertainty. I began with its verified resolved-loan cohort and froze the chronological roles. I simulated one approval rule using scorecard-visible inputs and another also using hidden FICO. A hard cutoff tested the failure of probability support. I fitted all preprocessing and coefficients on training only, chose regularization on tuning and fitted calibration separately. The idealized benchmark can see all development outcomes, but the other methods receive approved true labels only. Weighting estimates mock approval probability without FICO. Fuzzy augmentation uses approved-only predictions as fractional labels. I used all registered seeds and paired month resampling, reported ranking and probability error separately, and independently reproduced the arithmetic. The results and their uncertainty are in the saved tables below. No correction is automatically reliable. Historical feature/outcome timing, repeated borrowers, selection and the already-used final period remain limitations.

## Five hard questions

1. **Does this solve actual reject inference?** No. Real rejected applicants have missing repayment outcomes, while this experiment hides already-known accepted-loan outcomes under artificial rules.
2. **Why might IPW fail?** The propensity model can omit relevant selection information or be misspecified, caps change the learning target, and a hard cutoff gives some people no chance to be observed.
3. **Why might fuzzy predictions barely change?** With frozen source maps and matching regularization, fractional copies based on source probabilities have zero added gradient at the source solution. Guesses do not add observed outcomes.
4. **What proves leakage is absent?** Perturbation and access tests support the actual pipeline's computational isolation. They do not prove complete historical information availability or every possible defect absent.
5. **Why report two uncertainties?** Selection seeds vary which loans are visible, while month bootstrap varies the evaluation composition. Combining them carelessly would misstate what the interval measures.

## Concepts: meaning, purpose, implementation, limitation

| Concept | Meaning and purpose | This implementation | Limit |
|---|---|---|---|
| Chronology | Transfer to later origination cohorts | Five fixed periods | Not verified as-of label availability |
| Leakage | Unauthorized information changes learning | Label views, global lock and perturbation tests | Not a complete historical replay |
| WoE | Log good/bad class-share comparison | Training quantiles, explicit missing bins, smoothing | Supervised representation and model approximation |
| Logistic scorecard | Additive log-odds probability model | Fixed C grid and trained maps | Restricted functional form |
| Selection bias / selective labels | Outcome visibility differs by selection | Simulated approval within booked loans | Not genuine rejected outcomes |
| Reject inference | Learning about unseen outcomes | Controlled predictive comparison | No identification for actual unbooked people |
| Propensity / IPW | Approval probability and inverse learning weights | Training-only logistic without FICO, caps and ESS | Omitted selection information and positivity |
| Fuzzy augmentation | Fractional good/bad copies | Frozen Model 2 raw predictions | Can reinforce source assumptions |
| AUC / Gini / KS | Ranking and class separation | Tied-score group metrics | No probability-calibration guarantee |
| Brier / calibration | Probability error and frequency agreement | Equal-loan loss, separate sigmoid fit | Cohort drift can break transfer |
| Bootstrap | Approximate evaluation uncertainty | Shared issue-month draws across methods/seeds/scenarios | Few blocks and unknown repeated borrowers |
| Drift | Input, score or performance change | Period composition and propensity diagnostics | A change alone is not causal degradation |

## Actual saved findings

'''+md(hyp)+'\n\nNo FICO affiliation, endorsement or use of this research is implied.\n'
notes_path=private/'FICO_INTERVIEW_NOTES.md'
if notes_path.exists() and notes_path.read_text()!=notes:
    raise FileExistsError('Preserve existing private interview notes before writing a different version')
if not notes_path.exists():notes_path.write_text(notes)
print('Generated Part C report, three aggregate figures and ignored private interview notes.')
