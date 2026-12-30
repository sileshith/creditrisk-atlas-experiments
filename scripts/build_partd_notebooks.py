"""Build narrative notebooks with reusable, raw-data reproduction entry points."""
from pathlib import Path
import nbformat as nb
ROOT=Path(__file__).resolve().parents[1]

def markdown(text):return nb.v4.new_markdown_cell(text)
def code(text):return nb.v4.new_code_cell(text)
SETUP="""from pathlib import Path
import sys, json
root=Path.cwd()
if not (root/'src').is_dir(): root=root.parent
sys.path.insert(0,str(root))
import os
os.chdir(root)
import pandas as pd
from IPython.display import display, Image
from src import notebook_reproduction as reproduce
T=root/'reports/tables'
F=root/'reports/figures'
"""
def show(name):return f"display(Image(filename=str(F/'{name}'),width=1100))"
def write(name,cells):
    n=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.13.5'}})
    nb.write(n,ROOT/'notebooks'/name)

cells=[markdown('''# Cohort bridge: from archives to an analytical population

**Question:** Which loans does Atlas represent, and how does that population differ from the wider archives?

This notebook independently rebuilds the bridge from both original compressed files. Set `LENDINGCLUB_DATA_DIR` to their directory. The original Atlas project is read only, with its sibling location as default or `ATLAS_READ_ONLY_DIR` as an override. Missing inputs cause a clear error. Row-level intermediates remain private. Only aggregate checks are displayed.

The accepted file contains loan records. The rejected file contains application records, with no repayment labels. These units are not linked borrowers. No approval rate is inferred from their relative sizes.'''),code(SETUP),markdown('''## 1. Can the raw archives reproduce the verified bridge?

**Question:** Do the source hashes, eligibility counts, period sizes and population distributions reproduce exactly?

The reusable bridge implementation streams both archives and checks original Atlas split evidence. Isolated accepted-archive ingestion also verifies every loan membership, issue month and all fourteen feature values against the original partitions. No individual identifiers are displayed or exported. A private fresh output directory prevents overwriting prior results. Any mismatch stops execution.'''),code("bridge_check=reproduce.reproduce_bridge()\ndisplay(pd.DataFrame(bridge_check['tables']))\ndisplay(pd.Series({k:v for k,v in bridge_check.items() if k!='tables'}).to_frame('reproduction evidence'))"),markdown('''The table reports byte equality of every bridge CSV, not a visual comparison of rounded numbers. The validation also checks source and reference hashes and all split counts. This verifies reproducibility under the recorded environment. It does not verify that historical observations were available to a lender at every issue date.'''),markdown('''## 2. Why is the analytical cohort narrower?

**Question:** How do date, contract duration and resolved-status rules change the source population?

Figure A combines the measured eligibility funnel and all five chronological partitions. Outcomes define cohort eligibility inside isolated ingestion. They are not thereby authorized for model development. Canonical Fully Paid and Charged Off are retained, with legacy and unresolved statuses excluded.'''),code("display(pd.read_csv(T/'cohort_bridge/funnel.csv'))\ndisplay(pd.read_csv(T/'cohort_bridge/excluded_statuses.csv'))\ndisplay(pd.read_csv(T/'atlas_method_audit/periods.csv'))\n"+show('p2b_01_cohort.png')),markdown('''The funnel shows that date and 36-month restrictions remove much of the archive before the canonical resolved-status filter. The verified cohort contains 454,535 loans, with 211,405 in final evaluation. Each displayed exclusion is a difference of verified counts. Five periods have no duplicated loan IDs or overlapping issue months.

Chronological validation asks whether a model developed on earlier loans transfers to later loans. A random 80/20 split would mix vintages and weaken that temporal question. Training fits candidate models, tuning chooses regularization, calibration estimates a probability mapping, original Atlas policy chooses calibration method and cutoff, and evaluation measures frozen performance. Registered Part C instead uses policy only for locked diagnostics. Original Atlas refitted on training plus tuning. Part C instead freezes training-only preprocessing and coefficient fitting as preregistered.

These dates provide retrospective out-of-time validation. They do not establish production as-of-time validation. Contractual outcomes can mature after later periods begin, exact historical availability is not verified, repeated borrowers cannot be reliably recognized across loans, and the evaluation period was already reported.'''),markdown('''## 3. How does cohort selection change population composition?

**Question:** Does the DTI distribution change when dates and Atlas eligibility rules are applied?

Figure B compares all accepted loans, accepted loans in the common window, the Atlas cohort, and rejected applications in that window. Valid-bin percentages use valid observations as denominators. Missing and invalid counts remain visible rather than silently disappearing. Employment is a data-quality warning. Coverage uses issue dates for accepted records and application dates for rejected records.'''),code("from src.partd_visuals import population_evidence\ndisplay(population_evidence())\n"+show('p2b_02_populations.png')),markdown('''The DTI tail at or above 30% is appreciably larger among rejected application records than in the eligible Atlas cohort. The table computes each percentage directly from retained integer counts. Date restriction and eligibility also change the accepted population. This matters because an accepted-only model is evaluated inside a narrower territory of the lending population.

Recorded employment differences may reflect inconsistent coding or missing-data conventions. Less than one year encodes zero duration in Atlas, which does not mean no employment. Descriptive differences do not establish causes, actual approval probabilities or repayment outcomes for genuinely rejected applicants. Missingness, selection and timing limit transportability. No borrower-level matching was attempted.'''),markdown('''## 4. What can this bridge support?

**Question:** Which further experiment is defensible with these archives?

The verified accepted cohort supports a simulation of selective labels with known outcomes withheld from model development. It does not support validation of real reject inference because genuine rejected repayment outcomes are unavailable. The next notebook uses only eligible accepted loans, with controlled simulated selection and explicit access boundaries.

Source evidence: [Part B report](../docs/PART_B_COHORT_BRIDGE.md), [method audit](../docs/ATLAS_METHOD_AUDIT.md), [preregistration](../docs/PHASE2_PLAN.md). AI assistance is disclosed in the existing project documentation. Atlas is independent research, without affiliation or endorsement by a credit-score provider.''')]
write('02_cohort_bridge.ipynb',cells)
cells=[markdown('''# Mock rejection: selection, probability error and uncertainty

**Question:** What happens when a scorecard learns only from simulated approvals, and do registered corrections help?

This is a controlled experiment inside already accepted Atlas loans. Simulated rejections have known outcomes held in a private vault, unavailable to Models 2-4 during development. Genuine rejected applications never enter this experimental loader and never receive invented repayment outcomes. The final period is chronological but was previously reported, not newly untouched.

The frozen plan was committed before fitting. This notebook repeats the same registered implementation from raw data, checks exact reproduction, then interprets saved aggregate evidence. It does not choose new settings from evaluation results. Intermediate rows, models, labels and predictions stay in private temporary storage.'''),code(SETUP),markdown('''## 1. Does a fresh raw-data run reproduce Gate C?

**Question:** Do all fits, 20 selection seeds, 1,000 paired bootstrap draws and headline aggregates reproduce?

This cell runs isolated raw ingestion, development, the global lock and evaluation. It can take tens of minutes. `LENDINGCLUB_DATA_DIR` must contain the original compressed archives. The original Atlas directory is read only. Failure stops the notebook. Exact CSV and fitted-configuration checks precede interpretation.'''),code("experiment_check=reproduce.reproduce_partc()\ndisplay(pd.DataFrame(experiment_check['tables']))\ndisplay(pd.Series({k:v for k,v in experiment_check.items() if k not in ('tables','versions')}).to_frame('reproduction evidence'))\ndisplay(pd.Series(experiment_check['versions']).to_frame('dependency version'))"),markdown('''The checks cover all twelve registered numerical tables, 41 fitted configuration packets, the isolated benchmark, selection mechanism and 492 distinct private bootstrap arrays. They establish exact reproducibility under the recorded dependencies. They do not prove correctness under every possible implementation or repair historical data limitations. Gate C also used a separate numerical implementation for ranks, calibration metrics and paired intervals.'''),markdown('''## 2. What information is each method allowed to learn?

**Question:** Can the comparison be made without exposing hidden repayment labels?

The ingestion process may read status to establish eligibility and populate a private outcome vault. Development receives separately authorized feature/label views. Training alone fits bins, category groups, missing-value rules, propensity preprocessing and coefficients. Tuning chooses C, calibration uses the next period, policy changes no choices. All configurations lock globally before final labels open. This differs from original Atlas final train-plus-tune refitting.

| Method | Training features | Supervised true labels | Tuning/calibration labels |
|---|---|---|---|
| 1 idealized all-loan benchmark | All eligible training X | All training Y, isolated branch | All permitted tuning/calibration Y |
| 2 approved only | Approved training X | Approved Y only | Approved Y only |
| 3 estimated IPW | Approved training X plus all-training X/A for propensity | Approved Y only | Approved Y only, weighted |
| 4 fuzzy augmentation | Approved X and rejected X with frozen Model 2 maps | Approved Y plus synthetic fractional labels from Model 2 | Approved Y only |

X is exactly the fourteen Protocol A features: log_income, dti, emp_years, credit_age_months, delinq_2yrs, inq_last_6mths, open_acc, pub_rec, log_revol_bal, revol_util, total_acc, open_to_total_ratio, home_ownership and purpose. FICO is available only to the Scenario 2 selection simulator, absent from scorecards and estimated propensity models. Neither loan IDs nor repayment fields are predictors.

Missing numeric values have explicit WoE groups. Categories have MISSING and training-only rare grouping. The estimated propensity branch uses training medians, missingness flags, scaling and one-hot categories. Feature availability is audited but not fully historically verified.

**Made-up teaching example:** fitting a median on [10, 20, missing] yields 15. Appending a future value 1,000 must not change it. The registered implementation tests perturb later observations and hidden labels, include positive controls, and test actual learned maps and choices. Unit fixtures constrain specific operations rather than proving all possible end-to-end leakage absence.'''),code("prefit=json.loads((T/'part_c/prefit_tests.json').read_text())\ndisplay(pd.Series(prefit).to_frame('registered prefit evidence'))"),markdown('''The prefit evidence predates real fitting. Perturbation tests cover rejected labels, final labels before lock, frozen preprocessing, hidden FICO exclusion, paired arithmetic and fuzzy stationarity. Positive controls show that intentionally exposed labels can change supervised learning. Historical outcome maturity and cross-loan borrower identity remain unresolved by these tests.'''),markdown('''## 3. How do the simulated approval mechanisms create selective labels?

**Question:** When is the selected sample representative enough for weighting?

For training-normalized, clipped z values, the observable risk index is

r = 0.45 z(DTI) + 0.25 z(utilization) + 0.15 z(inquiries) - 0.15 z(log income).

Scenario 1 uses p = 0.05 + 0.90 sigmoid(alpha1 - r). Scenario 2 uses p = 0.05 + 0.90 sigmoid(alpha2 - r + 0.75 z(FICO)). Each alpha targets 60% mean training approval. The hard diagnostic approves r at or below the training 60th-percentile cutoff. Rules freeze for later periods. Shared uniforms pair the two smooth scenarios by seed.

Figure curves are conditional mathematical probabilities, not fitted empirical approval rates. Period-rate points are realized simulated proportions. Weight diagnostics come from the estimated propensity model, not the known rule.'''),code(show('p2c_01_selection.png')),markdown('''The smooth rules retain positive approval probability between 5% and 95%, while the hard cutoff creates an exact zero-support region. Drift changes later approval proportions even though rules remain frozen. Effective sample size and weight tails reveal instability that an approval-rate average alone hides.

A propensity is P(A=1 given permitted X). Estimated IPW multiplies approved observations by approximately 1/e(X). **Made-up example:** approval probabilities 0.8 and 0.2 give raw weights 1.25 and 5. The registered procedure clips estimated probabilities to [0.01,0.99], caps weights at 20 and normalizes approved weights. ESS = (sum w)^2 / sum(w^2). For weights [1,3], ESS is 1.6, below the two observations. These controls manage variance, not omitted-variable bias.

No finite estimated weight supplies observations where true approval probability is zero. Hidden FICO also violates full observability for the fitted propensity. Neither overlap nor simulation supplies missing genuine rejected repayment labels.'''),markdown('''## 4. What do WoE, logistic regression and fuzzy augmentation learn?

**Question:** How do the four scorecards produce comparable probabilities?

Training quantile bins and categorical groups convert each feature into Weight of Evidence, a smoothed log ratio of non-charge-off and charge-off shares. Separate missing groups retain missingness information. The logistic model combines fourteen WoE values, and a calibration-period sigmoid adjusts raw probabilities. Hyperparameters use tuning data, never final evaluation.

**Made-up WoE example:** with total good=100 and bad=100, a bin containing good=20 and bad=10 has unsmoothed WoE log(0.20/0.10)=0.693. Production adds 0.5 smoothing and reserves missing/other groups, so its value differs. Logistic probability is sigmoid(intercept + sum beta*x). A logit of log(3) means probability 0.75. A score is a prediction, not a causal explanation.

Fuzzy augmentation replaces each mock-rejected training observation by two fractional copies with weights q and 1-q from Model 2. **Made-up example:** q=0.2 contributes bad weight 0.2 and good weight 0.8. These are constructed labels, not two observed outcomes. Frozen WoE maps and matching regularization with unclipped q give zero added likelihood gradient at Model 2's solution: p-q=0. Thus the stationary solution need not improve. Registered tuning can choose different C and clipping or numerical optimization can cause small differences. The prefit stationary-solution test and saved diagnostics bound that explanation.'''),code("display(pd.read_csv(T/'part_c/results/fuzzy_diagnostics.csv').groupby('scenario').agg(configurations=('seed','count'),maximum_raw_difference=('final_raw_max_difference','max')))"),markdown('''The diagnostics check inherited maps, clipping and regularization choices rather than treating every small numerical difference as new predictive information. Fuzzy outcomes contain no independently observed repayment information. Optimization stationarity does not imply that all fuzzy estimators under other designs are identical.'''),markdown('''## 5. Which scorecards improve the registered primary endpoint?

**Question:** Does correction reduce Brier error on simulated-rejected final-period loans?

Brier is mean (p-y)^2, lower is better. Figure differences subtract approved-only fitting. Negative values favor the competitor. Benchmark reverse contrasts negate both estimates and interval endpoints in the opposite order. All four methods appear. The registered practical threshold is an absolute Brier improvement of 0.001.'''),code("display(pd.read_csv(T/'part_c/results/model_summary.csv').query(\"group == 'rejected'\")[[ 'scenario','model','n_min','n_max','brier','brier_selection_sd']])\n"+show('p2c_02_corrections.png')),markdown('''Approved-only fitting is worse than the idealized benchmark in both smooth scenarios, consistent with H1. IPW improves Scenario 1 Brier by about 0.000044, consistent with H2 but far below the 0.001 practical threshold. The hidden-FICO residual benchmark gap is larger, consistent with H3 as a predictive contrast, not a pure causal FICO effect. Fuzzy augmentation slightly worsens Scenario 1 Brier, contradicting H4. Full-precision estimates and intervals are displayed below.

The magnified view reveals small differences without changing units or hiding the full comparison. Twenty smooth selections represent seed variability. Hard-cutoff results are one deterministic run of all four methods repeated only for registered accounting, not twenty independent experiments. Confidence intervals describe paired sampling uncertainty, not seed standard deviation.'''),code("display(pd.read_csv(T/'part_c/results/hypotheses.csv'))\ndisplay(pd.read_csv(T/'part_c/results/seed_averaged_contrasts.csv').query(\"group == 'rejected' and metric == 'brier'\"))"),markdown('''These tables show measured hypothesis estimates and seed-averaged paired intervals. H3 preserves scenario, seed and bootstrap pairing before subtraction. Intervals excluding zero support a direction under this bootstrap, not a business benefit. Secondary comparisons are exploratory without familywise error control. An interval crossing zero is inconclusive, and a tiny difference can be statistically detectable without practical importance.'''),markdown('''## 6. Do probability estimates match observed charge-off rates?

**Question:** Is reasonable ranking accompanied by calibrated probabilities across evaluation groups?

Calibration compares predicted probabilities with observed frequency. The figure uses saved supported bins and group aggregates only. No recalibration uses final-period outcomes. Bin curves show registered seed 1001 explicitly, while group-rate summaries average smooth seeds. Sample support and group denominators remain visible.'''),code(show('p2c_03_group_rates.png')),markdown('''Predictions understate observed charge-off rates in these later cohorts. Under the hard cutoff, the approved-only model predicts about 12.16% for simulated-rejected loans versus 18.75% observed, a gap of about 6.59 percentage points. This is a diagnostic among eligible accepted loans, not an estimate of genuine rejected-applicant risk. An identity line marks perfect agreement but does not itself establish uncertainty or explain drift causally.

**Made-up calibration example:** ten loans with mean predicted probability 0.10 and two charge-offs have observed rate 0.20. Ranking can still be good while calibration is low. Brier for y=[0,1] and p=[0.2,0.7] is (0.04+0.09)/2=0.065. AUC is the chance a randomly chosen charge-off ranks above a non-charge-off, with half credit for ties. Gini=2*AUC-1. KS is the largest separation of outcome score distributions. For bad scores [0.8,0.6] and good scores [0.6,0.2], AUC=0.875 and Gini=0.75 because one of four comparisons ties. These examples are teaching fixtures, not measured Atlas results.'''),markdown('''## 7. How stable and independently reproducible are the findings?

**Question:** Which uncertainty comes from simulated selection, and which from finite evaluation sampling?

Selection standard deviations compare twenty independently seeded smooth approvals. Sampling intervals use 1,000 paired draws of the twelve final-period issue-month blocks. Every scorecard, group and scenario uses the same draw indices. Contrasts are formed within each draw and seed before averaging. The hard case has no selection variability.

**Made-up paired example:** bootstrap Brier values for M2 are [0.10,0.12] and M3 [0.09,0.10]. Paired differences are [-0.01,-0.02], not all four cross-combinations. Registered tests verify paired arithmetic, exact grouped computations and positive controls against straightforward fixture calculations.

The independent verifier uses separate rank/ECDF and aggregate arithmetic rather than merely calling production metrics. Reproduction of saved results and independent mathematical checks provide complementary evidence. The baseline benchmark's AUC around 0.62045 and Brier around 0.12341 differ from original Atlas 0.6249 and 0.1231. Preregistered training-only fitting, WoE design and calibration differ from the original final refit. This is not a controlled attribution to a single change.'''),code("display(pd.read_csv(T/'part_c/results/seed_variation.csv').head(21))\nchecks=pd.read_csv(T/'part_c/results/independent_checks.csv')\ndisplay(pd.Series({'verified_model_group_rows':len(checks),'maximum_absolute_error':checks.max_absolute_error.max(),'all_checks_pass':checks.point_and_1000_bootstrap_metrics.eq('PASS').all()}).to_frame('independent evidence'))"),markdown('''The displayed seed summaries separate model-selection variability from paired sampling intervals. All 720 model/group checks and the maximum numerical discrepancy come from saved evidence. Agreement does not resolve propensity misspecification, uncertainty beyond the observed months, incomplete historical feature/outcome availability, repeated borrowers or selection among loans already accepted by the platform. The evaluation period was previously studied, and no prospective validation claim is made.'''),markdown('''## Applications in credit scoring

**Question:** What would an analyst take into a real credit-risk workflow?

Start by defining the borrower territory, eligibility boundary and outcome horizon before modeling. Preserve time order, distinguish model discrimination from probability calibration, monitor drift and overlap, and report subgroup support. Weighting can modestly improve probability error when selection is partially observed, but it cannot manufacture unsupported outcomes. Fuzzy fractional labels provide assumptions rather than new observed repayment information.

This study found small IPW gains, unsupported fuzzy improvement and substantial hard-cutoff underprediction. A production extension would require genuinely prospective as-of-time features, mature outcomes, reliable borrower grouping, authorized rejected-outcome information or an ethically governed exploration design, and independent validation on new periods. It would also need lending-policy, fairness and operational review beyond this research.

For an entry-level interview, describe the exact population, information boundary, paired experiment and negative findings before discussing algorithms. Avoid claims of causal business benefit, production readiness or affiliation with any credit-score provider. Private interview preparation is intentionally excluded from Git. Public AI-assistance disclosure remains in the existing project documentation.

References: [frozen plan](../docs/PHASE2_PLAN.md), [method audit](../docs/ATLAS_METHOD_AUDIT.md), [Gate C results](../docs/PART_C_RESULTS.md), [reporting amendment](../docs/PART_D_REPORTING_AMENDMENT.md).''')]
write('03_mock_rejection_experiment.ipynb',cells)
# Preserve all existing analyses and figures in notebook 01, adding raw reproduction.
p=ROOT/'notebooks/01_archive_comparison.ipynb';n=nb.read(p,as_version=4)
if not any('reproduce_phase1' in c.source for c in n.cells):
    n.cells[1:1]=[markdown('''## Fresh raw-data reproducibility checkpoint

**Question:** Do both complete original archives reproduce all ten corrected Phase 1 aggregate outputs?

Set `LENDINGCLUB_DATA_DIR` to the raw-file directory. This fresh computation uses private scratch storage and stops on any byte mismatch. It preserves the original six figures and uses underlying integer counts for percentage-point differences.'''),code(SETUP+"\nphase1_check=reproduce.reproduce_phase1()\ndisplay(pd.DataFrame(phase1_check['tables']))\ndisplay(pd.Series({k:v for k,v in phase1_check.items() if k!='tables'}).to_frame('reproduction evidence'))"),markdown('''Exact equality checks the full aggregates rather than just the values rounded for display. This is a successful fresh-installation/raw-data reconciliation checkpoint, distinct from the original Phase 1 limitations. It does not make recorded fields contemporaneous or supply rejected repayment outcomes. The original descriptive analyses and six protected figures follow.''')]
nb.write(n,p)
# Add evidence-specific interpretations to the preserved Phase 1 analyses.
p=ROOT/'notebooks/01_archive_comparison.ipynb';n=nb.read(p,as_version=4)
if not n.metadata.get('part_d_interpretations'):
    facts=__import__('json').loads((ROOT/'reports/tables/summary_facts.json').read_text())
    audit=__import__('json').loads((ROOT/'reports/tables/archive_audit.json').read_text())
    interpretations=[
        ("display(pd.DataFrame([{k:v for k,v in a[s].items()",f"The full-source audit identifies {audit['accepted']['column_count']} accepted fields and {audit['rejected']['column_count']} rejected fields, with explicit missing counts for each. Exact archive hashes and recognized summary exclusions reconcile the source populations. This establishes what the files contain and supports reproducible denominators. It does not verify application-time availability, field comparability or actual rejected repayment labels."),
        ("display(counts.pivot",f"Coverage includes {facts['accepted_records']:,} accepted loan records and {facts['rejected_records']:,} rejected application records across the recorded vintages. The figure answers how the two recorded populations vary over time, with different units and incomplete comparability. Counts are useful for detecting coverage changes, but their ratio is not a lender approval rate and does not identify repeated applicants."),
        ("display(comp[comp.year",f"Among valid DTI observations across the recorded years, the at-least-30% shares are {100*facts['dti_accepted_ge30']:.2f}% accepted and {100*facts['dti_rejected_ge30']:.2f}% rejected, a {facts['dti_gap_pp']:.2f} percentage-point difference computed from integer counts. This is a meaningful population-composition warning for accepted-only modeling. Employment below-one-year shares differ much more, at {100*facts['employment_accepted_lt1']:.2f}% and {100*facts['employment_rejected_lt1']:.2f}%, but coding comparability is uncertain. Neither comparison establishes a causal lending rule or rejected repayment risk."),
        ("display(pd.Series({k:v for k,v in summary.items()",f"Removing the open-ended DTI 100+ band reduces the valid-record DTI-tail gap to {facts['dti_ge30_excluding_100plus_gap_pp']:.2f} percentage points. Rejected invalid DTI is {100*facts['rejected_dti_invalid_share']:.2f}% of all rejected records. These sensitivity diagnostics show why extreme-value treatment and invalid denominators matter. They do not establish that extreme values are genuine, that arbitrary clipping is justified or that missing values are representative."),
        ("display(comp[comp.year!=",f"The displayed binned overlap is descriptive distribution similarity, not row matching. Pooled region overlap is {facts['overlap']['region']:.3f} and ZIP-first-digit overlap is {facts['overlap']['zip_first_digit']:.3f}, while employment overlap is only {facts['overlap']['employment']:.3f}. Broad geography is similar despite other recorded differences. Coarse bins conceal local differences and do not establish exchangeability, borrower identity or absence of selection bias."),
        ("p=score.pivot",f"Numeric score availability is {100*facts['score_numeric_before_share']:.2f}% before the documented boundary and {100*facts['score_numeric_after_share']:.2f}% after it. This answers whether recorded score coverage is stable and warns against pooling different score eras. Availability does not establish equivalent score definitions, a verified per-record score family or a conversion between proprietary scales.")]
    cells=[]
    for cell in n.cells:
        if cell.cell_type=='markdown' and cell.source.startswith('## ') and '**Question:**' not in cell.source:
            questions={'## 1.':'What fields, missingness and exact sources are present?', '## 2.':'How do record counts vary by vintage?', '## 3.':'Which nominally comparable fields differ in their observed distributions?', '## 4.':'How much overlap and data-quality uncertainty remain?', '## 5.':'Are recorded score definitions and coverage stable over time?', '## 6.':'What can these descriptive comparisons support?'}
            for prefix,question in questions.items():
                if cell.source.startswith(prefix):
                    heading,rest=cell.source.split('\n',1);cell.source=heading+'\n\n**Question:** '+question+'\n'+rest;break
        cells.append(cell)
        if cell.cell_type=='code':
            for prefix,text in interpretations:
                if cell.source.startswith(prefix):cells.append(markdown(text));break
    n.cells=cells;n.metadata['part_d_interpretations']=True
    nb.write(n,p)
