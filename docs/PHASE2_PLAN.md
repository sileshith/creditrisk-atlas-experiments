# Part C preregistration: mock rejection experiment

Status: design checkpoint only. No experimental model has been fitted. Implementation and fitting require explicit approval of this committed plan. Part D is not authorized. The governing specification is the original Phase 2 master prompt plus the accepted continuation requirements.

Verified parent baseline: `19e967202d38be479bc4493ea848e420940197e8`, branch `phase-2`. Gates A and B and the supplementary Atlas audit have passed independent review. The preregistration identifier is the Git commit that first introduces this file. Record that commit and this file's SHA-256 in every future run manifest. A commit cannot contain its own hash. The closeout message will report it, without amending this plan after fitting.

All numerical settings below are predetermined design constants, not measured findings. No final evaluation results were opened or recomputed to select them. Previously published Atlas performance is known context, not evidence from a new untouched test set. No model, propensity fit, approval-intercept computation or exploratory experiment is performed at this checkpoint.

## 1. Research question and estimand

Among LendingClub loans that Atlas already found eligible, how do scorecards trained under simulated approval selection perform on the loans the simulation excludes? Do estimated inverse probability weighting or fuzzy augmentation reduce probability error or ranking differences? Does dependence on a bureau variable hidden from the scorecard change those results?

The outcome Y is canonical final Charged Off (1) versus Fully Paid (0), conditional on the verified Atlas cohort. It is not default within twelve months. The primary evaluation target is the simulated-rejected subset of the final chronological period, under each registered selection mechanism. The full final-period cohort is the secondary population target. Simulated-approved performance is reported separately. These are finite-cohort predictive comparisons, not causal effects of approval.

The verified cohort contains 454,535 unique loans. Membership and dates must equal the [Part B evidence](../reports/tables/cohort_bridge/validation.json) and [audited periods](../reports/tables/atlas_method_audit/periods.csv). No eligibility rule can be changed to improve experimental results.

### Falsifiable hypotheses and interpretation

Define D_kj(g) = Brier(Model k, group g) minus Brier(Model j, group g). Negative favors k. Means below average the twenty registered selection seeds equally, rather than pooling different selected populations.

| ID | Registered prediction | Evidence that contradicts the prediction |
|---|---|---|
| H1 | Approved-only fitting has larger simulated-rejected Brier than the idealized all-loan benchmark in each smooth scenario: mean D_21(rejected) > 0 | Mean D_21 is zero or negative |
| H2, primary correction contrast | In Scenario 1, estimated weighting improves over approved-only fitting on simulated-rejected Brier: mean D_32(rejected) < 0 | Mean D_32 is zero or positive |
| H3 | Weighting leaves a larger residual benchmark gap when FICO affects selection: mean D_31(rejected, Scenario 2) exceeds that in Scenario 1 | The registered difference is zero or negative |
| H4 | Fuzzy augmentation improves on approved-only fitting in Scenario 1: mean D_42(rejected) < 0 | Mean D_42 is zero or positive |

Report these contrasts even if they contradict every prediction. Scenario 2 fuzzy augmentation, full-population and approved-population contrasts, and all ranking metrics are secondary. A Brier improvement of at least 0.001 is the predetermined practical reporting threshold, chosen by judgment. Smaller changes are reported as small, even if their sampling interval excludes zero. An interval containing zero is inconclusive about its direction. No practical, sampling or seed criterion authorizes retuning. These intervals are exploratory, without familywise multiple-comparison control or claims of universal method superiority.

Scenario 1 is selection on observed engineered features, not a guarantee that a finite coarsened WoE scorecard or a misspecified propensity model recovers the benchmark. Scenario 2 hides a feature used by selection. The two scenarios induce different rejected subsets even with shared uniforms. H3 is a predictive comparison of residual gaps, not a pure causal FICO effect. Neither simulation establishes what happens for real LendingClub rejections.

## 2. Permitted data and exact feature registry

Only the verified Atlas cohort is used in Part C. Reproduce its membership from the accepted archive with the locked eligibility rules. The genuine rejected archive is not an input to the experimental loader, label vault, preprocessing, propensity fitting, fuzzy augmentation or evaluation. Existing Part A/B aggregates may be referenced without loading genuine rejected records. Never generate or attach repayment outcomes for genuine rejected applicants.

Protocol A has twelve numeric predictors in this exact order:

`log_income`, `dti`, `emp_years`, `credit_age_months`, `delinq_2yrs`, `inq_last_6mths`, `open_acc`, `pub_rec`, `log_revol_bal`, `revol_util`, `total_acc`, `open_to_total_ratio`.

The two categorical predictors follow in this exact order: `home_ownership`, `purpose`.

