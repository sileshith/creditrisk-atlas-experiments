# Part C: Mock rejection experiment

This is a chronological simulation within already accepted Atlas loans, not real reject inference validation. The preregistered design and all scientific constants were fixed before real fitting. No Part D notebook or later phase is included.

## Design, access and lock evidence

- [Preregistered plan](PHASE2_PLAN.md), commit `6afbe520b541e421f6bd1a91ef2aaaffe9476c08`.
- [Prospective access clarification](PART_C_ACCESS_CLARIFICATION.md): isolated ingestion can establish eligibility and populate a vault. Models 2-4 receive approved labels only, while final labels are denied before the global lock.
- [Prefit implementation tests](../reports/tables/part_c/prefit_tests.json), including a complete synthetic run, preceded real fitting.
- [Global-lock and runtime manifest](../reports/tables/part_c/results/run_manifest.json), [configuration accounting](../reports/tables/part_c/results/accounting.csv) and [independent checks](../reports/tables/part_c/results/independent_checks.csv).

The four methods are the idealized all-loan benchmark, approved-only fitting, estimated inverse probability weighting, and fuzzy augmentation. Preprocessing and coefficient fitting use training only. Tuning selects regularization, calibration fits the registered sigmoid, and policy does not choose anything. Original Atlas instead refitted on train plus tune. The benchmark's privileged development labels were isolated until all selected-method development choices were complete.

## Scientific findings

The following hypotheses were registered, not selected after seeing results. Negative Brier differences favor the first method. Sampling intervals use shared month-block draws, averaged over matched selection seeds. Their approximate interpretation is separate from variation between selection seeds.

| hypothesis | scenario | contrast | estimate | sampling_lower | sampling_upper | predicted_direction | direction_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | s1 | M2 minus M1 rejected Brier | 0.000147101 | 0.000118567 | 0.000175326 | positive | True |
| H1 | s2 | M2 minus M1 rejected Brier | 0.000448493 | 0.000401923 | 0.000489755 | positive | True |
| H2 | s1 | M3 minus M2 rejected Brier | -4.36742e-05 | -5.34205e-05 | -3.45543e-05 | negative | True |
| H4 | s1 | M4 minus M2 rejected Brier | 2.93029e-06 | 1.49809e-06 | 4.45715e-06 | negative | False |
| H3 | s2 minus s1 | M3 minus M1 rejected Brier gap | 0.000277914 | 0.000241188 | 0.000307822 | positive | True |

The direction flag reports the point-estimate prediction, not a significance claim. An interval containing zero is inconclusive about direction. An absolute Brier difference below the preregistered practical threshold is small even if its interval excludes zero. No negative or inconclusive result was removed and no setting was changed to make a correction look successful.

### All models, scenarios and evaluation groups

