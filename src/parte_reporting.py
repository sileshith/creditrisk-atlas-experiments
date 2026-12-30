"""Part E only: render frozen aggregates into documentation and a two-page PDF."""
import csv
import json
import re
from pathlib import Path
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from scipy.special import expit
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'reports/tables/part_e'
C='reports/tables/part_c/results/'
D='reports/tables/part_d/'
CLAIMS=[]
DOC='README.md'


def js(file,*path):return dict(kind='json',file=file,path=list(path))
def cs(file,column,**where):return dict(kind='csv',file=file,column=column,where=where)
def calc(op,*args):return dict(kind=op,args=list(args))
def testspec(file,*path):return dict(kind='test_count',file=file,path=list(path))
def design(token):return dict(kind='plan',file='docs/PHASE2_PLAN.md',token=token)

def value(spec):
    kind=spec['kind']
    if kind=='json':
        v=json.loads((ROOT/spec['file']).read_text())
        for key in spec['path']:v=v[key]
        return v
    if kind=='test_count':
        text=value(dict(kind='json',file=spec['file'],path=spec['path']))
        return int(re.search(r'(\d+) passed',text).group(1))
    if kind=='csv':
        rows=list(csv.DictReader((ROOT/spec['file']).open()))
        rows=[r for r in rows if all(r[k]==str(v) for k,v in spec['where'].items())]
        assert len(rows)==1,spec
        return float(rows[0][spec['column']])
    if kind=='plan':
        assert spec['token'] in (ROOT/spec['file']).read_text()
        return float(spec['token'])
    args=[value(a) for a in spec['args']]
    return {'sub':lambda:args[0]-args[1],'neg':lambda:-args[0],'sum':lambda:sum(args),'percent':lambda:100*args[0],'minutes':lambda:args[0]/60}[kind]()

def format_value(v,fmt):
    if fmt=='n':return f'{int(v):,}'
    if fmt=='pct2':return f'{100*v:.2f}%'
    if fmt=='sci':return f'{v:.6g}'
    return format(v,fmt)

def claim(key,spec,fmt=',.0f',pdf=False):
    rendered=format_value(value(spec),fmt)
    identity=f'{Path(DOC).stem}_{key}'
    assert not any(r['id']==identity for r in CLAIMS),identity
    CLAIMS.append(dict(id=identity,document=DOC,spec=spec,format=fmt,reported=rendered))
    return rendered if pdf else f'<!-- E:{identity} -->{rendered}<!-- /E -->'


def model(s,m,col,group='rejected'):return cs(C+'model_summary.csv',col,scenario=s,model=m,group=group)
def contrast(s,m,col):return cs(C+'seed_averaged_contrasts.csv',col,scenario=s,group='rejected',model_a=m,model_b=2,metric='brier')
def hypothesis(h,s,col='estimate'):return cs(C+'hypotheses.csv',col,hypothesis=h,scenario=s)