Use the audited row-local transformations in [feature_governance.csv](../reports/tables/atlas_method_audit/feature_governance.csv). Positive income becomes log1p(income). Nonnegative revolving balance becomes log1p(balance). Other audited numeric domains, employment encoding, calendar credit age and open/total-account ratio are retained exactly. No new predictor, winsorization, target encoding, sample exclusion for missing features or data-driven feature selection is allowed. Employment less than one year encodes zero duration, not proof of no employment.

FICO midpoint F = (fico_range_low + fico_range_high)/2 is available only to the Scenario 2 selection simulator and authorized selection diagnostics. Require finite ordered bounds and midpoint in [300,850], otherwise F is missing. FICO is absent from every scorecard matrix, every propensity matrix, hyperparameter search and calibration covariate. No grade, interest rate, contract amount, installment, verification status, geography, repayment field, updated bureau field, loan identifier or issue date is a predictor. Identifiers and dates are administrative tools for cohort checks, ordering and partitions only.

### Concise development data-access matrix

T, U, C and P denote training, tuning, calibration and policy. A=1 means mock-approved. X means only the exact Protocol A registry. All entries concern development before the final evaluation lock.

| Component | Observations/features permitted | True outcomes permitted | Explicitly unavailable |
|---|---|---|---|
| Model 1, idealized benchmark | All T X to fit, all U X to tune, all C X to calibrate, all P X for locked diagnostics | All T/U/C/P Y inside an isolated benchmark branch | FICO and genuine rejected records as predictors, any final-period development access |
| Model 2, approved only | Approved T X to fit bins/maps/coefficients, approved U X to tune, approved C X to calibrate, approved P X for diagnostics. Can score rejected X with frozen artifacts | Only A=1 Y in each permitted development period | Every A=0 true Y at every development operation |
| Model 3, estimated IPW | Model 2's approved observations for supervised fitting, with training-only estimated propensity weights. Propensity branch can use all T X and approval labels A | Only A=1 Y for bin maps, coefficients, tuning and calibration | A=0 true Y, FICO, known simulator probabilities as fitted propensities |
| Model 4, fuzzy augmentation | Approved T X plus two fractional-outcome copies of every rejected T X. Inherits Model 2 bin edges, category groups and WoE maps, uses Model 2 raw probabilities as fractional labels. Approved U/C/P for selection/calibration/diagnostics | Only A=1 true Y. Rejected copies have constructed good/bad labels weighted by Model 2 probabilities | Actual A=0 true Y, including during inherited-map fitting, tuning and calibration |
| Selection simulator | All T selection inputs to fix its normalizers/intercept, applies unchanged to later-period inputs | None | Any Y-dependent rule fitting or outcome-based weight choice |
| Evaluation-only scorer | After global lock: all final-period X, fixed A and frozen model predictions | Final Y for metrics only, including A=0 | Feedback to any learned artifact or development choice |

Model 1's privileged outcome access must be isolated from Models 2-4. Complete their development choices before exposing benchmark diagnostics to the analyst. A separate outcome vault may retain real Y for later evaluation, but development views for Models 2-4 must physically omit rejected Y. Do not rely on callers voluntarily ignoring a supplied column. Model 4 fractional labels are not claims about actual individual repayment outcomes.

## 3. Exact selection mechanisms

All rule weights and transformations in this section are fixed by judgment before any experimental result. They are not fitted to repayment outcomes. Selection input normalization is distinct from scorecard and propensity preprocessing.

For each selected numeric input x in training T, calculate the median m_x and interquartile range s_x = Q_0.75(x) - Q_0.25(x) from finite values of all eligible training loans, without Y. Quantiles use the linear interpolation convention. If s_x is zero, use 1. If a training input is entirely missing, set m_x=0 and s_x=1 and record the condition. For all periods define

    z_x = clip((x - m_x) / s_x, -3, 3), if x is observed
    z_x = 0, if x is missing
    sigmoid(v) = 1 / (1 + exp(-v))

The missing value is neutral in this simulator by design, not evidence about its risk. The same normalizers and missing convention apply unchanged after training. Report the normalizers and rule configuration as aggregates.

### Scenario 1: observable-feature selection

    r_1(X) = 0.45*z_dti + 0.25*z_revol_util
             + 0.15*z_inq_last_6mths - 0.15*z_log_income
    p_1(X) = 0.05 + 0.90*sigmoid(alpha_1 - r_1(X))

### Scenario 2: additional hidden FICO dependence

    r_2(X,F) = r_1(X) - 0.75*z_F
    p_2(X,F) = 0.05 + 0.90*sigmoid(alpha_2 - r_2(X,F))

