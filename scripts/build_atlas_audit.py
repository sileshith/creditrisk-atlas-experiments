"""Build supplementary Atlas audit from inspected code and aggregate evidence."""
import argparse
import json
from pathlib import Path
import re
import pandas as pd

T=Path('reports/tables/atlas_method_audit')
def md(frame):
    def safe(v):return str(v).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+['| '+' | '.join(map(safe,r))+' |' for r in frame.itertuples(index=False,name=None)])

p=argparse.ArgumentParser();p.add_argument('--atlas',required=True,type=Path);a=p.parse_args()
features=[
('log_income','annual_inc','log1p of finite strictly positive income','Self-reported annual income on a compressed scale'),
('dti','dti','Finite nonnegative value retained','Recorded debt burden in percentage points'),
('emp_years','emp_length','Extract digits, any less-than marker becomes zero, retain 0 through 10','Encoded employment-duration category'),
('credit_age_months','issue_d, earliest_cr_line','Calendar month difference, negative age becomes missing','Recorded credit-history age at issue'),
('delinq_2yrs','delinq_2yrs','Finite nonnegative value retained','Recent delinquency count'),
('inq_last_6mths','inq_last_6mths','Finite nonnegative value retained','Recent credit inquiry count'),
('open_acc','open_acc','Finite nonnegative value retained','Open credit account count'),
('pub_rec','pub_rec','Finite nonnegative value retained','Public derogatory record count'),
('log_revol_bal','revol_bal','log1p of finite nonnegative balance','Recorded revolving balance on a compressed scale'),
('revol_util','revol_util','Finite nonnegative value retained, no upper cap','Revolving utilization in percentage points'),
('total_acc','total_acc','Finite nonnegative value retained','Total credit account count'),
('open_to_total_ratio','open_acc, total_acc','Nonnegative numerator divided by positive denominator, ratios over one become missing','Fraction of recorded accounts open'),
('home_ownership','home_ownership','Object category, preserve missing','Recorded home tenure category'),
('purpose','purpose','Object category, preserve missing','Recorded loan purpose')]
rows=[]
for feature,raw,transform,meaning in features:
 rows.append(dict(feature=feature,raw_fields=raw,transformation=transform,interpretation=meaning,timing_evidence='Local feature_registry.csv gives dictionary-supported candidate timing only. No original as-of snapshot verifies per-loan availability.',missing_treatment='Pipeline constant MISSING and one-hot grouping. Scorecard fills MISSING then pools categories below min_category into OTHER.' if feature in ['home_ownership','purpose'] else 'Pipeline median with indicators for columns missing at fit. Scorecard numeric MISSING bin if observed at fit, unseen missing maps to neutral zero WoE.',source='src/creditrisk/features.py:engineer, models.py:prep, scorecard.py:WoeScorecard.fit/transform',transformation_status='Verified',timing_status='Partly documented'))
gov=pd.DataFrame(rows);gov.to_csv(T/'feature_governance.csv',index=False)