def write_readme():
    global DOC
    DOC='README.md'
    t=claim('primary',hypothesis('H2','s1'),'.8f');lo=claim('primary_lo',hypothesis('H2','s1','sampling_lower'),'.8f');hi=claim('primary_hi',hypothesis('H2','s1','sampling_upper'),'.8f')
    text=f'''# CreditRisk Atlas Experiments

**What changes when credit-risk models learn only from selected loans?** In this registered simulation, estimated inverse probability weighting improved probability error slightly, below the predetermined practical threshold. Fuzzy augmentation did not support its improvement hypothesis. A hard cutoff exposed a region that weighting cannot recover from observed approvals.

Independent research by Sileshi T. Hirpa, extending [CreditRisk Atlas](https://github.com/sileshith/credit-risk-atlas). The study combines an independent methodology audit with preregistered chronological experiments.

Like a geographical atlas, CreditRisk Atlas maps the landscape of credit risk through borrower populations, eligibility boundaries, risk segments, temporal changes and uncertainty in lending decisions.

## Population boundaries

The original accepted archive retains {claim('accepted',js('reports/tables/archive_audit.json','accepted','record_count'),'n')} loan records. The rejected archive contains {claim('rejected',js('reports/tables/archive_audit.json','rejected','record_count'),'n')} application records. These are different units, without a common approval denominator or reliable cross-loan borrower matching. The source is Nathan George's [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club). Exact compressed-file hashes are in the [archive audit](reports/tables/archive_audit.json).

The analytical cohort contains {claim('cohort',js('reports/tables/cohort_bridge/validation.json','groups','atlas'),'n')} canonical Fully Paid or Charged Off, 36-month loans issued from January 2009 through June 2015. It is narrower than the source archive. Training, tuning, calibration, policy and evaluation are chronological. The final period contains {claim('holdout',js('reports/tables/cohort_bridge/validation.json','splits','holdout'),'n')} loans issued July 2014 through June 2015. See the [cohort bridge](docs/PART_B_COHORT_BRIDGE.md) and [population figure](reports/figures/p2b_02_populations.png).

![Recorded DTI and employment comparisons across the four registered populations](reports/figures/p2b_02_populations.png)

Selective labels matter because repayment under a granted loan is unobserved for genuine rejected applications. This experiment instead hides outcomes among already accepted, eligible loans. It never invents genuine rejected repayment labels. The selective-labels motivation is supported by [Lakkaraju et al.](https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf), not by an assumption that the simulation reproduces real underwriting.

![Locked simulated approval formulas, realized rates and support diagnostics](reports/figures/p2c_01_selection.png)

Smooth rules use observable features alone or additionally hidden FICO, with probabilities bounded by {claim('floor',design('0.05'),'pct2')} and {claim('ceiling',design('0.95'),'pct2')} and a {claim('target',design('0.60'),'pct2')} training-mean target. FICO never enters scorecards or estimated propensities. The deterministic cutoff has zero true support above its training-derived boundary. Finite estimated weights cannot create observations there. Formula curves are distinct from realized simulated approval rates.

## Four scorecards, one registered comparison

All methods use the same WoE logistic family. Preprocessing and coefficients fit on training only. Tuning selects regularization, calibration fits a fixed sigmoid, and policy changes no choices. Original Atlas instead refitted on training plus tuning. Models that simulate approval restrictions cannot access mock-rejected outcomes during development.

Calibrated Brier below is mean squared probability error on simulated-rejected final-period loans. Lower is better. Smooth results average registered selection seeds equally. Hard-cutoff results are one deterministic run, repeated only for accounting.

| Scorecard | Observable selection | Hidden-FICO selection | Hard-cutoff diagnostic |
|---|---:|---:|---:|
'''
    for m,label in enumerate(['All eligible loans, idealized benchmark','Mock-approved only','Mock-approved with estimated IPW','Fuzzy augmentation from approved-only probabilities'],1):
        text+='| '+label+' | '+' | '.join(claim(f'brier_{s}_{m}',model(s,m,'brier'),'.6f') for s in ['s1','s2','hard'])+' |\n'
    text+=f'''
The primary observable-selection IPW contrast versus approved-only fitting is **{t}**, with a paired {claim('confidence',design('95'),'.0f')}% confidence interval [{lo}, {hi}]. It supports a small improvement, far short of the registered Brier improvement threshold of {claim('threshold',design('0.001'),'.3f')}. Fuzzy's observable-selection contrast is {claim('fuzzy',hypothesis('H4','s1'),'.8f')}, a slight worsening. Its registered improvement hypothesis was not supported.

![All scorecards compared with approved-only fitting using paired intervals and common scales](reports/figures/p2c_02_corrections.png)

There are {claim('seeds',js(D+'notebook03_reproduction.json','selection_seeds'),'n')} selection seeds and {claim('bootstraps',js(D+'notebook03_reproduction.json','bootstrap_replicates'),'n')} paired issue-month bootstrap replicates. Sampling intervals and variation across selection seeds answer different questions. Comparisons are exploratory, without familywise multiplicity correction. H1 and H3 have the registered directions, but H3 compares different simulated-rejected populations and is not a causal FICO effect. See [hypotheses and full results](docs/PART_C_RESULTS.md), [paired contrasts](reports/tables/part_c/results/seed_averaged_contrasts.csv) and [all model/group metrics](reports/tables/part_c/results/metrics.csv).

Calibration remains imperfect. Under the hard cutoff, approved-only mean prediction on simulated rejections is {claim('hard_pred',model('hard',2,'predicted'),'pct2')} against {claim('hard_obs',model('hard',2,'observed'),'pct2')} observed, an underprediction of {claim('hard_gap',calc('percent',calc('sub',model('hard',2,'observed'),model('hard',2,'predicted'))),'.2f')} percentage points. See the [calibration figure](reports/figures/p2c_03_group_rates.png). These are not genuine rejected-applicant probabilities.

## Limits and reproducibility

This is retrospective charge-off analysis among resolved accepted loans, not a fixed-horizon production default model. Historical feature and outcome availability are not fully verified. Contract durations can extend into later development periods. Repeated borrowers cannot be reliably identified. The evaluation period was previously reported. Estimated propensities can be misspecified, hidden selection drivers remain, and a hard cutoff violates positivity. The study establishes neither causal effects, business savings, genuine rejected risk nor production readiness. No FICO affiliation or endorsement is implied.

Use Python {claim('python',js(D+'validation.json','python_version'),'s')} and the pinned [base](requirements-lock.txt) and [audit/model](requirements-audit.txt) requirements. Obtain authorized local copies of `accepted_2007_to_2018Q4.csv.gz` and `rejected_2007_to_2018Q4.csv.gz`. Set `LENDINGCLUB_DATA_DIR` to their directory and `ATLAS_READ_ONLY_DIR` to the preserved original Atlas project. Its saved partitions are read-only verification references, not fitted inputs to the new experiment. Raw files, private rows, predictions and fitted real-data models stay out of Git.

```sh
python scripts/create_reference_environment.py --prefix private/reference-environment --cache private/reference-packages
conda activate "$PWD/private/reference-environment"
export LENDINGCLUB_DATA_DIR="path/to/original-archives"
export ATLAS_READ_ONLY_DIR="path/to/read-only-credit-risk-atlas"
python scripts/reproduce_all.py
```

Exact scientific reproduction requires the locked [reference numerical environment](docs/NUMERICAL_ENVIRONMENT.md). Package-version pins alone support portable synthetic testing, not exact fitted-artifact reproduction. The command runs fresh raw-data notebook reproduction in an ignored disposable execution checkout, including the frozen registered fitting procedure, and stops on a mismatch. It preserves committed results and historical validation evidence. See [reproduction requirements and platform limits](docs/REPRODUCIBILITY.md). Recorded raw reproduction times were:

| Notebook | Seconds |
|---|---:|
'''
    for number,label in [('01','Archive comparison'),('02','Cohort bridge'),('03','Mock rejection experiment')]:
        text+=f"| {label} | {claim('runtime_'+number,js(D+f'notebook{number}_reproduction.json','elapsed_seconds'),'.2f')} |\n"
    text+='''
Times describe the recorded pinned environment and exclude installation. Other systems can differ. PDF validation and page rendering require Poppler tools `pdftotext`, `pdfinfo` and `pdftoppm` on PATH. Generation uses the pinned Matplotlib PDF backend. Scientific reproduction and documentation or presentation regeneration are separate workflows, documented in the [reproduction guide](docs/REPRODUCIBILITY.md). Test with `PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q` after setting the read-only Atlas environment variable. Run `python scripts/verify_parte.py` and `python scripts/verify_release.py --working-tree` for documentation and release checks.

## Research and validation

- [Executed archive notebook](notebooks/01_archive_comparison.ipynb), [cohort notebook](notebooks/02_cohort_bridge.ipynb) and [mock-rejection notebook](notebooks/03_mock_rejection_experiment.ipynb).
- [Executive presentation](reports/Executive_Walkthrough.pptx) and [presentation validation](docs/PART_F_PRESENTATION.md).
- [Two-page executive summary](reports/Phase_2_Summary.pdf) and [original Phase 1 summary](reports/Phase_1_Summary.pdf).
- [Beginner explanation and eight interview questions](docs/EXPLAIN.md), [validation from Parts A through E](docs/VALIDATION.md), and [verified references and their scope](docs/REFERENCES.md).
- [Part A reconciliation](docs/PART_A_VALIDATION.md), [Atlas method audit](docs/ATLAS_METHOD_AUDIT.md), [frozen experimental plan](docs/PHASE2_PLAN.md) and [Part D reproduction](docs/PART_D_NOTEBOOKS.md).
- [Release-readiness report](docs/RELEASE_READINESS.md), [full-history audit](reports/tables/part_g/history.json) and [local CI scope](docs/REPRODUCIBILITY.md).
- [Part E claim ledger](reports/tables/part_e/numerical_claims.json) and [closeout evidence](reports/tables/part_e/validation.json).

## AI assistance and attribution

ChatGPT assisted with conceptual review, implementation, testing, documentation and figure generation. Sileshi Hirpa specified the research question and scope. Numerical claims come from saved computations and independently reviewed evidence, not AI estimates. The author remains responsible for assumptions, source-use terms and interpretation. Dataset credit belongs to Nathan George and LendingClub. Method references support concepts, while this repository supplies its own experimental results. See [data use and licensing](docs/DATA_USE.md) for source terms and the owner's software-license decision.
'''
    (ROOT/DOC).write_text(text)