Compute F's normalizer on eligible training loans only, with no outcomes. Increased DTI, utilization and inquiries weakly increase apparent risk. Higher income and FICO weakly decrease it. Each smooth probability decreases as apparent risk increases and remains between 0.05 and 0.95. Clipping can make the relationship flat at the extremes, never reverse its sign.

For each smooth scenario separately, solve the unique intercept equation

    mean over eligible T of p_s = 0.60

by bisection over [-40,40], absolute mean-probability tolerance 1e-12, at most 200 iterations. Stop if the target is not bracketed or convergence fails. No outcome may enter this computation. This fixes an expected training approval proportion, not a realized count. Never redraw, shift the intercept or change weights to force exactly 60% realized approvals. Apply each intercept unchanged to U, C, P and final evaluation and report realized simulated approval proportions in every period.

For seed k, draw independent uniform U_i in canonical order (issue month, numeric loan ID), separately within each period, using NumPy Generator with PCG64 and SeedSequence([k, period_index]), where period indices are 0=T, 1=U, 2=C, 3=P, 4=final. Define A_i,s,k = 1{U_i <= p_s,i}. Reuse the same U_i for both smooth scenarios, preserving a coupled scenario comparison. No outcome-dependent sorting, retrying or seed selection is allowed. Save the ordering algorithm and cohort/order fingerprints without exporting identifiers.

### Hard-cutoff stress test

Set c = training Q_0.60(r_1), using method='higher'. Define A_hard = 1{r_1 <= c} in every period. Keep the cutoff unchanged. Ties may make the training approved proportion exceed 60%. Report this rather than breaking ties using outcomes or changing c.

True selection probabilities here are zero or one. For regions with zero chance of approval, repayment risk cannot be identified from approved labels by inverse weighting. Run the same four procedures as a diagnostic comparison, but label Model 3's hard-cutoff output a misspecified extrapolation diagnostic with no positivity-based correction justification. Estimated logistic probabilities and numerical clipping cannot restore actual support. Report the true zero-support mass explicitly. Do not report infinite true weights or claim unbiased recovery.

The hard rule is deterministic and does not use the selection seed. Represent it for every registered seed in the configuration accounting, but cache identical fits and explicitly disclose that these are identical replications, not twenty independent hard-cutoff selections.

## 4. Chronological roles and freeze rules

| Period | Issue months | Verified loans | Permitted learning role |
|---|---|---:|---|
| T, training | January 2009-December 2012 | 70,753 | All learned feature distributions, bin edges, WoE maps, propensity fit and scorecard coefficients |
| U, tuning | January-June 2013 | 41,124 | Select logistic regularization using permitted labeled observations only |
| C, calibration | July-December 2013 | 59,298 | Fit the fixed sigmoid calibration family using permitted labels and weights |
| P, policy | January-June 2014 | 71,955 | Prespecified frozen-development diagnostics and integrity checks only |
| Final evaluation | July 2014-June 2015 | 211,405 | One post-lock evaluation of all registered methods, groups and seeds |

Counts come from the previously verified [period evidence](../reports/tables/atlas_method_audit/periods.csv). A global lock must cover all scenarios, methods and seeds before any experimental final-period outcomes are opened. It records the plan commit, data and membership fingerprints, rule normalizers/intercepts, propensity configuration, learned bins/maps, coefficients, selected C, calibrators, code commit and seeds. Keep fitted real-data artifacts private and untracked, publish only configuration and aggregate lock hashes.

**Explicit difference from original Atlas:** Atlas selected candidates using inner/training folds and then refitted preprocessing and estimators on training plus tuning. Part C does not do that. Part C learns preprocessing and fits scorecard coefficients on T only. U chooses C but is never added to the coefficient-fitting sample or to bin/propensity fitting. C fits calibration only. P does not choose or revise anything. No parameter or representation is refitted on T+U, C, P or final evaluation.

Label-free composition diagnostics before lock are limited to T and the authorized development periods. Model 2-4 outcome diagnostics in U/C/P use approved labels only. No pre-lock mock-rejected outcome EDA, benchmark-result inspection to revise settings, or final evaluation EDA is allowed. Prior published Atlas outcomes remain known, and the original period is not newly untouched. After lock, final outcomes and rejected development outcomes may be used for explicitly labeled evaluation diagnostics, never for development.

There is no new policy-threshold optimization in Part C. Primary metrics assess probability predictions without a classification cutoff. The simulated approval thresholds are exogenous selection rules, not fitted lending recommendations.

## 5. Common WoE logistic family

All four scorecards use the same feature registry, quantile-bin recipe, smoothing, logistic solver and C grid. Numeric missing values use explicit bins, not median imputation. No scaling is applied to WoE predictors. Selection normalization and the propensity pipeline are separate objects and cannot mutate scorecard preprocessing.