# Final prose clarifications do not change any analytical code cell.
for filename in ['02_cohort_bridge.ipynb','03_mock_rejection_experiment.ipynb']:
    path=ROOT/'notebooks'/filename;notebook=nb.read(path,as_version=4)
    for cell in notebook.cells:
        if cell.cell_type!='markdown':continue
        cell.source=cell.source.replace('policy supplies locked diagnostics, and evaluation measures frozen performance.', 'original Atlas policy chooses calibration method and cutoff, and evaluation measures frozen performance. Registered Part C instead uses policy only for locked diagnostics.')
        if 'The outcome is final canonical' not in cell.source:cell.source=cell.source.replace('The frozen plan was committed before fitting.', 'The outcome is final canonical Charged Off versus Fully Paid within the eligible cohort, not a twelve-month default probability. The frozen plan was committed before fitting.')
        cell.source=cell.source.replace('one deterministic fit repeated only for registered accounting', 'one deterministic run of all four methods repeated only for registered accounting')
        if 'primary Brier comparison uses calibrated' not in cell.source:
            cell.source=cell.source.replace('Brier is mean (p-y)^2, lower is better.', 'The primary Brier comparison uses calibrated probabilities from the frozen calibration-period mapping. Raw metrics remain separately available in the complete metric evidence. Brier is mean (p-y)^2, lower is better.')
        if 'rounded independently' not in cell.source:
            cell.source=cell.source.replace('Each displayed exclusion is a difference of verified counts.', 'Each displayed exclusion is a difference of verified counts. Displayed cohort percentages are rounded independently and need not sum to exactly 100%.')
        if 'configurations column counts accounting rows' not in cell.source:
            cell.source=cell.source.replace('The diagnostics check inherited maps,', 'The configurations column counts accounting rows, including twenty identical hard-cutoff entries from one deterministic run. These are not twenty independently fitted stress tests. The diagnostics check inherited maps,')
        if '21-row preview' not in cell.source:
            cell.source=cell.source.replace('The displayed seed summaries separate', 'The wide table above is a 21-row preview. The complete [seed-variation table](../reports/tables/part_c/results/seed_variation.csv) includes every method, mechanism and group. The primary-endpoint table in Section 5 already displays all twelve rejected-group Brier summaries and selection standard deviations. The displayed seed summaries separate')
        if 'complete [model and group summary]' not in cell.source:cell.source=cell.source.replace('Full-precision estimates and intervals are displayed below.', 'Full-precision estimates and intervals are displayed below. The complete [model and group summary](../reports/tables/part_c/results/model_summary.csv) and [all seed-level metrics](../reports/tables/part_c/results/metrics.csv) retain every discrimination and probability-error measure.')
    nb.write(notebook,path)