def write_explain():
    global DOC
    DOC='docs/EXPLAIN.md'
    text='''# CreditRisk Atlas: a beginner's research guide

The question is whether selective training labels damage a credit-risk scorecard and whether registered corrections help. The answer here is narrow: estimated weighting improved the primary probability-error metric slightly, while fuzzy augmentation did not support its registered improvement hypothesis. These are simulations inside loans that a platform had already accepted.

A feature is an input such as recorded DTI. A label is the observed final charge-off outcome. A scorecard maps features to a probability. A propensity describes selection, not repayment. Calibration describes agreement between probability levels and observed frequencies. Positivity means that target cases retain some chance of selection. Drift means that populations change over time. These terms refer to different parts of the workflow.

Every teaching example below is explicitly made up. It is separate from real experimental records. Detailed settings remain in the [frozen plan](PHASE2_PLAN.md), with feature provenance and historical gaps in the [Atlas audit](ATLAS_METHOD_AUDIT.md).

'''
    decisions=[
('Ingestion and cleaning','The pipeline hashes the compressed archives, streams all records and removes recognized non-loan summaries. Dates and numbers use explicit parsers. Eligibility retains only the verified date, duration and canonical status rules.','The supplied archives and their field encodings represent the intended historical source.','A made-up negative DTI is marked invalid rather than silently treated as a positive burden.','A matching hash proves file identity, not that a recorded feature was available at a past decision date.'),
('Missingness and extreme values','Missing and invalid values remain separate in descriptive tables. Scorecards use separate numeric missing bins and categorical MISSING groups. The separate propensity model learns training medians, missing flags, scales and category grouping. Positive extremes remain unless a registered row-local validity rule excludes the value.','Training encodings remain meaningful later.','For made-up training values [10, 20, missing], median imputation gives 15. Adding a future 1,000 must not change that fitted median.','Imputation is not recovery of the unknown value. Employment below one year encodes zero duration, not proof of no employment.'),
('EDA and population composition','The bridge compares all accepted loans, date-window accepted loans, the Atlas cohort and date-window rejected applications. DTI is the main descriptive comparison. Employment is a coding warning. Geography is only a broad coverage check.','Nominally matched fields have enough common meaning to warrant a qualified descriptive comparison.','If a made-up valid-bin count is 20 of 100 valid records, the share is 20%, even if additional records are missing. Report both denominators.','Dates are different events, rejected records have no loan term, and record totals are not approval rates. Distribution differences are not causal or repayment findings.'),
('Chronological splitting','Training fits maps and coefficients, tuning selects regularization, calibration fits a sigmoid, policy supplies locked diagnostics, and evaluation measures frozen predictions. Part C does not refit on train plus tune, unlike original Atlas.','Earlier-to-later evaluation is relevant to temporal transfer.','A made-up model trained on an earlier year is evaluated on a later year rather than mixing vintages randomly.','This is retrospective out-of-time validation. Feature timing, outcome maturity and borrower isolation are not fully verified. The final period was previously evaluated.'),
('Leakage prevention','Isolated ingestion may read status for eligibility and a private vault. Selected-model development receives approved outcomes only. Hidden rejected labels and final labels before lock are unavailable through its development views. Actual-implementation synthetic tests perturb labels and future features, including positive controls.','All relevant development operations follow the tested interfaces.','Change made-up hidden outcomes while holding approved data fixed. Selected-model bins, parameters and choices must stay unchanged.','Tests cover the implemented operations and fixtures, not every possible historical leakage route or malicious bypass.'),
('Selective labels and mock rejection','Real rejected applications have no repayment labels. The experiment hides some eligible accepted-loan labels, develops models, locks choices, and then reveals those labels for evaluation.','A controlled simulation is useful for testing specified mechanisms.','Hide a made-up loan outcome during fitting and reveal it only after the model is fixed.','Simulated rejection is not actual lending rejection. Lakkaraju et al. provide the selective-labels motivation, not evidence that this simulation represents real rejected applicants.'),
('Weight of Evidence','WoE turns training bins into smoothed log ratios of non-charge-off and charge-off shares. Part C uses training quantile cuts, training category grouping, reserved missing/other groups, and neutral values for empty fitted bins.','Binned relationships learned in permitted training observations transfer adequately.','With made-up good and bad totals of 100 each, a bin with 20 good and 10 bad has unsmoothed WoE log(2). Production adds smoothing and reserved groups.','Binning loses information. Supervised maps can shift under selection. Quantile-only cuts differ from original Atlas monotone pooling.'),
('Logistic regression and the four scorecards','A logistic model adds weighted WoE values to an intercept and maps the result through a sigmoid. The benchmark uses all eligible training labels. Approved-only uses approved labels. IPW weights approved labels. Fuzzy adds fractional copies using approved-only predictions and frozen maps.','The registered scorecard family is a useful common comparison.','A made-up logit of zero gives probability one half. A predicted probability is not an observed outcome.','The benchmark has privileged label access unavailable for real rejects. None of these fitted models is a causal decision rule.'),
('Hidden FICO and selection rules','Two smooth mechanisms use fixed observable-rule weights, with hidden standardized FICO additionally affecting the second. Training-only normalizers and intercepts freeze for later periods. The hard rule uses a training risk-index cutoff. FICO is absent from both scorecards and estimated propensities.','The chosen simulations illuminate the specified information restrictions.','Holding observable risk fixed, a higher made-up hidden FICO value increases simulated approval probability.','The formulas were chosen by judgment before fitting. They do not estimate real LendingClub approval policy.'),
('Propensity scores and inverse probability weighting','A training-only logistic propensity predicts mock approval from permitted features and approval indicators. Approved observations receive capped inverse estimated probabilities, normalized for fitting. This differs from using the known simulator probabilities.','Selection is sufficiently captured by permitted features, with adequate support and a usable propensity estimate.','For made-up propensities 0.8 and 0.2, raw inverse weights are 1.25 and 5. A rarely selected case represents more target cases.','Misspecification, unobserved FICO and clipping can leave bias. Estimated weighting does not guarantee recovery of a coarsened scorecard benchmark.'),
('Positivity and effective sample size','Smooth selection retains positive probability. The hard cutoff has a region with none. ESS = (sum weights)^2 / sum squared weights describes concentration in the weighted sample.','Observed approvals cover the target feature territory.','For made-up weights [1, 3], ESS is 1.6 rather than two independent equal-weight observations.','Finite estimated weights cannot create approved observations where true probability is zero. ESS is a diagnostic, not a proof of unbiasedness.'),
('Fuzzy augmentation','Each mock-rejected training case becomes a good and a bad copy weighted by Model 2 raw probabilities. Maps remain frozen. Tuning and calibration use approved labels only.','Predicted fractional outcomes provide a useful estimator construction.','A made-up probability q=0.2 gives bad weight 0.2 and good weight 0.8. With matching regularization, fixed maps and unclipped q, the added likelihood gradient p-q is zero at Model 2.','Fractional labels add no independent observed repayment information. Different registered regularization choices, clipping or numerical optimization explain deviations from that stationary solution.'),
('Discrimination, Brier and calibration','ROC-AUC measures pairwise ranking, with half credit for ties. Gini = 2*AUC-1. KS is the largest separation of outcome score distributions. Brier is mean squared probability error. A calibration-period sigmoid adjusts probability levels without final-label access.','The recorded outcome and evaluation population match the intended predictive comparison.','For made-up outcomes [0,1] and predictions [0.2,0.7], Brier is 0.065. Made-up bad scores [0.8,0.6] and good scores [0.6,0.2] give AUC 0.875, Gini 0.75 and KS 0.5 after half-credit for ties. Ten cases with mean predicted 10% but two charge-offs have observed 20%, even if ranking is useful.','Good ranking does not ensure good calibration. The target is retrospective canonical final charge-off among resolved loans, not default within twelve months.'),
('Paired bootstrap intervals','The registered issue-month block draws are shared across methods, groups and scenarios. Contrasts form within draw and seed before averaging. H3 retains scenario and seed pairing. Selection-seed variability is reported separately.','Observed month blocks provide a useful limited sampling frame.','Made-up paired losses [0.10,0.12] and [0.09,0.10] give differences [-0.01,-0.02], not all cross-combinations.','Fixed-model evaluation resampling does not cover all training uncertainty or future macroeconomic regimes. Hard-case repeated accounting is not independent selection variation.'),
('Statistical versus practical significance','A paired interval excluding zero supports direction under the registered resampling procedure. The practical Brier threshold was fixed before fitting. Secondary intervals are exploratory without familywise correction.','The judgment-based practical threshold is a useful reporting standard, not a universal business cutoff.','A tiny made-up improvement can be precisely estimated but too small to matter operationally.','Statistical evidence does not establish business savings, causal effects or production readiness.')]
    for title,what,assumption,example,limit in decisions:
        text+=f'## {title}\n\n**What and why:** {what}\n\n**Assumption:** {assumption}\n\n**Made-up teaching example:** {example}\n\n**Limitation:** {limit}\n\n'
    text+=f'''## What the registered hypotheses found

H1 predicted approved-only loss above the benchmark and had that direction in both smooth scenarios. H2's primary weighting contrast was {claim('h2',hypothesis('H2','s1'),'.8f')}, below zero but much smaller than the practical threshold {claim('practical',design('0.001'),'.3f')}. H3's hidden-versus-observable residual benchmark-gap contrast was {claim('h3',hypothesis('H3','s2 minus s1'),'.8f')}. It is predictive, not a pure causal FICO effect. H4's fuzzy contrast was {claim('h4',hypothesis('H4','s1'),'.8f')}, contrary to its improvement prediction. No method was retuned to change those findings.

## Eight likely technical interview questions

1. **Why chronological validation?** It tests transfer from earlier to later vintages. Random splitting mixes time. This still does not certify as-of-time production validation.
2. **How was leakage tested?** Actual-implementation made-up fixtures change hidden labels and later observations, checking learned maps and choices, with positive controls. The tests have explicit scope, not universal coverage.
3. **Why are there four scorecards?** They isolate an idealized all-label benchmark, observed-only fitting, estimated weighting and fractional-label augmentation inside the same model family.
4. **Did IPW solve rejection bias?** No. The primary direction improved slightly, below the registered practical threshold. Propensity misspecification, hidden selection drivers and support remain limitations.
5. **Why did fuzzy augmentation not improve as hypothesized?** Its fractional labels came from the approved-only model. Matching regularization and frozen maps can preserve that stationary solution without new observed outcomes.
6. **Is AUC enough?** No. It measures ranking, while Brier and calibration assess probability quality. Later-period probabilities underpredicted observed charge-off frequency.
7. **What do the confidence intervals mean?** They describe paired evaluation-sampling uncertainty under the registered month-block bootstrap. Seed standard deviations describe variation from simulated selection. Neither establishes a business benefit.
8. **What would strengthen the project?** Genuinely prospective feature snapshots, mature outcome windows, reliable borrower grouping, a new untouched evaluation and authorized outcome information or an ethically governed exploration design with support.

## Evidence and source boundaries

The [reference register](REFERENCES.md) states exactly which external claim each source supports. Van Essche's appendix is secondary dictionary evidence for nominal field meaning, not verified historical timing. Banasik and Crook study reject-inference corrections in another sample, not validation of these results. The [project results](PART_C_RESULTS.md), [audit](ATLAS_METHOD_AUDIT.md) and [validation](VALIDATION.md) provide this experiment's evidence. No genuine rejected-applicant default probability, causal benefit, production readiness or FICO affiliation is claimed. AI assistance is disclosed in the README.
'''
    (ROOT/DOC).write_text(text)