items=[
('Chronological cohort and splits','Verified','cohort.py:cohort_mask, partition_dates, assert_partition_integrity','Protocol boundaries, split_design.json, hash-verified saved splits, periods.csv','Separate historical business eras and fit/select/evaluate in order','Only origination chronology is established, not label availability'),
('Disjoint loan IDs and date windows','Verified','cohort.py:assert_partition_integrity','All split IDs checked privately, only aggregate duplicate counts saved in periods.csv','Avoid the same loan crossing periods','Different loans may belong to the same borrower'),
('Candidate model selection','Verified','models.py:train, make_model','tuning_log.csv and source loops over inner_2012 and tune_2013H1','Select bounded multi-candidate grids by mean average precision','Singleton models use defaults, no candidate search. Not a new external sample'),
('Initial preprocessing fit scope','Verified','models.py:train, prep','Each candidate model is fit inside each fit/eval fold','Prevent fold-validation features from defining learned preprocessing','Inner fold fits pre-2012, second fold fits training only. Synthetic API tests are not historical replay'),
('Final refit','Verified','models.py:train','finaltrain concatenates train and tune, model_lock_summary.json training_n','Use development fit data after candidate selection','Final preprocessing, WoE and coefficients therefore use tuning outcomes too'),
('Calibration fit and choice','Verified','models.py:calibrator_fit, calibrate, train','calibration_selection.csv and source fits on calibration, evaluates policy Brier','Improve probability scale on a separate fitting period','Policy period is reused for selection and cutoff. Calibration transfer is not assured'),
('Threshold selection','Verified','models.py:train','Policy calibrated-score quantile with method higher, policy_validation.csv','Illustrate a fixed review capacity','Ties mean observed flagged share can differ from target, no outcome-cost optimization'),
('Holdout lock implementation','Verified','models.py:train, evaluate.py:evaluate, cli.py:verify','Train reads four development partitions. Evaluate verifies protocol, split manifest and every model hash before holdout access. Current lock verifier passes. Synthetic orchestration rejects any holdout read.','Separate model development from final evaluation','Current code and artifact consistency do not prove absence of all prior human access'),
('Historical holdout access history','Partly documented','reports/audit/evaluation_run.log, evaluate.py:evaluate','Saved completion marker, executed notebook and checked lock chain','Support the reported locked run','No tamper-evident access log or independent preregistration establishes every historical action'),
('Protocol A feature allowlist','Verified','features.py:A_NUM, A_CAT, matrix, assert_feature_matrix','feature_governance.csv, feature_registry.csv, original and added fixture tests','Exclude outcomes, geography, identifiers and policy signals from A','Plausible original timing is not independently established'),
('Blocked field groups','Verified','prepare_lendingclub.py:RAW_KEEP, POST_OUTCOME_PREFIX, PRIVACY_EXCLUDE; features.py:FORBIDDEN, matrix','Staging schema and exact model matrix allowlists','Reduce disclosure and direct outcome leakage','A taxonomy alone is not the enforcement mechanism, exact matrix selection enforces model inputs'),
('As-of feature availability','Partly documented','features.py module comments, configs/feature_registry.csv','Secondary dictionary descriptions and explicit uncertainty in notebook section 5','Choose plausible candidate attributes','No complete original historical snapshots or update audit'),
('Historical outcome availability','Missing','configs/research_protocol.json:observation_snapshot_date, cohort.py:prepare','Snapshot date is null. Cohort uses latest origination age proxy','Intended maturity safeguard','No dated event history proves outcomes were known at fitting dates'),
('Repeated-borrower isolation','Missing','prepare_lendingclub.py:PRIVACY_EXCLUDE, cohort.py:assert_partition_integrity','Only loan IDs are deduplicated and partition-checked','Would control person-level dependence','Borrowers cannot reliably be linked across different loans'),
('Archive and staging integrity','Verified','prepare_lendingclub.py:run, sha256; cli.py:verify','staging_manifest.json, preservation.json, split hash checks','Identify source version and preserve lineage','Hash identity does not establish upstream collection integrity'),
('Parsing and summary removal','Verified','prepare_lendingclub.py:trim, numeric, month_date, term, run','staging manifest counts and parse failures, original synthetic staging tests','Reject unexpected footers and malformed values, parse bounded batches','Source strings may be valid syntactically but substantively inaccurate'),
('Invalid domains and extreme values','Verified','features.py:nonnegative, positive, ratio, engineer','Direct source inspection and re-engineering equality','Mark impossible domains missing and compress skew','No general capping or winsorization. Positive extreme DTI/utilization retained. Logs are not outlier caps'),
('Outcome mapping and exclusions','Verified','prepare_lendingclub.py:run; cohort.py:prepare','Canonical Fully Paid and Charged Off only, Part B exclusions table','Define a reproducible resolved-only target','Charge-off among resolved loans is not a fixed-horizon PD'),
('Feature missingness by period','Verified','features.py:engineer; scripts/audit_atlas_method.py:extract','feature_missingness.csv, values reproduced from staging','Show feature quality on every chronological period','Measures engineered missingness, not source-missing versus domain-invalid separately'),
('Numeric pipeline imputation and scaling','Verified','models.py:prep, train','Median SimpleImputer add_indicator and StandardScaler fitted inside Pipeline','Handle missing numerics and standardize logistic inputs','Indicators only created for fit-observed missing columns, tree models also receive scaled inputs'),
('Categorical imputation and pooling','Verified','models.py:prep; scorecard.py:WoeScorecard._cat, fit','Pipeline MISSING constant and infrequent one-hot grouping; scorecard category frequency threshold','Handle missing and rare categories without future frequencies','Scorecard categorical MISSING can pool into OTHER if below minimum, not always a distinct missing group'),
('WoE binning and fitting','Verified','scorecard.py:monotone_cuts, WoeScorecard.fit, transform','Quantile initialization, adjacent pooling on fitted labels, smoothed good/bad log ratios, logistic fit','Build interpretable additive scorecard','Missing numeric bins exist only when seen, unseen bins use zero WoE. Final original fit includes tune'),
('Development outcome EDA isolation','Verified','eda.py:generate, rates','Development segment EDA concatenates train, tune, calibration, policy only','Describe development associations without using holdout for those charts','Other broad source outcome charts include holdout-era records after evaluation marker'),
('Post-evaluation broad EDA ordering','Partly documented','eda.py:generate, extensions.py:run','Evaluation marker guard, hash verify in extensions, evaluation_run.log shows evaluation then EDA','Separate post-lock diagnostics from model selection','Notebook display order alone does not prove historical exclusion. Source summaries contain later outcomes'),
('Notebook artifact provenance and interpretation','Partly documented','scripts/build_notebook.py:build; figures.py:make; extension_figures.py:make','notebook_inventory.csv and notebook_artifact_review.csv','Trace every displayed chart/table to producer and population','Adjacent prose is present, but generic headings are not always item-specific interpretation. Train-only title covers combined train+tune diagnostics'),
('Synthetic leakage tests','Verified','tests/test_atlas_method_audit.py','Actual read-only Atlas functions, altered later data and labels, contaminated-refit positive controls','Test frozen APIs and train orchestration locally','Reduced tree counts and mocked partition loader. No proof of full real-data or historical as-of leakage prevention'),
('New untouched evaluation data','Missing','evaluate.py:evaluate; executed notebook section 6','Original holdout metrics already reported','Would provide new confirmatory evidence','Original final period cannot be described as newly untouched')]
status=pd.DataFrame([dict(item=k,status=st,what_and_evidence=ev,why=why,source=src,remaining_limitations=lim) for k,st,src,ev,why,lim in items]);status.to_csv(T/'status.csv',index=False)
# Artifact-level review for every actual helper display and custom display.
inventory=pd.read_csv(T/'notebook_inventory.csv')
reviews=[]
for row in inventory.itertuples():
 name=row.artifact
 if row.kind=='figure':
  number=int(name[:2]); producer='src/creditrisk/figures.py:make' if number<=15 else 'src/creditrisk/extension_figures.py:make'
  scopes={1:'All accepted source and cohort splits',2:'All accepted source, all vintages and terms',3:'All accepted source amounts and volume',4:'Development: train+tune+calibration+policy',5:'Development: train+tune+calibration+policy',6:'Development: train+tune+calibration+policy',7:'Missingness on development, correlations on train+tune',8:'Final evaluation',9:'Final evaluation',10:'Final evaluation',11:'Final evaluation with frozen policy thresholds',12:'WoE train+tune, permutation policy',13:'Train+tune reference versus final evaluation, monthly final evaluation',14:'Final evaluation paired issue-month bootstrap',15:'Final evaluation hypothetical principal exposure',16:'Full source 36-month loans by vintage, includes later outcomes',17:'Development',18:'Development',19:'Development broad regions',20:'Final evaluation',21:'Final evaluation diagnostic calibration fits',22:'Train+tune fit, reused policy validation',23:'Final evaluation income monitoring'}
  scope=scopes[number]
  files=[]
  text=(a.atlas/producer.split(':')[0]).read_text()
  # Figure save blocks contain their aggregate read calls. Names remain exact producer references.
  saves=list(re.finditer(r'save\(f,root,["\']([^"\']+)["\']\)',text))
  previous=text.index('def make(')
  for match in saves:
   if match.group(1)==name:
    chunk=text[previous:match.end()]
    files=re.findall(r'D\(["\']([^"\']+)["\']\)',chunk)
    break
   previous=match.end()
  evidence=', '.join(files) if files else 'See exact producer block and its shared aggregate inputs'
 else:
  producer='src/creditrisk/models.py:train' if name in ['tuning_log','calibration_selection','train_feature_quality','A_scorecard_information_value','negative_control'] else 'src/creditrisk/eda.py:generate' if name.startswith('risk_by') or name in ['purpose_pricing','seasoned_term_comparison'] else 'src/creditrisk/evaluate.py:evaluate' if name.startswith('holdout') or name in ['risk_deciles','feature_drift','score_drift','age_margin_sensitivity','paired_bootstrap','scenario_exposure'] else 'src/creditrisk/extensions.py:run' if name in ['vintage_label_comparison','income_purpose_risk','region_monitoring','extended_threshold_metrics','calibration_diagnostics','income_monitoring_holdout','development_challengers'] else 'src/creditrisk/sensitivity.py:run' if name=='development_sensitivity' else 'scripts/build_notebook.py:build and referenced JSON or CSV'
  scope='Development only' if 'eda.py' in producer or 'models.py' in producer or 'sensitivity.py' in producer or name in ['income_purpose_risk','region_monitoring','development_challengers'] else 'Full source by vintage' if name=='vintage_label_comparison' else 'See adjacent notebook population definition and exact artifact producer'
  evidence=name
 # Recover direct artifact summaries from aggregate files, never from individual records.
 aggregate=a.atlas/'reports/public/tables'/(name+'.csv')
 finding='Documentation or diagnostic display. Its context does not establish a performance or causal result.'
 if aggregate.is_file():
  table=pd.read_csv(aggregate)
  candidates=[k for k in ['observed_rate','roc_auc','ap','brier','missing_fraction','psi','information_value','prevalence','n'] if k in table]
  if candidates:
   key=candidates[0];values=pd.to_numeric(table[key],errors='coerce').dropna()
   if len(values):finding=f'Saved aggregate {key} ranges from {values.min():.8g} to {values.max():.8g} across displayed source rows before optional notebook query filtering.'
 if row.kind=='figure':
  finding=str(row.accompanying_interpretation)
  if finding=='nan':finding='See source aggregate and preceding notebook narrative. No standalone interpretation established.'
 reviews.append(dict(cell_index_zero_based=row.cell_index_zero_based,artifact=name,kind=row.kind,population_and_periods=scope,producer=producer,aggregate_source=evidence,question='See section_question in notebook_inventory.csv for the exact adjacent question',main_finding=finding,does_not_establish='Causality, live PD validity, original decision-time availability or an untouched future test',interpretation_accompanies='Adjacent markdown exists, item-specific strength requires reading both preceding and following entries',flag='Train-only wording is broader than actual train+tune association fit' if name=='07_missingness_and_associations' else 'Broad outcome population includes later periods, generated after evaluation guard' if name in ['02_origination_and_censoring','16_label_and_vintage','seasoned_term_comparison'] else 'Generic adjacent text or custom display, inspect context' if row.kind=='custom_display' else 'No specific causal claim identified in adjacent prose'))