| scenario | model | group | n_min | n_max | auc | gini | ks | brier | brier_selection_sd | predicted | observed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hard | 1 | all | 211405 | 211405 | 0.620451 | 0.240903 | 0.173148 | 0.123407 | 0 | 0.118106 | 0.146964 |
| hard | 1 | approved | 114976 | 114976 | 0.602145 | 0.204289 | 0.148357 | 0.0992326 | 0 | 0.0945066 | 0.112997 |
| hard | 1 | rejected | 96429 | 96429 | 0.579981 | 0.159963 | 0.117896 | 0.152231 | 0 | 0.146245 | 0.187464 |
| hard | 2 | all | 211405 | 211405 | 0.613177 | 0.226353 | 0.165067 | 0.124868 | 0 | 0.104736 | 0.146964 |
| hard | 2 | approved | 114976 | 114976 | 0.599933 | 0.199865 | 0.141972 | 0.0994811 | 0 | 0.090614 | 0.112997 |
| hard | 2 | rejected | 96429 | 96429 | 0.575428 | 0.150856 | 0.11103 | 0.155137 | 0 | 0.121574 | 0.187464 |
| hard | 3 | all | 211405 | 211405 | 0.60897 | 0.21794 | 0.157485 | 0.124701 | 0 | 0.108775 | 0.146964 |
| hard | 3 | approved | 114976 | 114976 | 0.597133 | 0.194265 | 0.141595 | 0.0993068 | 0 | 0.0968886 | 0.112997 |
| hard | 3 | rejected | 96429 | 96429 | 0.57408 | 0.14816 | 0.109728 | 0.15498 | 0 | 0.122947 | 0.187464 |
| hard | 4 | all | 211405 | 211405 | 0.613714 | 0.227428 | 0.166471 | 0.124845 | 0 | 0.104748 | 0.146964 |
| hard | 4 | approved | 114976 | 114976 | 0.600403 | 0.200806 | 0.142328 | 0.0994708 | 0 | 0.0906105 | 0.112997 |
| hard | 4 | rejected | 96429 | 96429 | 0.576125 | 0.15225 | 0.11124 | 0.155099 | 0 | 0.121605 | 0.187464 |
| s1 | 1 | all | 211405 | 211405 | 0.620451 | 0.240903 | 0.173148 | 0.123407 | 0 | 0.118106 | 0.146964 |
| s1 | 1 | approved | 122820 | 123345 | 0.621073 | 0.242146 | 0.173924 | 0.118269 | 0.000476506 | 0.112917 | 0.139669 |
| s1 | 1 | rejected | 88060 | 88585 | 0.616283 | 0.232566 | 0.167811 | 0.130569 | 0.000670213 | 0.12534 | 0.157133 |
| s1 | 2 | all | 211405 | 211405 | 0.619521 | 0.239042 | 0.172809 | 0.123533 | 0.000102577 | 0.116849 | 0.146964 |
| s1 | 2 | approved | 122820 | 123345 | 0.620145 | 0.240291 | 0.174123 | 0.11838 | 0.000489389 | 0.111736 | 0.139669 |
| s1 | 2 | rejected | 88060 | 88585 | 0.615327 | 0.230654 | 0.166975 | 0.130716 | 0.000657416 | 0.123976 | 0.157133 |
| s1 | 3 | all | 211405 | 211405 | 0.619326 | 0.238652 | 0.172405 | 0.123494 | 9.6682e-05 | 0.1176 | 0.146964 |
| s1 | 3 | approved | 122820 | 123345 | 0.619923 | 0.239846 | 0.173874 | 0.118344 | 0.000486045 | 0.112509 | 0.139669 |
| s1 | 3 | rejected | 88060 | 88585 | 0.615165 | 0.23033 | 0.166468 | 0.130672 | 0.000660087 | 0.124696 | 0.157133 |
| s1 | 4 | all | 211405 | 211405 | 0.619481 | 0.238961 | 0.172769 | 0.123535 | 0.000101599 | 0.116838 | 0.146964 |
| s1 | 4 | approved | 122820 | 123345 | 0.620117 | 0.240234 | 0.174086 | 0.118382 | 0.000490087 | 0.111719 | 0.139669 |
| s1 | 4 | rejected | 88060 | 88585 | 0.615269 | 0.230539 | 0.166945 | 0.130719 | 0.000655721 | 0.123975 | 0.157133 |
| s2 | 1 | all | 211405 | 211405 | 0.620451 | 0.240903 | 0.173148 | 0.123407 | 0 | 0.118106 | 0.146964 |
| s2 | 1 | approved | 114583 | 115205 | 0.623971 | 0.247942 | 0.178409 | 0.112952 | 0.000593959 | 0.110152 | 0.13253 |
| s2 | 1 | rejected | 96200 | 96822 | 0.608026 | 0.216052 | 0.156453 | 0.135853 | 0.000716234 | 0.127575 | 0.164148 |
| s2 | 2 | all | 211405 | 211405 | 0.618596 | 0.237193 | 0.170477 | 0.123757 | 0.00012855 | 0.114107 | 0.146964 |
| s2 | 2 | approved | 114583 | 115205 | 0.622268 | 0.244537 | 0.177555 | 0.113219 | 0.000593664 | 0.106328 | 0.13253 |
| s2 | 2 | rejected | 96200 | 96822 | 0.605978 | 0.211956 | 0.15365 | 0.136301 | 0.000758828 | 0.123367 | 0.164148 |
| s2 | 3 | all | 211405 | 211405 | 0.618112 | 0.236224 | 0.169839 | 0.123703 | 0.000129555 | 0.115229 | 0.146964 |
| s2 | 3 | approved | 114583 | 115205 | 0.621702 | 0.243405 | 0.176509 | 0.113176 | 0.0005909 | 0.107566 | 0.13253 |
| s2 | 3 | rejected | 96200 | 96822 | 0.605569 | 0.211138 | 0.152751 | 0.136234 | 0.000765588 | 0.124351 | 0.164148 |
| s2 | 4 | all | 211405 | 211405 | 0.61857 | 0.237141 | 0.170536 | 0.123758 | 0.000128769 | 0.114108 | 0.146964 |
| s2 | 4 | approved | 114583 | 115205 | 0.622253 | 0.244506 | 0.177524 | 0.11322 | 0.000593854 | 0.106322 | 0.13253 |
| s2 | 4 | rejected | 96200 | 96822 | 0.605937 | 0.211874 | 0.15362 | 0.136302 | 0.000757322 | 0.123376 | 0.164148 |

This table shows each method's seed-average metrics and actual subgroup-count range. Full and approved groups are reported alongside simulated-rejected loans. Brier selection SD describes variation across random selections of the same archive. Predicted and observed refer to the canonical final charge-off outcome, not a fixed-horizon default rate. [Full per-seed metrics](../reports/tables/part_c/results/metrics.csv) and [per-seed sampling intervals](../reports/tables/part_c/results/sampling_intervals.csv) retain every registered result.

### Paired probability-error comparisons