def write_validation():
    global DOC
    DOC='docs/VALIDATION.md'
    text=f'''# Validation record: Parts A through E

This record separates completed checks from remaining research limitations. Parts A through D passed independent review. Part E updates documentation without refitting or changing scientific outputs. Stage-specific reports preserve their historical status statements and failed-test history, rather than rewriting the record.

## Historical Phase 1 versus completed Part A

The original Phase 1 release ran locally, but had not verified a fresh installation or independent raw-data reconciliation. Part A addressed those limits: a fresh installation of all pinned dependencies, pipeline and notebook reproduction, and an implementation independent of the Phase 1 scanner. The Part A suite passed {claim('a_tests',testspec('reports/tables/part_a_validation.json','tests'),'n')} tests. All {claim('claims',js('reports/tables/part_a_validation.json','independent_checks'),'n')} numerical claims reconciled, with {claim('failures',js('reports/tables/part_a_validation.json','independent_failures'),'n')} unexplained failures.

The {claim('rounding',js('reports/tables/part_a_validation.json','original_failures_explained'),'n')} original discrepancies were exactly reproduced under intermediate share serialization. Production differences now use integer counts. The {claim('corrections',js('reports/tables/part_a_validation.json','serialized_cells_corrected'),'n')} serialized corrections did not change substantive findings or increase tolerances. See [Part A](PART_A_VALIDATION.md), [per-row reconciliation](../reports/tables/phase1_independent_claims.csv), [rounding bounds](../reports/tables/phase1_rounding_investigation.csv) and [correction log](../reports/tables/phase1_numerical_changes.csv).

## Cohort bridge and methodology audit

The Part B suite passed {claim('b_tests',testspec('reports/tables/cohort_bridge/validation.json','tests'),'n')} tests. Gate B verified {claim('cohort',js('reports/tables/cohort_bridge/validation.json','groups','atlas'),'n')} unique eligible loans and all chronological partitions, including membership and issue months. The supplementary audit reconstructed the Protocol A features, compared feature-period missingness, verified original models and distinguished implemented practices from partly documented or missing evidence. Its [status and governance report](ATLAS_METHOD_AUDIT.md) retains unresolved historical gaps. [Part B](PART_B_COHORT_BRIDGE.md) retains all four population comparisons, invalid/missing denominators and partial-year coverage.

## Registered experiment and Gate C

The final Gate C suite passed {claim('c_tests',js('reports/tables/part_c/closeout_tests.json','passed'),'n')} tests. The [plan](PHASE2_PLAN.md) was committed before fitting. [Access clarification](PART_C_ACCESS_CLARIFICATION.md) separated eligibility ingestion from modeling access. Registered synthetic tests exercise the actual implementation, hidden-label perturbation, final-label denial, frozen preprocessing, hidden FICO exclusion, paired arithmetic and fuzzy stationarity, with documented positive controls and coverage limits.

Gate C includes {claim('modelgroups',js('reports/tables/part_c/validation.json','scorecard_group_rows'),'n')} model/group rows, {claim('intervals',js('reports/tables/part_c/validation.json','per_seed_metric_intervals'),'n')} per-seed sampling intervals and {claim('contrasts',js('reports/tables/part_c/validation.json','paired_metric_contrasts'),'n')} paired metric contrasts. Independent arithmetic is separate from production metrics. The clean-clone run reproduced {claim('clone',js('reports/tables/part_c/clean_clone.json','tables_byte_identical'),'n')} tables byte for byte and matched fitted configuration hashes.

The final suite initially failed an obsolete global PNG-count assertion. The [prospective correction](PART_C_TEST_CORRECTION.md) introduced named phase-aware figures and hash preservation, keeping all other assertions and statistical tolerances. The [original failure](../reports/tables/part_c/final_tests.json), [corrected result](../reports/tables/part_c/closeout_tests.json), [Gate C evidence](../reports/tables/part_c/validation.json) and [frozen hashes](../reports/tables/part_c/frozen_verification.json) remain unchanged.

## Part D reproducibility and visual reporting

The Part D suite passed {claim('d_tests',testspec(D+'tests.json','output'),'n')} tests. All three notebooks ran top to bottom in fresh kernels from raw inputs, using private scratch storage. Every original Phase 1 analytical cell and output remained unchanged. Cohort checks include {claim('featurevalues',js(D+'notebook02_reproduction.json','protocol_a_values_exact'),'n')} exact feature values. The experiment matched {claim('configs',js(D+'notebook03_reproduction.json','configurations_matching'),'n')} fitted configuration packets and {claim('arrays',js(D+'notebook03_reproduction.json','bootstrap_arrays_byte_identical'),'n')} distinct private bootstrap arrays. Full [Part D evidence](PART_D_NOTEBOOKS.md) includes runtimes, versions and rendering inspection.

The authorized visual amendment preserved the original Phase 1 images and original Gate C image versions in Git. Active validation requires exactly the authorized Phase 2 names and separately enforces the master budget. The [figure ledger](../reports/tables/part_d/figure_validation.json) and [inspection record](../reports/tables/part_d/visual_inspection.json) are frozen. An initial runner cleanup import issue was corrected before the successful fresh executions, without a numerical mismatch.

## Part E documentation checks

Preflight confirmed the approved Part D commit, clean `phase-2` branch, no remote, {claim('preflight_tests',js('reports/tables/part_e/baseline.json','preflight','release_files'),'n')} allowlisted baseline files and passing original tests. The [Part E baseline](../reports/tables/part_e/baseline.json) fingerprints all prior tables, figures, notebooks, experimental source and frozen plan.

The new [numerical claim ledger](../reports/tables/part_e/numerical_claims.json) identifies each generated measured number and its frozen source. A separate verifier reads CSV/JSON evidence directly, recomputes displayed arithmetic, checks document markers and extracted PDF text, validates local links/images and confirms the PDF page count. New document/PDF page previews are reporting outputs, not additional analytical figures. All existing research figures remain unchanged.

The [development-check record](../reports/tables/part_e/development_check.json) retains the reporting-verifier issues and their corrections. Token and PDF-layout parsing defects were corrected with negative controls. The generic privacy detector flagged one verified public reference URL. A single exact-URL exception was added, while local paths and unapproved URLs remain rejected. No existing scientific assertion, result or statistical tolerance changed.

See [Part E validation](../reports/tables/part_e/validation.json), [full test output](../reports/tables/part_e/tests.json), [reference verification](REFERENCES.md) and the two rendered summary pages. These artifacts record actual closeout outcomes. No raw pipeline or real-data model fitting was executed in Part E. Synthetic fixture models ran only within tests. No Part F presentation or Part G readiness work was begun.

## Verified results and remaining limitations

| Verified | Remaining limitation |
|---|---|
| Exact archive identity, counts and cohort reproduction | File identity does not establish historical feature availability |
| Unique loan IDs and disjoint periods | Repeated borrowers across separate loans cannot be reliably recognized |
| Development access rules and perturbation fixtures | Outcome maturity and complete production as-of timing are not established |
| Previously frozen chronological evaluation | The holdout period was already evaluated and is not newly untouched |
| Complete simulated-selection metrics and paired comparisons | No repayment labels exist for genuinely rejected applications |
| Registered retrospective charge-off mapping | Outcome is final Charged Off versus Fully Paid, not a fixed-horizon default probability |
| Reproducibility in the recorded environment | Cross-platform byte identity and every future macroeconomic regime are not established |
| Source-specific reference checks | Dictionary evidence is secondary, web availability and source-use terms remain bounded as recorded |

No causal effects, business savings, production readiness, real approval rates, genuine rejected-applicant default probabilities or FICO affiliation are claimed. Software licensing remains an open decision. Scientific settings and evaluation populations remain frozen.
'''
    test_file=E/'tests.json'
    if test_file.exists() and json.loads(test_file.read_text()).get('status')=='PASS':
        text+=f"\nThe completed Part E suite passed {claim('e_tests',testspec('reports/tables/part_e/tests.json','summary'),'n')} tests. Detailed output and dependency warnings are retained in its test evidence.\n"
    (ROOT/DOC).write_text(text)


