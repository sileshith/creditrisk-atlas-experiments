# CreditRisk Atlas: a beginner's research guide

The question is whether selective training labels damage a credit-risk scorecard and whether registered corrections help. The answer here is narrow: estimated weighting improved the primary probability-error metric slightly, while fuzzy augmentation did not support its registered improvement hypothesis. These are simulations inside loans that a platform had already accepted.

A feature is an input such as recorded DTI. A label is the observed final charge-off outcome. A scorecard maps features to a probability. A propensity describes selection, not repayment. Calibration describes agreement between probability levels and observed frequencies. Positivity means that target cases retain some chance of selection. Drift means that populations change over time. These terms refer to different parts of the workflow.

Every teaching example below is explicitly made up. It is separate from real experimental records. Detailed settings remain in the [frozen plan](PHASE2_PLAN.md), with feature provenance and historical gaps in the [Atlas audit](ATLAS_METHOD_AUDIT.md).

## Ingestion and cleaning

**What and why:** The pipeline hashes the compressed archives, streams all records and removes recognized non-loan summaries. Dates and numbers use explicit parsers. Eligibility retains only the verified date, duration and canonical status rules.

**Assumption:** The supplied archives and their field encodings represent the intended historical source.

**Made-up teaching example:** A made-up negative DTI is marked invalid rather than silently treated as a positive burden.

**Limitation:** A matching hash proves file identity, not that a recorded feature was available at a past decision date.

## Missingness and extreme values

**What and why:** Missing and invalid values remain separate in descriptive tables. Scorecards use separate numeric missing bins and categorical MISSING groups. The separate propensity model learns training medians, missing flags, scales and category grouping. Positive extremes remain unless a registered row-local validity rule excludes the value.

**Assumption:** Training encodings remain meaningful later.

**Made-up teaching example:** For made-up training values [10, 20, missing], median imputation gives 15. Adding a future 1,000 must not change that fitted median.

**Limitation:** Imputation is not recovery of the unknown value. Employment below one year encodes zero duration, not proof of no employment.

## EDA and population composition

**What and why:** The bridge compares all accepted loans, date-window accepted loans, the Atlas cohort and date-window rejected applications. DTI is the main descriptive comparison. Employment is a coding warning. Geography is only a broad coverage check.

**Assumption:** Nominally matched fields have enough common meaning to warrant a qualified descriptive comparison.

**Made-up teaching example:** If a made-up valid-bin count is 20 of 100 valid records, the share is 20%, even if additional records are missing. Report both denominators.

**Limitation:** Dates are different events, rejected records have no loan term, and record totals are not approval rates. Distribution differences are not causal or repayment findings.

## Chronological splitting

**What and why:** Training fits maps and coefficients, tuning selects regularization, calibration fits a sigmoid, policy supplies locked diagnostics, and evaluation measures frozen predictions. Part C does not refit on train plus tune, unlike original Atlas.

**Assumption:** Earlier-to-later evaluation is relevant to temporal transfer.

**Made-up teaching example:** A made-up model trained on an earlier year is evaluated on a later year rather than mixing vintages randomly.

**Limitation:** This is retrospective out-of-time validation. Feature timing, outcome maturity and borrower isolation are not fully verified. The final period was previously evaluated.

## Leakage prevention

**What and why:** Isolated ingestion may read status for eligibility and a private vault. Selected-model development receives approved outcomes only. Hidden rejected labels and final labels before lock are unavailable through its development views. Actual-implementation synthetic tests perturb labels and future features, including positive controls.

**Assumption:** All relevant development operations follow the tested interfaces.

**Made-up teaching example:** Change made-up hidden outcomes while holding approved data fixed. Selected-model bins, parameters and choices must stay unchanged.

**Limitation:** Tests cover the implemented operations and fixtures, not every possible historical leakage route or malicious bypass.

## Selective labels and mock rejection

**What and why:** Real rejected applications have no repayment labels. The experiment hides some eligible accepted-loan labels, develops models, locks choices, and then reveals those labels for evaluation.

**Assumption:** A controlled simulation is useful for testing specified mechanisms.

**Made-up teaching example:** Hide a made-up loan outcome during fitting and reveal it only after the model is fixed.

**Limitation:** Simulated rejection is not actual lending rejection. Lakkaraju et al. provide the selective-labels motivation, not evidence that this simulation represents real rejected applicants.

## Weight of Evidence

**What and why:** WoE turns training bins into smoothed log ratios of non-charge-off and charge-off shares. Part C uses training quantile cuts, training category grouping, reserved missing/other groups, and neutral values for empty fitted bins.

**Assumption:** Binned relationships learned in permitted training observations transfer adequately.

**Made-up teaching example:** With made-up good and bad totals of 100 each, a bin with 20 good and 10 bad has unsmoothed WoE log(2). Production adds smoothing and reserved groups.

**Limitation:** Binning loses information. Supervised maps can shift under selection. Quantile-only cuts differ from original Atlas monotone pooling.

## Logistic regression and the four scorecards

**What and why:** A logistic model adds weighted WoE values to an intercept and maps the result through a sigmoid. The benchmark uses all eligible training labels. Approved-only uses approved labels. IPW weights approved labels. Fuzzy adds fractional copies using approved-only predictions and frozen maps.

**Assumption:** The registered scorecard family is a useful common comparison.