For each numeric feature, initialize cuts at training finite-value quantiles 0.2, 0.4, 0.6 and 0.8 with linear interpolation. Remove duplicate cuts and cuts at the observed minimum or maximum. Bins are half open and use searchsorted(side='right'). Keep a distinct MISSING label for nonfinite values. If all values are missing, there are no finite cuts and a missing label remains. Unlike original Atlas, do not merge bins using monotonicity constraints. This predetermined simplification must be disclosed when comparing with Atlas.

For categorical features, convert missing values to a reserved MISSING category which is never pooled. Group nonmissing training categories with fewer than 100 observations into reserved OTHER. Unseen later categories map to OTHER. Escape or namespace literal source strings so that reserved labels cannot collide with genuine categories.

Model 1 initializes numeric edges and category groups on all T. Model 2 initializes them on approved T. Models 3 and 4 inherit Model 2's frozen edges and groups within the same seed/scenario. Model 3 re-estimates supervised WoE maps with approved training IPW counts. Model 4 also inherits Model 2's frozen WoE maps and does not re-estimate them from pseudo labels. Thus fuzzy source-probability tuning cannot feed back into its fitted representation. These methods differ in permitted learning weights and label information, without using later feature distributions to change support. Model 1 remains an idealized all-loan fitted benchmark with its own training population, not the exact frozen Atlas model.

For Model 1, Model 2 or Model 3, feature j, bin b and permitted learning weights w, define

    B_b = sum(w_i*y_i for i in bin b)
    G_b = sum(w_i*(1-y_i) for i in bin b)
    B = sum_b B_b, G = sum_b G_b
    WoE_b = log(((G_b + 0.5)/(G + 0.5*K)) /
                ((B_b + 0.5)/(B + 0.5*K)))

K includes all defined finite/category bins and the reserved missing/other groups for that feature. An entirely empty-at-fit bin maps to neutral WoE zero, which overrides the formula for that bin. Preserve its empty status in aggregate diagnostics. Estimate maps only from each method's permitted T learning records and weights. Model 4 reuses Model 2's maps exactly, rather than estimating a separate map. The numerical smoothing constant is fixed, not tuned. Different models' supervised maps can differ even when their cut boundaries are shared.

Fit sklearn LogisticRegression(penalty='l2', solver='lbfgs', fit_intercept=True, max_iter=2000, tol=1e-8) on the resulting fourteen WoE predictors. No class balancing. Candidate C values are [0.01, 0.1, 1.0, 10.0]. Fit every candidate on the permitted T sample using its frozen maps. Stop and diagnose any nonconvergence instead of accepting it or silently increasing iterations after seeing performance.

Select C by minimum tuning Brier using all U labels for Model 1, approved U labels for Models 2 and 4, and approved U inverse-propensity-weighted Brier for Model 3. Break an exact tie by smaller C. Do not use final metrics, rejected U outcomes, AUC, or a preferred story as a tie-breaker. Maps and numeric/category cuts do not change across candidate C values. Selection does not trigger T+U refitting.

### The four estimators

1. **All loans, idealized benchmark.** All eligible T true labels and unit weights define bins/maps and coefficients. This access is unavailable in actual reject inference. Its final predictions are identical across selection seeds/scenarios, so compute once, reuse transparently and still evaluate each seed's different subgroup masks.
2. **Approved only.** Only A=1 T records, actual outcomes and unit weights define its bins/maps and coefficients. Its selected raw scorecard is the source of fuzzy probabilities. Later rejected features may be scored but never used to update it.
3. **Estimated IPW.** Fit approved T outcomes with estimated propensity weights in both supervised WoE counts and logistic loss, using Model 2 bin boundaries/groups. The propensity procedure below supplies weights without FICO or rejected repayment outcomes.
4. **Fuzzy augmentation.** First freeze Model 2's selected T-fitted raw scorecard. For each A=0 training loan, compute q_i = Model 2's raw predicted probability, clipped to [1e-6, 1-1e-6]. Add one bad copy y=1 with weight q_i and one good copy y=0 with weight 1-q_i. Retain each A=1 training observation once with its true outcome and weight 1. Keep Model 2's bin boundaries, groups and WoE maps frozen, transform all eligible T features through them, then fit Model 4 logistic candidates with the fractional row weights. Fuzzy labels enter only Model 4's logistic loss, not preprocessing or a newly supervised bin map. Each rejected loan contributes total weight 1, not 2. No true rejected Y enters any count or loss.

Model 4 uses the selected Model 2 **raw, pre-calibration** probabilities, not benchmark probabilities or true rejected outcomes. Approved U chooses Model 4's C. Model 4 calibration also uses approved C true labels only, without fuzzy copies from C. This deliberately conservative calibration access can retain selection bias and must be disclosed. Fuzzy augmentation can reproduce existing model assumptions rather than add independent outcome information. With inherited WoE maps, matching regularization and exact optimization, the source Model 2 coefficients are a stationary solution for the added fractional rows because their bad-copy probability equals the source prediction. Near-identical Model 2/4 results are therefore a scientifically meaningful possibility, not an implementation failure to tune away.