def block(fig,x,y,text,width=80,size=11,color='#243746',line=1.35):
    wrapped='\n'.join('\n'.join(textwrap.wrap(p,width)) if p else '' for p in text.split('\n'))
    fig.text(x,y,wrapped,fontsize=size,ha='left',va='top',color=color,linespacing=line)

def table(fig,rect,columns,rows,widths=None,size=10):
    ax=fig.add_axes(rect);ax.axis('off');t=ax.table(cellText=rows,colLabels=columns,loc='center',cellLoc='left',colWidths=widths)
    t.auto_set_font_size(False);t.set_fontsize(size);t.scale(1,1.7)
    for (i,j),cell in t.get_celld().items():
        cell.set_edgecolor('#d5e1e8')
        if i==0:cell.set_facecolor('#e7f0f5');cell.set_text_props(weight='bold',color='#19354a')
    return ax


def pdf_summary():
    global DOC
    DOC='reports/Phase_2_Summary.pdf'
    p=lambda key,spec,fmt='n':claim(key,spec,fmt,pdf=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    with PdfPages(ROOT/DOC,metadata={'Title':'CreditRisk Atlas Experiments: Executive Research Summary','Author':'Sileshi T. Hirpa','Subject':'Frozen Part C research, Part E reporting only','CreationDate':None,'ModDate':None}) as pdf:
        fig=plt.figure(figsize=(11.69,8.27),facecolor='white')
        block(fig,.05,.95,'CreditRisk Atlas Experiments',size=24,width=90)
        block(fig,.05,.895,'Selective labels, probability error and the limits of correction',size=13,width=110,color='#0072B2')
        block(fig,.05,.84,'Question: can corrections recover a scorecard trained only on simulated approvals?',size=14,width=110)
        block(fig,.05,.79,'Answer: estimated weighting helped a little, below the practical threshold. Fuzzy improvement was unsupported. Zero support cannot be repaired by weights.',size=12,width=125)
        counts=[('Accepted loan records',p('accepted',js('reports/tables/archive_audit.json','accepted','record_count'))),('Rejected application records',p('rejected',js('reports/tables/archive_audit.json','rejected','record_count'))),('Eligible accepted-loan cohort',p('cohort',js('reports/tables/cohort_bridge/validation.json','groups','atlas')))]
        for x,(label,n) in zip([.05,.37,.69],counts):
            block(fig,x,.69,label,size=10,width=38);block(fig,x,.655,n,size=21,width=40,color='#0072B2')
        block(fig,.05,.59,'A narrower cohort, separated in time',size=13,width=60)
        periods=pd.read_csv(ROOT/'reports/tables/atlas_method_audit/periods.csv');rows=[]
        names=['Training','Tuning','Calibration','Policy','Evaluation']
        purposes=['Fit maps and models','Select regularization','Fit sigmoid','Locked diagnostics','Evaluate frozen models']
        for i,row in periods.iterrows():
            rows.append([names[i],row.first_issue_month+' to '+row.last_issue_month,p('split_'+row.period,cs('reports/tables/atlas_method_audit/periods.csv','loans',period=row.period)),purposes[i]])
        table(fig,[.05,.32,.48,.24],['Period','Issue months','Loans','Part C purpose'],rows,[.16,.37,.14,.33],size=9.5)
        block(fig,.05,.285,'Eligibility: 36-month loans, canonical Fully Paid or Charged Off, issued January 2009 to June 2015. Original Atlas refit on training plus tuning. Part C learns preprocessing and coefficients on training only.',width=68,size=10.5)
        ax=fig.add_axes([.60,.34,.34,.21]);manifest=json.loads((ROOT/(C+'run_manifest.json')).read_text());r=np.linspace(-3,3,601);a=manifest['selection_intercepts'];cut=manifest['hard_cutoff']
        ax.plot(r,.05+.9*expit(a['s1']-r),color='#0072B2',label='Observable smooth')
        for z,style in [(-1,':'),(1,'--')]:ax.plot(r,.05+.9*expit(a['s2']-r+.75*z),color='#D55E00',ls=style,label=f'Hidden FICO z={z:+d}')
        ax.plot([-3,cut,cut,3],[1,1,0,0],color='#333333',label='Hard cutoff');ax.axvspan(cut,3,color='#dddddd',alpha=.4)
        ax.set(xlim=(-3,3),ylim=(-.03,1.03),xlabel='Observable risk index',ylabel='Formula probability');ax.tick_params(labelsize=9);ax.legend(fontsize=8,loc='lower left',bbox_to_anchor=(-.04,1.02),ncol=2)
        block(fig,.60,.285,'Reflow of the existing selection-mechanism panel. Conditional formula curves, not real approval rates. Smooth bounds: '+p('floor',design('0.05'),'pct2')+' to '+p('ceiling',design('0.95'),'pct2')+'. Training cutoff: '+p('cut',js(C+'run_manifest.json','hard_cutoff'),'.6f')+'.',width=53,size=10.5)
        block(fig,.05,.16,'Why labels are selective',size=12,width=65)
        block(fig,.05,.125,'Repayment under a granted loan is unobserved for genuine rejected applicants. Here outcomes are hidden only among already accepted loans. Genuine rejected applications never receive invented labels.',width=73,size=10.5)
        block(fig,.60,.16,'Above the hard cutoff, true approval probability is zero. Finite estimated weights cannot supply missing approved observations. Hidden FICO is excluded from scorecards and estimated propensities.',width=54,size=10.5)
        block(fig,.05,.035,'Evidence: cohort_bridge/funnel.csv, atlas_method_audit/periods.csv, frozen run_manifest.json. Methods: Lakkaraju et al. (2017), Van Essche (2018), Banasik and Crook (2007). References and access scope: docs/REFERENCES.md.',width=155,size=8)
        fig.text(.955,.025,'1 / 2',ha='right',fontsize=9);pdf.savefig(fig);plt.close(fig)
        fig=plt.figure(figsize=(11.69,8.27),facecolor='white')
        block(fig,.05,.95,'Small improvements do not establish practical recovery',size=22,width=100)
        block(fig,.05,.89,'Primary endpoint: calibrated Brier on simulated-rejected final-period loans. Lower is better.',size=12,width=125)
        rows=[]
        for m,label in enumerate(['All-loan benchmark','Approved only','Estimated IPW','Fuzzy augmentation'],1):rows.append([label,*[p(f'brier_{s}_{m}',model(s,m,'brier'),'.6f') for s in ['s1','s2','hard']]])
        table(fig,[.05,.61,.50,.23],['Scorecard','Observable','Hidden FICO','Hard cutoff'],rows,[.40,.20,.20,.20],size=11)
        block(fig,.05,.58,'Paired observable-selection differences vs approved only',size=12,width=70)
        rows=[]
        for m,label in [(1,'All-loan benchmark'),(3,'Estimated IPW'),(4,'Fuzzy augmentation')]:
            if m==1:
                base=lambda col:cs(C+'seed_averaged_contrasts.csv',col,scenario='s1',group='rejected',model_a=2,model_b=1,metric='brier')
                specs=[calc('neg',base('mean')),calc('neg',base('sampling_upper')),calc('neg',base('sampling_lower'))]
            else:specs=[contrast('s1',m,col) for col in ['mean','sampling_lower','sampling_upper']]
            vals=[p(f'paired_{m}_{i}',spec,'.8f') for i,spec in enumerate(specs)]
            rows.append([label,vals[0],vals[1]+' to '+vals[2]])
        table(fig,[.05,.40,.50,.15],['Competitor','Difference','Paired '+p('confidence',design('95'),'.0f')+'% interval'],rows,[.31,.23,.46],size=10)
        block(fig,.05,.365,'Negative favors the competitor. Registered practical Brier improvement: '+p('threshold',design('0.001'),'.3f')+'. The IPW improvement is much smaller. Fuzzy has a slight worsening in the primary scenario.',width=72,size=11)
        seeds=p('seeds',js(D+'notebook03_reproduction.json','selection_seeds'));draws=p('draws',js(D+'notebook03_reproduction.json','bootstrap_replicates'))
        block(fig,.05,.255,f'Observable simulated-rejected n='+p('n_min',model('s1',2,'n_min'))+' to '+p('n_max',model('s1',2,'n_max'))+f'. Sampling intervals use {draws} paired month-block draws across {seeds} smooth-selection seeds. Selection variability is separate. The hard case is one deterministic run, cached for repeated accounting. Intervals are exploratory without familywise correction.',width=72,size=10.5)
        ax=fig.add_axes([.64,.62,.30,.21]);q=pd.read_csv(ROOT/(C+'model_summary.csv'));q=q[(q.scenario=='hard')&(q.model==2)].set_index('group').loc[['all','approved','rejected']]
        ax.bar(np.arange(3)-.18,q.predicted,.36,color='#0072B2',label='Predicted');ax.bar(np.arange(3)+.18,q.observed,.36,color='#333333',label='Observed')
        ax.set_xticks(range(3),[label+'\nn='+p('cal_n_'+group,model('hard',2,'n_min',group)) for label,group in [('All','all'),('Approved','approved'),('Rejected','rejected')]]);ax.set(ylim=(0,.23),ylabel='Charge-off share');ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));ax.legend(fontsize=9);ax.tick_params(labelsize=9)
        block(fig,.62,.565,'Hard cutoff: approved-only calibration',size=12,width=50)
        block(fig,.62,.52,'Existing group-rate panel, reflowed. Simulated rejected n='+p('hard_n',model('hard',2,'n_min'))+'. Predicted '+p('hard_pred',model('hard',2,'predicted'),'pct2')+', observed '+p('hard_obs',model('hard',2,'observed'),'pct2')+'. Underprediction: '+p('gap',calc('percent',calc('sub',model('hard',2,'observed'),model('hard',2,'predicted'))),'.2f')+' percentage points. No final-period recalibration.',width=51,size=11)
        block(fig,.62,.345,'What this does not establish',size=13,width=48)
        block(fig,.62,.30,'Not genuine rejected-applicant risk or a twelve-month default probability. Historical feature/outcome availability and repeated borrowers remain unresolved. The holdout was previously evaluated. No causal savings, production readiness or FICO affiliation.',width=52,size=10.5)
        block(fig,.05,.12,'Next step: obtain prospective feature snapshots, mature outcomes, reliable borrower grouping and a new evaluation population. Study selection with authorized outcome information and adequate support before making lending-policy claims.',width=142,size=11)
        block(fig,.05,.045,'Evidence: model_summary.csv, seed_averaged_contrasts.csv, frozen plan. Reuses the registered comparison and calibration panels without changing results. Full figures, uncertainty, AI-assistance disclosure and source verification are linked from README.md.',width=155,size=8)
        fig.text(.955,.025,'2 / 2',ha='right',fontsize=9);pdf.savefig(fig);plt.close(fig)


def build():
    CLAIMS.clear();write_readme();write_explain();write_validation();pdf_summary()
    E.mkdir(exist_ok=True)
    (E/'numerical_claims.json').write_text(json.dumps(CLAIMS,indent=2)+'\n')
    print(f'Generated Part E documentation, two-page PDF and {len(CLAIMS)} numerical claim records. No model fitting.')