| scenario | model_a | model_b | mean | selection_sd | sampling_lower | sampling_upper | interpretation | practical_0_001_change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s1 | 2 | 1 | 0.000147101 | 0.000133098 | 0.000118567 | 0.000175326 | positive difference | False |
| s1 | 3 | 1 | 0.000103426 | 0.000125646 | 7.92026e-05 | 0.000126109 | positive difference | False |
| s1 | 4 | 1 | 0.000150031 | 0.00013252 | 0.000121241 | 0.000178629 | positive difference | False |
| s1 | 3 | 2 | -4.36742e-05 | 2.33997e-05 | -5.34205e-05 | -3.45543e-05 | negative difference | False |
| s1 | 4 | 2 | 2.93029e-06 | 5.77931e-06 | 1.49809e-06 | 4.45715e-06 | positive difference | False |
| s2 | 2 | 1 | 0.000448493 | 0.000182745 | 0.000401923 | 0.000489755 | positive difference | False |
| s2 | 3 | 1 | 0.00038134 | 0.000182189 | 0.000340908 | 0.000414455 | positive difference | False |
| s2 | 4 | 1 | 0.000449322 | 0.000183149 | 0.000402827 | 0.000489945 | positive difference | False |
| s2 | 3 | 2 | -6.71531e-05 | 4.61608e-05 | -7.84008e-05 | -5.6066e-05 | negative difference | False |
| s2 | 4 | 2 | 8.28656e-07 | 9.918e-06 | -1.34752e-07 | 1.77461e-06 | interval includes zero | False |
| hard | 2 | 1 | 0.00290674 | 0 | 0.00265131 | 0.00311965 | positive difference | True |
| hard | 3 | 1 | 0.00274963 | 0 | 0.0025311 | 0.00292947 | positive difference | True |
| hard | 4 | 1 | 0.00286823 | 0 | 0.00261772 | 0.00307602 | positive difference | True |
| hard | 3 | 2 | -0.000157114 | 0 | -0.000213463 | -0.000106012 | negative difference | False |
| hard | 4 | 2 | -3.851e-05 | 0 | -4.9035e-05 | -2.78015e-05 | negative difference | False |

The table separates selection variation from paired sampling intervals. The primary correction contrast is Scenario 1 estimated IPW minus approved-only Brier among simulated-rejected loans. H3 subtracts the two scenario benchmark gaps within the same seed and shared bootstrap replicate before averaging. It is not a pure causal FICO effect because the selected populations differ. [All metric contrasts](../reports/tables/part_c/results/paired_contrasts.csv) and [seed-averaged contrasts](../reports/tables/part_c/results/seed_averaged_contrasts.csv) also cover AUC, Gini, KS and calibration rates.

### Benchmark comparison

The new all-loan benchmark has full-period ROC-AUC 0.62045143 and Brier 0.12340672. The frozen original Atlas reference is ROC-AUC 0.6249 and Brier 0.1231, at its published precision. Differences are expected from the registered T-only fit, quantile-only cuts without monotone pooling, distinct reserved missing categories, C selection and fixed sigmoid calibration. The experiment was not changed to match Atlas. These procedural differences are verified, but no factorial ablation identifies each separate contribution to the metric difference.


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

## Gate C automated closeout

Gate C passes the automated closeout. Independent approval is still required before Part D or any pending visual, notebook or expanded interview work. No real model was refitted and no figure was regenerated during this closeout.

- Full corrected suite: 54 passed, 0 failed. The original failed-test evidence is byte-preserved in [final_tests.json](../reports/tables/part_c/final_tests.json), with the new result separately recorded in [closeout_tests.json](../reports/tables/part_c/closeout_tests.json).
- [Authorized test correction](PART_C_TEST_CORRECTION.md): only the obsolete global PNG assertion changed. All other original assertions remain intact. Six named Phase 1 figures and exactly three authorized Part C figures are required and hash-checked, with a separate maximum of six new Phase 2 figures. Missing, altered, extra and over-budget negative controls pass.
- Frozen checks: 41 fitted configuration packets and the benchmark hash match both locks. All 492 private bootstrap arrays match between runs by checksum. The preregistered plan and experimental source remain unchanged.
- Clean clone: all 12 aggregate tables match byte for byte, with maximum numerical difference 0.0. This completes the prior raw-data repeat without any new fitting.
- Preservation: 191 original Atlas files, both archives and 34 prior evidence files remain byte-identical. All six original Phase 1 figures and the three current Part C figures are unchanged.
- Release verification passes for 111 explicitly allowlisted files. Whitespace checks pass. No statistical tolerance, metric, seed, learned artifact, setting or population changed.

Complete [Gate C evidence](../reports/tables/part_c/validation.json), [frozen verification](../reports/tables/part_c/frozen_verification.json), [figure fingerprints](../reports/tables/part_c/figure_validation.json) and [clean-clone record](../reports/tables/part_c/clean_clone.json) are retained for independent review. The user-supplied preliminary audit also confirmed the raw and calibrated values and seed-averaged contrasts. That review is distinct from the automated checks recorded here.