**Made-up teaching example:** A made-up logit of zero gives probability one half. A predicted probability is not an observed outcome.

**Limitation:** The benchmark has privileged label access unavailable for real rejects. None of these fitted models is a causal decision rule.

## Hidden FICO and selection rules

**What and why:** Two smooth mechanisms use fixed observable-rule weights, with hidden standardized FICO additionally affecting the second. Training-only normalizers and intercepts freeze for later periods. The hard rule uses a training risk-index cutoff. FICO is absent from both scorecards and estimated propensities.

**Assumption:** The chosen simulations illuminate the specified information restrictions.

**Made-up teaching example:** Holding observable risk fixed, a higher made-up hidden FICO value increases simulated approval probability.

**Limitation:** The formulas were chosen by judgment before fitting. They do not estimate real LendingClub approval policy.

## Propensity scores and inverse probability weighting

**What and why:** A training-only logistic propensity predicts mock approval from permitted features and approval indicators. Approved observations receive capped inverse estimated probabilities, normalized for fitting. This differs from using the known simulator probabilities.

**Assumption:** Selection is sufficiently captured by permitted features, with adequate support and a usable propensity estimate.

**Made-up teaching example:** For made-up propensities 0.8 and 0.2, raw inverse weights are 1.25 and 5. A rarely selected case represents more target cases.

**Limitation:** Misspecification, unobserved FICO and clipping can leave bias. Estimated weighting does not guarantee recovery of a coarsened scorecard benchmark.

## Positivity and effective sample size

**What and why:** Smooth selection retains positive probability. The hard cutoff has a region with none. ESS = (sum weights)^2 / sum squared weights describes concentration in the weighted sample.

**Assumption:** Observed approvals cover the target feature territory.

**Made-up teaching example:** For made-up weights [1, 3], ESS is 1.6 rather than two independent equal-weight observations.

**Limitation:** Finite estimated weights cannot create approved observations where true probability is zero. ESS is a diagnostic, not a proof of unbiasedness.

## Fuzzy augmentation

**What and why:** Each mock-rejected training case becomes a good and a bad copy weighted by Model 2 raw probabilities. Maps remain frozen. Tuning and calibration use approved labels only.

**Assumption:** Predicted fractional outcomes provide a useful estimator construction.

**Made-up teaching example:** A made-up probability q=0.2 gives bad weight 0.2 and good weight 0.8. With matching regularization, fixed maps and unclipped q, the added likelihood gradient p-q is zero at Model 2.

**Limitation:** Fractional labels add no independent observed repayment information. Different registered regularization choices, clipping or numerical optimization explain deviations from that stationary solution.

## Discrimination, Brier and calibration

**What and why:** ROC-AUC measures pairwise ranking, with half credit for ties. Gini = 2*AUC-1. KS is the largest separation of outcome score distributions. Brier is mean squared probability error. A calibration-period sigmoid adjusts probability levels without final-label access.

**Assumption:** The recorded outcome and evaluation population match the intended predictive comparison.

**Made-up teaching example:** For made-up outcomes [0,1] and predictions [0.2,0.7], Brier is 0.065. Made-up bad scores [0.8,0.6] and good scores [0.6,0.2] give AUC 0.875, Gini 0.75 and KS 0.5 after half-credit for ties. Ten cases with mean predicted 10% but two charge-offs have observed 20%, even if ranking is useful.

**Limitation:** Good ranking does not ensure good calibration. The target is retrospective canonical final charge-off among resolved loans, not default within twelve months.

## Paired bootstrap intervals

**What and why:** The registered issue-month block draws are shared across methods, groups and scenarios. Contrasts form within draw and seed before averaging. H3 retains scenario and seed pairing. Selection-seed variability is reported separately.

**Assumption:** Observed month blocks provide a useful limited sampling frame.

**Made-up teaching example:** Made-up paired losses [0.10,0.12] and [0.09,0.10] give differences [-0.01,-0.02], not all cross-combinations.

**Limitation:** Fixed-model evaluation resampling does not cover all training uncertainty or future macroeconomic regimes. Hard-case repeated accounting is not independent selection variation.

## Statistical versus practical significance

**What and why:** A paired interval excluding zero supports direction under the registered resampling procedure. The practical Brier threshold was fixed before fitting. Secondary intervals are exploratory without familywise correction.

**Assumption:** The judgment-based practical threshold is a useful reporting standard, not a universal business cutoff.

**Made-up teaching example:** A tiny made-up improvement can be precisely estimated but too small to matter operationally.

**Limitation:** Statistical evidence does not establish business savings, causal effects or production readiness.

## What the registered hypotheses found

H1 predicted approved-only loss above the benchmark and had that direction in both smooth scenarios. H2's primary weighting contrast was <!-- E:EXPLAIN_h2 -->-0.00004367<!-- /E -->, below zero but much smaller than the practical threshold <!-- E:EXPLAIN_practical -->0.001<!-- /E -->. H3's hidden-versus-observable residual benchmark-gap contrast was <!-- E:EXPLAIN_h3 -->0.00027791<!-- /E -->. It is predictive, not a pure causal FICO effect. H4's fuzzy contrast was <!-- E:EXPLAIN_h4 -->0.00000293<!-- /E -->, contrary to its improvement prediction. No method was retuned to change those findings.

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