review=pd.DataFrame(reviews);review.to_csv(T/'notebook_artifact_review.csv',index=False)
periods=pd.read_csv(T/'periods.csv')
staging=json.loads((a.atlas/'reports/audit/staging_manifest.json').read_text())
(T/'pipeline_summary.json').write_text(json.dumps({k:staging[k] for k in ['source_sha256','parsed_nonblank_source_records','recognized_nonloan_footer_records','recognized_nonloan_record_types','retained_loan_rows','unique_loan_ids','duplicate_id_occurrences','parse_failures','candidate_terminal_labels','checks']},indent=2)+'\n')
fit_scope=pd.DataFrame([
 dict(operation=op,initial_fit=initial,final_fit=final,source=source) for op,initial,final,source in [
 ('Row-local features','No fitted population statistics','Same row-local rule on every period','features.py:engineer'),
 ('Median imputation and missing flags','Pre-2012 in inner fold, all train in train/tune fold','Train plus tune','models.py:prep, train'),
 ('Scaling','Same candidate fit fold as imputation','Train plus tune','models.py:prep, train'),
 ('Category grouping','Same candidate fit fold as imputation','Train plus tune','models.py:prep, train'),
 ('WoE bins and weights','Scorecard is singleton, no tuning candidate fit','Train plus tune for singleton final fit','scorecard.py:WoeScorecard.fit, models.py:train'),
 ('Model coefficients and trees','Fold fit for multi-candidate models','Train plus tune after selection','models.py:train'),
 ('Calibration maps','Calibration period only','Selected map remains fitted on calibration','models.py:calibrator_fit, train'),
 ('Calibration method selection','Policy Brier comparison','Selected on policy, no holdout refit','models.py:train'),
 ('Review threshold','Policy prediction quantile','Frozen at evaluation','models.py:train, evaluate.py:evaluate')]])