Normalize supervised logistic training weights to mean 1 over unique real training observations represented in that method, not over the two-copy fuzzy row count. Model 3 normalization uses the number of approved T observations. Model 4 total weight already equals the number of unique eligible T loans and is unchanged. These conventions fix the interpretation of C. Use the specified IPW weights for Model 3 class counts. Model 4 does not alter its inherited Model 2 class-count maps. No extra weight adjustment based on performance.

## 6. Estimated propensity and inverse weighting

The known p_s is a simulator object used for approval draws and diagnostics. It is not substituted for Model 3's estimated propensity. Do not add an oracle-IPW fifth performance model.

For each smooth scenario/seed, fit a separate approval classifier e_hat(X) = sigmoid(beta_0 + beta' h(X)) on **all eligible T features and binary simulated approval labels A**, not repayment Y. Use the fourteen Protocol A engineered inputs only. Numeric preprocessing is training-all medians (all-missing median zero), twelve fixed missingness flags, then StandardScaler on imputed values and flags. Category preprocessing is MISSING retained, rare nonmissing categories below 100 pooled to OTHER, followed by one-hot encoding with an explicit OTHER column. Fit every statistic, category map and encoder on T only. Unknown later categories use OTHER. No FICO or numerical risk score input, no outcome supervision, no hyperparameter tuning.

Use LogisticRegression(C=1.0, penalty='l2', solver='lbfgs', max_iter=2000, tol=1e-8), with unit approval-label fitting weights. Raw continuous inputs and an additive logistic family intentionally need not match the robust-clipped simulator, especially in Scenario 2. Estimated propensity is therefore fallible even with the observed registry.

For approved loan i, define

    e_i = clip(e_hat(X_i), 0.01, 0.99)
    w_i_raw = min(1/e_i, 20)
    w_i_fit = w_i_raw / mean_approved_T(w_raw)

Training-normalized weights feed Model 3's T WoE and logistic fitting. For tuning weighted Brier and calibration, evaluate the unchanged propensity model and use raw capped weights, normalized to mean 1 within the relevant approved period. Period normalization changes loss scale, not the propensity rule. Record its constant explicitly. Never choose a cap after viewing results or discard inconvenient weights.

Publish estimated-propensity quantiles, known-propensity quantiles, cap/clipping fractions, weight quantiles/maxima and effective sample size ESS=(sum w)^2/sum(w^2), by scenario/seed/period and approval group. Save training propensity calibration against A and comparisons with known p_s as simulator diagnostics. These are models of **mock selection within the accepted cohort**, not models of accepted-versus-genuinely-rejected status. Use the same numerical procedure for the hard-cutoff diagnostic while prominently stating its true zero-support failure.

## 7. Calibration

Calibration family is fixed sigmoid-on-logit, without choosing raw versus isotonic after results. Clip raw scorecard predictions to [1e-6,1-1e-6], take the logit and fit LogisticRegression(C=10000, penalty='l2', solver='lbfgs', max_iter=2000, tol=1e-8) with intercept on permitted C labels only.

Model 1 calibrates on all C. Models 2 and 4 calibrate on approved C with unit weights. Model 3 calibrates on approved C with the fixed estimated-propensity weights defined above. No rejected C true labels, no final labels, no FICO covariate and no calibration-family search. Report calibrated probabilities as primary predictions and raw metrics as secondary diagnostics. Do not apply any holdout-based recalibration.

Stop if a required fitting, tuning or calibration label view has fewer than two outcome classes, or if an approval classifier has only one approval class. Do not silently skip a seed or substitute a method. All such failures must be accounted for and resolved through review before continuation.

## 8. Metrics and evaluation groups

For each scenario, seed, model and final population (all, mock-approved, mock-rejected), save n, charge-offs, fully-paid count, predicted charge-off mean, observed charge-off mean, and these metrics:

- ROC-AUC: the probability a random event scores above a random nonevent, giving ties half credit.
- Gini: 2*ROC-AUC - 1.
- KS: maximum absolute difference of event and nonevent empirical score CDFs, evaluated after whole tied-score groups, including endpoints.
- Brier: arithmetic mean of (p_i - y_i)^2, with equal real-loan weight for final evaluation.
- Predicted minus observed charge-off rate: mean(p) - mean(Y), in probability units and clearly labeled percentage points when multiplied by 100.

No final metric uses training/IPW/fuzzy weights. They affect learning, not the observed evaluation estimand. Publish group denominators and outcome counts with every result. Mark AUC, Gini or KS undefined for a group or resample lacking either class. Never replace undefined metrics with zero. Publish all registered configurations and reasons for unavailable results.

Primary endpoint: final simulated-rejected calibrated Brier, with H2 as the primary correction contrast. H1/H3/H4 and secondary metrics remain reported. Also report paired contrasts of each correction to Model 2 and each nonbenchmark method to Model 1, for all three populations and both smooth scenarios. Report hard-cutoff comparisons separately as stress diagnostics.

Compare the Model 1 full-cohort final ROC-AUC and Brier with the frozen Atlas reference values 0.6249 and 0.1231 from the governing specification. Preserve precision labels. Explain differences through the registered changes: T-only coefficient/preprocessing fitting, quantile-only cuts without monotone pooling, reserved missing categories, fixed sigmoid calibration, C selection and fit sample. Do not alter Part C to match those metrics. No original final-result table needs to be re-opened to choose this design.

## 9. Seeds and separate uncertainty sources

Selection seeds are exactly integers 1001 through 1020 inclusive. All twenty must be present for each smooth scenario. Use the canonical period/order RNG scheme above. Deterministic algorithms otherwise have seed 42 where an API requires it. Independent synthetic leakage fixtures use seeds 7001 and 7002. Bootstrap draws use PCG64 with seed 82026. No seed searching or replacement.

### Selection variability

Across the twenty independent smooth selections, report each seed's point metrics and paired metric contrasts, their arithmetic mean, sample SD (ddof=1), minimum and maximum. This is simulation variation conditional on the same observed archive, not a confidence interval over future borrowers. Benchmark and deterministic hard-cutoff repeats are cached and identified as having no independent selection variation.

### Sampling uncertainty conditional on selection

Use 1,000 paired issue-month block bootstrap replicates of the final period. The blocks are its twelve origination months. Draw twelve month labels with replacement per replicate and apply each month's multiplicity to all its real loans. Keep outcome/prediction/approval membership matched. The **same month draw** is used for every scorecard, seed and scenario. This pairs method comparisons and coupled scenario comparisons and avoids pretending that resampled models are independent.

Do not refit, recalibrate, resimulate approval or change weights inside the bootstrap. Compute population/subgroup metrics with that seed's original A masks and the common month multiplicities. Multiplicities are evaluation sampling weights, not training IPW. Save per-seed percentile 95% sampling intervals and paired-difference intervals using linear-interpolated 0.025 and 0.975 quantiles. Also compute the mean paired contrast across twenty seeds within each shared bootstrap replicate and its percentile interval. This reports sampling uncertainty of the seed-averaged result separately from selection SD. Do not pool seed variation and bootstrap variation into a single interval or claim twenty independent borrower cohorts.

For AUC/KS, exclude undefined paired replicates consistently within the contrast, report their number, and require at least 950 valid replicates to display an interval. Otherwise report the interval unavailable and explain. Brier/rate intervals still require nonempty subgroup samples. Do not redraw until an interval looks favorable. The small number of month blocks, retrospective cohort and unidentified repeat borrowers limit these approximate intervals. No borrower bootstrap or strong population-sampling claim is justified.

## 10. Mandatory implementation leakage and integrity tests

Implement these before real experimental fitting. Use explicitly labeled made-up fixtures with positive controls. The tests must exercise the actual Part C pipeline, not merely check a standalone illustrative formula.

1. **Hidden outcome perturbation.** Hold X, A, seeds and approved Y fixed. Replace every rejected T/U/C/P outcome in the private vault by its complement and by permuted values. Models 2-4 must have identical numeric/category edges, WoE maps, coefficients, selected C, propensity parameters, fuzzy weights and calibrators, with byte-identical learned artifacts where deterministic serialization permits. Assert that development views never supplied these labels. Model 1 is deliberately excluded from this invariance claim because it is allowed all outcomes.
2. **Forbidden-read positive control.** Deliberately expose a rejected label to a fixture binning/tuning branch. The access guard must fail. A deliberately label-leaking fixture implementation must change a learned result or trip an explicit access assertion.
3. **Final-label perturbation.** Before the global lock, change final Y and require all development decisions and artifact hashes to be unchanged. Instrument the loader to fail on any final label read. After lock, changing final Y must change suitable evaluation metrics as a positive control.
4. **Frozen preprocessing.** Change U/C/P/final features and missingness while T stays fixed. Learned selection normalizers/intercepts, numeric cuts, category groups, medians/scalers, propensity preprocessing and WoE fitting state must remain unchanged. U may legitimately select a different C if approved tuning predictions change, and C may change calibration. Isolate those legitimate decisions from the asserted frozen training representations. For Model 4, inherited preprocessing must remain unchanged even if permitted U-based C selection changes the source Model 2 probabilities and therefore Model 4's T fractional labels. Such changes may legitimately affect Model 4 coefficients, not its preprocessing. A contaminated refit using later rows must be detected by a positive control.
5. **FICO exclusion.** Exact ordered registry checks reject FICO columns in all scorecard and propensity inputs. Alter F at fixed X and fixed A and require Models 1-4 and estimated propensity to remain unchanged. Separately confirm that changing F can change Scenario 2's simulated p and A. This distinguishes permitted hidden selection from forbidden predictor access.
6. **Genuine-rejected exclusion.** Source provenance and loader allowlists reject the real rejected archive as experimental labeled data. A fixture pretending to be a genuine rejected source must fail before model fitting or pseudo-label creation.
7. **Fuzzy provenance.** Rejected training copy weights must equal frozen Model 2 raw q and 1-q, sum to one per real loan, and remain unchanged when hidden Y changes. Changing Model 2 fixture predictions must change these weights. Neither Model 1 nor hidden Y is a permitted source.
8. **Propensity and weights.** Check train-only fit, exact allowed registry, approval-label target, clipping/cap/normalization, ESS, and no substitution of known simulator p. Verify support failures in the hard cutoff are reported even when estimated weights are finite.
9. **Selection rules.** Check monotonic directions, probability bounds, expected-rate intercept equation, unchanged later rules, seed repeatability, scenario coupling, hard-cutoff application and the complete twenty-seed manifest.
10. **Metrics and pairing.** Test score ties, one-class samples, empty subgroups, metric identities, unweighted final evaluation, common bootstrap draws and contrast signs. Paired predictions from each real loan must be resampled together across methods.
11. **Original evidence preservation.** Check hashes of the original Atlas project and raw archives and compare all existing numerical evidence with the approved baseline. No rewrites to original data or experiments history.

Report each test's coverage and its limits. Synthetic tests do not prove historical feature timing, label availability or complete real-world leakage prevention. If a test or gate fails, stop, diagnose and report. Never bypass it with weaker assertions or increased tolerances.

## 11. Independent numerical reproduction and Gate C

A separate verification module must not import production metric functions. From private post-lock predictions and true evaluation labels, independently calculate ROC-AUC by tied-rank/Mann-Whitney arithmetic, Gini algebraically, KS by grouped cumulative event/nonevent counts, Brier and predicted/observed rates by direct sums. Independently reconstruct all final group masks, denominators and outcome counts for every registered seed/scenario/model. Verify the headline contrasts and their signs.

Persist private prediction arrays and sorted-order fingerprints only in authorized temporary scratch storage when needed. Never commit them, individual identifiers, row-level scores or trained real-data models. Publish aggregate metrics and independent reported-versus-recomputed checks, with configuration and input hashes. Compare counts exactly and finite metric values with absolute tolerance 1e-10. Calculate from full-precision private arrays and serialize aggregates with 17 significant digits so serialization does not recreate the Part A intermediate-rounding error. Undefined values require matching reasons, not tolerance comparisons.

Independently reconstruct bootstrap month multiplicities from the registered RNG design. Use independent grouped weighted-rank/ECDF arithmetic to verify sampling intervals for every primary Brier contrast and all headline ranking contrasts. Save the verification methods and valid-replicate accounting. Sharing input prediction arrays and the specified random draws is permitted, sharing the production metric implementation is not independent reproduction. This verifies arithmetic and pairing, not an independent scientific validation of the fitted estimator or unseen population.

Gate C requires the preregistration commit predating all experimental fitting, an approved design, all registered configurations accounted for, passing actual-implementation leakage tests, the complete twenty-seed smooth-scenario evidence, independent metric reproduction, properly paired uncertainty, preserved prior data/evidence, release verification and explicit limitations. A clean temporary clone must reproduce fixture tests and, with authorized data/private scratch, the full experiment and its aggregate checks before the final Part C handoff. Do not claim success from fixtures alone. Record actual run times and dependency versions. If a run is interrupted, resume only by validated immutable configuration hashes, never by replacing unfavorable seeds.

## 12. Evidence-led EDA and reporting plan

Reuse Part A/B population evidence. The Atlas organizing concept is concise: territories are populations, boundaries are eligibility/selection, regions are risk segments, changes over time are drift, unknown territories are missing repayment outcomes, and navigation uses scores, probabilities and policies. Do not turn it into extra analyses or decorative graphics.

Only the following analyses are planned, using development data as allowed above and final data only after lock:

- Simulated approval proportion and fixed Phase 1 DTI/employment segment composition by period/scenario/seed. Employment remains a data-quality warning. Report missing/invalid categories, not just normalized valid shares.
- Known/estimated propensity distributions, selected-versus-excluded support and weight stability, including ESS and clipped/capped fractions. Use training-defined bins on later data.
- All four scorecards' registered discrimination, Brier and predicted-versus-observed rates for all/approved/rejected populations, with seed variation and sampling uncertainty kept distinct.
- Fixed calibration bins [0,0.1), [0.1,0.2), through [0.9,1], using equal real-loan evaluation weight. Suppress segment display cells with n<100 or fewer than ten events or nonevents, and report suppressed counts. Do not suppress required overall evaluation results or hide undefined metrics.

Reserve at most three new figures for Part C: selection/support and weight diagnostics, the primary model-comparison chart, and calibration/group-rate comparison. Tables cover remaining questions. This leaves room within the master prompt's maximum of six new figures across Phase 2. Figure titles must state the computed main point. Every new table/figure must explain what it shows, why it matters and what it does not prove. No plots are created at this design checkpoint. No post-lock visual finding can change the registered experiment.

At the authorized README documentation stage, include exactly: “Like a geographical atlas, CreditRisk Atlas maps the landscape of credit risk through borrower populations, eligibility boundaries, risk segments, temporal changes and uncertainty in lending decisions.” Preserve existing AI-assistance and dataset attribution. At authorized Part F, use the subtitle: “Mapping population selection, credit risk and uncertainty in lending decisions.” Neither stage is authorized now.

## 13. Beginner explanation and interview preparation commitments

The experiment asks what happens when the outcomes a model can learn from are selectively visible. Selection bias means those visible loans can differ from the intended population. Selective labels are the missing repayment outcomes for genuinely excluded people. This simulation uses known outcomes of accepted Atlas loans only to measure that learning problem under a controlled artificial rule.

A WoE scorecard bins predictors, compares good/bad class shares and uses logistic regression to combine those comparisons into a probability. A propensity score estimates simulated approval probability. IPW gives more learning weight to approved loans that were unlikely to be seen. It depends on support and a sufficiently informative propensity model. Fuzzy augmentation gives each excluded training loan fractional good/bad copies using Model 2's guesses. It adds assumptions, not observed repayment evidence.

AUC measures ranking across events and nonevents, Gini rescales AUC, KS measures class separation along scores, and Brier measures squared probability error. Calibration compares predicted probabilities with observed frequencies. Bootstrap intervals describe approximate sampling uncertainty, while variation across selection seeds describes a different source of instability. Population drift can change both ranking and probability accuracy.

When implementation is authorized, expand each of these concepts, plus chronology and leakage, in plain-language interview notes using four prompts: what it means, why it is used, the exact project implementation, and its limitations. Include actual unfavorable results rather than a success story. Keep private interview notes under the already-ignored private directory, never committed. Public explanation must not imply affiliation with, endorsement by, or use of this research by FICO.

## 14. Preserved limitations and change control

Every experiment loan was already accepted by LendingClub. Mock rejection is not genuine rejection, and record counts or simulated approval proportions are not real lending approval rates. The outcome conditions on final canonical status and cohort inclusion. Exact historical snapshots, measurement timing and outcome availability remain unverified. Loan terms can overlap subsequent origination periods, and no verified dated event history establishes what a historical model could have known. Repeated borrowers cannot reliably be linked across loans. No claim is made about any particular outcome's unavailability on a specific past date.

The original final evaluation period is already published. Model 1 is impossible in real rejection settings. Propensity clipping changes the weighted learning target, finite samples and model misspecification can prevent MAR correction, hidden FICO can leave residual selection, and hard-cutoff support failure precludes justified inverse-probability recovery. Fuzzy augmentation can reinforce Model 2's errors. Month-block intervals have few blocks and do not resolve borrower dependence.

Do not claim causal effects, savings, proprietary score replication, production readiness, live fixed-horizon PD validity or superiority for real rejected applicants. Report negative and inconclusive findings. Do not build an accepted-versus-genuinely-rejected classifier, causal experiment, dashboard or later phase.

This checkpoint authorizes only this plan and deliberate release-allowlist support. Stop after its local commit and request independent design review. No experimental fitting, approval simulation, model-result inspection, Part D work or push is authorized by the preregistration step alone.

### Prospective amendment log

| Version | Stage | Change | Reason | Approval and result-access status |
|---|---|---|---|---|
| 1 | Preregistration | Initial complete design | Implement controlling specification before model fitting | Awaiting independent design review, no experimental results inspected |

Every later deviation requires an append-only explanation with its code/plan commit, reason, affected analyses, approval status, and whether any evaluation result was already visible. After final outcomes are opened, corrections for genuine implementation errors must retain the original results and be labeled amendments, never silently rewritten as preregistered choices. A scientific design change requires review before dependent fitting. Never change settings to improve the story.