fit_scope.to_csv(T/'fit_scope.csv',index=False)
text='''# Independent Atlas methodology audit

Scope: Stage 1 supplementary audit only. Part C has not begun. The verified experiments baseline is 79d40fa891cd920408ec88545d8af8409365286b. Atlas was read only. No original workflow that writes outputs was run. Actual feature and modeling functions were used only for private in-memory reconstruction or explicitly made-up fixtures in temporary directories. Existing AI-assistance disclosure is preserved. This audit and its scripts were prepared with AI assistance and require the author's independent review.

## Complete status and evidence table

Status means direct implementation evidence, incomplete documentation, or evidence that could not be established. The why column states the methodological rationale inferred from the implementation, rather than claiming access to the original author's intentions. Verified implementation is not a claim of production readiness.

'''+md(status)+'''

## Chronological design

'''+md(periods)+'''

The windows are half open: training begins January 2009 and ends before January 2013, tuning ends before July 2013, calibration ends before January 2014, policy ends before July 2014, and final evaluation ends before July 2015. Protocol boundaries, cohort code and actual split-file months agree. Private loan-ID sets have no within-period duplicates or intersections across periods. Only aggregates are saved.

A chronological split tests transfer to a later origination era. A random split mixes the same historical eras across fit and validation, which is less aligned with future use. This does not prove a random split always produces inflated metrics. The original sensitivity compares different development samples, not a controlled estimate of bias.

For candidates with alternative parameters, train() first fits on the pre-2012 part of training and evaluates on 2012, then fits a fresh candidate on all training and evaluates on tuning. Mean average precision selects the candidate. Preprocessing is fitted anew within each fit fold. Singletons, including the scorecard, use predetermined defaults. Final estimators and their preprocessing are refit on train plus tune. Sigmoid and isotonic calibration are fitted on calibration predictions and outcomes. Policy Brier selects raw, sigmoid or isotonic. Policy calibrated predictions define the review cutoff using the protocol fraction and the higher quantile rule. The cutoff does not optimize monetary cost, and score ties can change achieved review share.

train() never requests holdout. evaluate() checks the protocol, split manifest and locked model hashes before reading holdout. The saved lock chain passes current verification, and the saved run log ends with evaluation completion followed by EDA generation. These artifacts support the reported implementation but do not prove every historical human action. The final evaluation has already been used and reported.

This is retrospective out-of-time validation, not verified as-of-time production validation. Thirty-six-month loan durations can extend beyond the start of later periods. No dated outcome history establishes that the historical labels were known at each fitting date. No particular individual outcome is claimed to have been unavailable on a specific date. Repeated borrowers cannot reliably be identified across different loans.

## Fitting periods by operation

'''+md(fit_scope)+'''

## Protocol A feature governance

'''+md(gov)+'''

Feature interpretation and transformation are verified in code. Timing evidence is only partly documented for every feature. In particular, issue month is used to derive credit-history age but is not itself a predictor. FICO midpoint and contract pricing fields are Protocol B only.

The exact A matrix prevents extra columns. Repayment totals, recoveries, last payment and updated bureau fields are blocked as post-origination information. The label, resolved-status candidate, loan status, partition and loan ID are blocked as outcomes or metadata. Member ID, titles, descriptions and URLs are privacy exclusions in staging. State and ZIP are not model inputs. Contract amount, interest, installment-derived ratios, grade and verification status belong only to the broader B protocol because they can reflect policy or uncertain decision timing. The forbidden set is not exhaustive by itself: matrix() selects the exact ordered feature registry and rejects an unexpected schema.

## Data pipeline and missing values

prepare_lendingclub.run checks the compressed archive checksum, streams every column as text, and accepts only numeric loan IDs. Non-loan lines must match documented summaries or the section heading with every other field null. Unrecognized records stop staging. The saved [pipeline summary](../reports/tables/atlas_method_audit/pipeline_summary.json) extracts the original manifest counts, parse failures, provisional labels and checks. Part A independently verifies its source/retained/summary counts. The manifest also reports unique loan IDs with no duplicates. The original staging tests use made-up compressed records and verify this behavior. [staging_fields.csv](../reports/tables/atlas_method_audit/staging_fields.csv) enumerates every retained source field and its parser type.

Blank trimmed strings become missing at staging. Numeric syntax must be valid and the result finite. Rate/utilization fields remove a trailing percent sign. Dates use explicit month-year parsing. Terms parse numeric month strings. Parsing failures are tallied. Schema-valid values can still be inaccurate. engineer() then applies nonnegative or strictly positive domains, marks future credit-line ages and open/total ratios above one missing, and log-transforms income and revolving balance. No general winsorization or upper-tail cap is implemented. Large nonnegative DTI and utilization values remain, and logs compress rather than cap large values.

Employment extracts the recorded duration digits, maps the less-than-one-year marker to zero and retains the domain through ten years. Zero is a duration-category convention, not proof of no employment. Missing tenure is not silently zero-filled. Conventional model pipelines use fit-sample medians and indicators only for numeric features with missingness at fit. Scaling follows imputation. Categorical values get the MISSING label and learned rare-category one-hot grouping. The scorecard uses a numeric missing bin when observed. Categorical MISSING can be pooled into OTHER below its frequency minimum. Unknown or absent-at-fit WoE bins map to neutral zero, so a separate learned missing group is not universally guaranteed.

The target is one for Charged Off and zero for Fully Paid. All other statuses are excluded after the date/term screen. Eligibility does not require complete features. These are final resolved statuses, not a fixed-horizon default target. [feature_missingness.csv](../reports/tables/atlas_method_audit/feature_missingness.csv) reports engineered missing counts, percentages and denominators for every feature in every period. Re-engineering all A values from the staged raw fields exactly matches the saved splits. It does not independently establish the historical source fields' timing.

## Notebook, charts and EDA audit

The executed notebook is an aggregate presentation of saved artifacts. [notebook_inventory.csv](../reports/tables/atlas_method_audit/notebook_inventory.csv) enumerates every figure/table/JSON display and custom-output cell, including execution evidence, preceding question and following text. [notebook_artifact_review.csv](../reports/tables/atlas_method_audit/notebook_artifact_review.csv) maps each display to population, code producer, aggregate source and limitations. Zero-based cell references permit review without changing the original notebook. Custom registry and reproduction displays are included, rather than silently omitted.

Outcome-based borrower/purpose/grade and affordability segment tables in eda.generate use only train, tune, calibration and policy. Source-wide resolution, term and label diagnostics do include later loans. The EDA generator requires evaluation_complete.json. extensions.run verifies the lock chain before its post-hoc holdout diagnostics and fits its challengers on train plus tune with policy evaluation only. This supports implemented ordering, not a claim that all notebook EDA predates modeling. The notebook's display order is not treated as execution chronology of the underlying analytical pipeline.

Most substantive figures have explanatory prose with appropriate descriptive limits. Tables sometimes share interpretation with an adjacent chart rather than receiving an individual interpretation. A heading alone is insufficient. The data-quality figure's broad train-only title is imprecise: correlations use train plus tune and missingness covers development. The model code itself comments train-only while using finaltrain for the association diagnostics. This is a naming/documentation discrepancy, not evidence that holdout fed those calculations. The title about policy indicators helping explain risk should be read as predictive association, not causation. No explicit unjustified causal effect claim was established in the inspected adjacent narrative. Dynamic artifact provenance that is not uniquely captured by a literal source read is marked for context review rather than inferred as certain.

## Leakage fixture evidence and actual scope

The added tests use actual Atlas imports with bytecode disabled and only made-up data. Row-local engineering is unchanged for earlier rows when later rows and labels change. Exact A-schema enforcement rejects added FICO input. Fitted imputation/scaling/category grouping and scorecard mappings/coefficients remain unchanged when later features are transformed. Positive controls deliberately refit with later data and altered labels and detect changed encoded dimensions or values and changed scorecard coefficients. A fitted calibrator remains unchanged under subsequent scoring, while refitting with corrupted labels changes it.

The orchestration fixture runs actual train() twice, mutates synthetic holdout features and labels, rejects any attempted holdout read, and compares all selected parameters, calibration choices, thresholds and flagged shares. It retains the production grid, fold logic and model families but reduces tree estimator counts for test cost. get_part is replaced by a private made-up frame loader, so real file I/O and full real-data runs are outside test coverage. These tests are evidence for the tested APIs and orchestration, not proof of complete end-to-end historical leakage prevention. Tuning, calibration and policy outcomes are allowed to affect their designated decisions, and tests do not incorrectly freeze those decisions against legitimate development changes.

One early positive-control assertion assumed equal encoded dimensions. Intentionally including a new later category changes that width, which is itself evidence of learning from later data. The test was corrected to detect either width or value changes, without changing Atlas code or a scientific tolerance.

## Gaps ranked by severity and recommended fixes

| Severity | Gap | Recommendation for the original project, not applied here |
|---|---|---|
| High | Historical labels and feature snapshots lack verified as-of availability | Obtain dated outcome events and original feature snapshots, define label horizon and reporting delay, then use purged chronological development with verified availability |
| High | Existing final period is already observed | Reserve a genuinely new later period or prospective sample for confirmatory evaluation |
| High | Accepted/resolved-only population and unknown repeated borrowers | Restrict claims to booked resolved loans, obtain representative outcomes and approved person-level grouping where lawful |
| Medium | Post-lock source EDA includes later outcomes, and immutable historical access history is incomplete | Preserve independent preregistration, signed locks and access logs, label every population and pre/post-lock diagnostic |
| Medium | WoE categorical missing can pool into OTHER and absent missing groups map to zero | Document the implemented fallback, test unseen missingness explicitly, consider a guaranteed missing group only under a new approved protocol |
| Medium | Policy period is reused for calibration choice and review threshold | Disclose reuse, assess stability on new periods, specify decision costs before claiming business utility |
| Low | Train-only diagnostic naming and shared chart/table interpretations | Rename train+tune diagnostics and add artifact-specific interpretation and direct provenance links |

No original Atlas changes were made to resolve these gaps. Recommendations require approval. The current audit does not authorize Part C or change its experimental protocol.

## One-page workflow explanation

Atlas starts with historical accepted loans. It removes recognized summary lines and checks that the source file is the expected archive. It keeps older loans with the required contractual term and a final Fully Paid or Charged Off status. That creates a research cohort with known final outcomes, not a complete applicant population.

The loans are ordered by origination month. Early loans train candidate models, the next period helps select candidate settings, another period fits probability calibration, and a policy period chooses the calibration method and an illustrative review threshold. The final period evaluates the frozen choices. This is called out-of-time validation because evaluation loans originate later. It is not proof that every historical outcome or feature was available at the simulated decision date.

Feature engineering turns raw values into meaningful inputs such as income on a logarithmic scale, credit-history age and an account ratio. Missing values stay identifiable. Conventional models learn medians and missingness indicators from their fitting data. Categories use a missing label and rare-category grouping. The scorecard groups numeric values into bins and learns weight of evidence, which compares the distribution of good and bad loans across bins. Logistic regression then combines those transformed features into estimated probabilities.

Information leakage means learning from information that should not be available for a particular fitting or selection step. Atlas excludes direct repayment fields from model inputs and uses separate periods for development tasks. Its final estimators are refitted on train plus tune. Those code protections do not repair missing historical timestamps or create outcomes for rejected applicants.

Calibration adjusts the probability scale using a separate period. A policy threshold flags relatively high predicted risk at an illustrative review capacity. It does not establish that rejecting flagged loans would save money. Final evaluation measures ranking, probability error and stability on later booked loans. The final period has already been reported, so it cannot now be treated as a newly untouched test set. Atlas is independent research and has no implied affiliation with or endorsement by FICO.

## Eight interview questions

1. **Why chronological instead of a random split?** Later origination cohorts better resemble the direction of future use. A random split mixes business eras. Neither alone establishes historical information availability.
2. **What does the target mean?** Final canonical charge-off versus fully paid among eligible resolved accepted loans. It is not default within a fixed horizon for all applicants.
3. **When is preprocessing learned?** Inside each candidate fitting fold initially. Final original models refit preprocessing and estimators on train plus tune. Calibration is fitted separately.
4. **What is WoE?** A smoothed log comparison of good and bad class shares in a bin. It uses training outcomes and therefore must remain inside the fitting sample.
5. **Why calibrate a logistic model?** Ranking and probability accuracy differ. A separate calibration period can adjust the scale, but later cohorts can still be miscalibrated.
6. **Does a missing employment value mean unemployed?** No. Missing is unknown, and recorded less-than-one-year tenure is encoded zero as a duration convention.
7. **What do the new leakage tests prove?** They test row-local engineering, frozen transformer behavior, calibration APIs and holdout isolation in synthetic train orchestration. They do not prove complete historical as-of validity.
8. **What would you improve first?** Establish dated features and outcome availability and reserve a new evaluation period. Keep population and business claims within the observed evidence.

## Reproduction and acceptance evidence

Optional actual-function test dependencies are pinned in requirements-audit.txt at their successfully used local versions. This audit does not claim a fresh installation of those additional dependencies.

Run scripts/audit_atlas_method.py with read-only Atlas and archive directories plus a new private temporary snapshot path. Run its --check mode after the audit and tests. This checks all original file bytes, raw archive hashes and existing Part A/B numerical evidence. Set ATLAS_READ_ONLY_DIR to run the actual-function tests, and disable Python bytecode writes. Ordinary environments without that explicit source setting skip these audit tests and do not claim them as passed.

Saved extraction, preservation and acceptance results are in the audit table directory. No individual records, identifiers, predictions or real-data fitted models are exported. No original notebook regeneration was performed. The release allowlist includes only approved audit scripts, tests, documentation and aggregates. Part C remains blocked pending independent review and explicit authorization.
'''
if (T/'acceptance.json').exists():
    acceptance=json.loads((T/'acceptance.json').read_text())
    text+='\nFinal acceptance: '+acceptance['tests']+'. Release verification: '+acceptance['release_verification']+'. Whitespace: '+acceptance['whitespace']+'. Complete fitted preprocessing and scorecard state and all synthetic model artifact hashes were unchanged in their fixture comparisons. See [acceptance.json](../reports/tables/atlas_method_audit/acceptance.json) and [leakage_tests.json](../reports/tables/atlas_method_audit/leakage_tests.json).\n'
Path('docs/ATLAS_METHOD_AUDIT.md').write_text(text)
