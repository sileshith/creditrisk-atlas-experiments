# CreditRisk Atlas technical walkthrough

This walkthrough explains the design, methods, results and limitations of CreditRisk Atlas. It complements the [project overview](../README.md), [model protocols](ATLAS_MODEL_PROTOCOLS.md), [method audit](ATLAS_METHOD_AUDIT.md) and [registered experiment results](PART_C_RESULTS.md).

The interactive dashboards are published on Tableau Public: [1 of 3: Archive Overview](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ArchiveOverview), [2 of 3: Portfolio Risk](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/PortfolioRisk) and [3 of 3: Model Validation](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ModelValidation). The [release status](TABLEAU_RELEASE_STATUS.md) records what was tested and the known display limitations.

## Executive summary

Credit-risk analysis needs more than a model ranking. It also matters which population a model describes, whether its probabilities agree with outcomes and which repayment outcomes are missing. CreditRisk Atlas studies those questions using historical LendingClub data.

Archive Overview shows the broader accepted archive and its incomplete outcomes. Portfolio Risk describes the resolved development cohort. Model Validation compares the original Atlas benchmark, with ranking, reported calibration bins and historical frozen-threshold screening. These descriptive views are separate from the Phase 2 selective-label experiment.

The experiment hides some known outcomes among already accepted loans. It compares an idealized all-label scorecard, approved-only fitting, estimated inverse probability weighting and fuzzy augmentation. Weighting improved probability error slightly, below the registered practical threshold. Fuzzy augmentation did not support its improvement hypothesis. A deterministic cutoff created a region with no observed approvals that weighting could not recover.

These findings concern a controlled retrospective simulation. They do not establish actual rejected-applicant risk, causal underwriting gains, prevented losses or production readiness. This is independent work without FICO affiliation or endorsement.

## Methods and evidence

### Data preparation and population boundaries

The archive audit hashes the original compressed source files, streams records, identifies recognized non-loan summaries and applies explicit date and numeric parsers. The analytical cohort retains canonical Fully Paid or Charged Off, accepted, 36-month loans issued January 2009 through June 2015. Missing and invalid values are not silently converted into genuine zeros. Feature engineering uses documented validity rules, training-fitted encodings and explicit allowlists.

The broader accepted archive contains 2,260,668 records; the analytical cohort contains 454,535 loans. The held-out period contains 211,405 loans. Rejected applications are a different unit from granted loans. Their record count is not an approval-rate denominator, and their repayment under a granted loan is unobserved. Repeated borrowers cannot be reliably matched across loans.

### Chronological periods

| Role | Origination period | Purpose |
|---|---|---|
| Training | January 2009 to December 2012 | Fit permitted preprocessing and model coefficients |
| Tuning | January to June 2013 | Select registered model settings |
| Calibration | July to December 2013 | Fit probability calibration |
| Policy | January to June 2014 | Apply the specified threshold/diagnostic procedure |
| Evaluation | July 2014 to June 2015 | Evaluate frozen choices |

Earlier-to-later validation avoids mixing origination vintages randomly. It does not prove that every feature or outcome was available at a historical decision date. Loan durations can overlap later periods. The outcome is retrospective charge-off among resolved loans, not default within a fixed prospective horizon. The evaluation period has been examined before, so it is not a new untouched holdout.

The original Atlas final estimators refit on training plus tuning. Phase 2 preprocessing and coefficients use training only, under registered label-access restrictions. This distinction matters when discussing leakage and comparison fairness.

### Logistic regression and scorecards

A logistic model forms a linear predictor, z = intercept + sum of coefficient times encoded feature, then predicts p = 1 / (1 + exp(-z)). A coefficient describes a change in log odds conditional on the model, not a causal effect. Regularization limits coefficient complexity; its setting is selected using the assigned tuning period.

A scorecard uses interpretable bins and combines their encoded contributions through a logistic model. Weight of Evidence (WoE) in this implementation is a smoothed log ratio of a bin's non-charge-off share to its charge-off share. A positive value therefore indicates relatively more non-charge-off observations in that training bin. The logistic coefficient still determines the fitted contribution. Missing bins and smoothing avoid treating absent or sparse observations as certain outcomes.

Information Value (IV) summarizes separation across bins: sum of (non-charge-off share minus charge-off share) times WoE. It is a descriptive, label-dependent measure, not proof of future predictive usefulness, causal relevance or historical availability. No new IV feature-selection experiment was performed. Original Atlas and Phase 2 have different documented binning procedures; the common term scorecard does not make their training protocols identical.

### Feature governance

Protocol A permits 14 engineered borrower-related features. Protocol B permits seven additional FICO, contractual and verification signals. See the [exact allowlists and model registry](ATLAS_MODEL_PROTOCOLS.md). The constant, DTI-only and FICO-only baselines use fewer inputs. Contract and verification signals can reflect lender decisions, so cross-protocol performance differences cannot be attributed solely to algorithm quality. LendingClub grades are historical lender-assigned categories, not the Atlas A/B protocols or proprietary FICO scores.

### Ranking, probabilities and screening answer different questions

| Measure | Interpretation | Important limitation |
|---|---|---|
| ROC-AUC | Ranking of charge-off versus non-charge-off observations; higher is better, chance ranking is 0.5 | Does not measure probability accuracy or classification accuracy |
| Average precision | Summarizes the precision-recall curve; higher is better for comparable populations | Depends on prevalence and the evaluated population |
| Brier score | Mean of (predicted probability minus observed binary outcome) squared; lower is better | Combines several aspects of probability quality; not a calibration slope |
| Calibration | Agreement between predicted probabilities and observed rates | Reported bins may omit support; inspect coverage and bin counts |
| Flagged share | Flagged loans divided by evaluated loans | Historical screening workload, not an actual rejection rate |
| Recall | Flagged charge-offs divided by all observed charge-offs | Captured outcomes, not prevented losses |
| Precision | Charge-offs among flagged loans divided by flagged loans | Conditional rate, not causal effectiveness |

A lower screening threshold usually flags more loans, increasing workload and often recall while changing precision. The dashboard preserves frozen thresholds; it is not a threshold optimization tool. Undefined ratios remain unavailable rather than being presented as zero.

The original Interpretable Scorecard flags 20,606 loans, with 5,210 charge-offs among them. Its displayed flagged share is 9.75%, recall 16.77% and precision 25.28%. Its full-cohort predicted mean is 12.04% versus 14.70% observed, approximately 2.66 percentage points of underprediction using unrounded source values. That gap is not a slope. Its calibration bins cover 211,376 of 211,405 loans; 29 omitted loans are disclosed, and their missing bin membership is not inferred.

### Selective labels and rejected-applicant outcomes

When a lender grants a loan, repayment may later be observed. For an actual rejected application, repayment under that loan is counterfactual. Training only on accepted loans can therefore produce a model of a selected population.

Phase 2 simulates selection among eligible accepted loans whose outcomes are known to the evaluator. Outcomes hidden from selected-model development are revealed only after choices are locked. The all-label scorecard is an idealized reference unavailable for genuine rejected applicants.

Estimated inverse probability weighting gives observed approvals greater weight when their estimated probability of approval is small. It requires adequate support and a useful selection model. Hidden selection drivers, misspecification and weight capping can leave bias. The deterministic cutoff violates positivity in part of the population: no finite weight can create observations where no approvals exist.

Fuzzy augmentation creates fractional outcome copies from the approved-only model's predictions. Those fractional labels add no independent repayment information. With fixed maps and matching regularization, the construction can preserve a stationary solution. The registered implementation and actual comparisons, rather than that conceptual argument alone, determine the reported result.

### What the verified findings establish

The primary estimated-IPW Brier contrast versus approved-only fitting is -0.00004367, with a paired 95% interval from -0.00005342 to -0.00003455. Its direction supports a small improvement under the registered evaluation procedure, but it is far short of the practical threshold of 0.001. Fuzzy's primary contrast is 0.00000293, a slight worsening. These are frozen experimental findings, not a revised analysis.

Month-block bootstrap intervals describe paired evaluation-sampling uncertainty. Variation across selection seeds describes another source of variability. Neither covers every training choice, future economic regime or causal business effect. The full [results](PART_C_RESULTS.md) retain exploratory-comparison and multiplicity qualifications.

### Implementation validation and reproducibility

File hashes identify preserved artifacts. Independent source arithmetic checks verify displayed calculations. Native runtime tests verify that selectors, captions, charts and exports refer to the same model. A screenshot, worksheet API response and saved checkpoint can describe different contexts, so conflicts must be preserved and reconciled rather than hidden.

The historical runtime discrepancy remains documented with its root cause undetermined. Subsequent bounded checks demonstrated current reconciliation without altering frozen numbers. This is an implementation lesson, not a claim that every earlier discrepancy was caused by caching or a stale session.

The project retains its scientific reproduction and test evidence. The dashboards are publicly available, and the release status states the scope of each check. The dashboard release did not include a fresh model-fitting reproduction. Editorial notebook changes preserve code cells, execution outputs and fitted-model evidence, so no refitting was required.

## Worked examples

These examples use the frozen Atlas aggregates where identified. The small hypothetical cases are illustrative only. No new model was trained and no research metric was recomputed from borrower-level data.

### Reading the frozen screening panel

Source: original Atlas frozen screening aggregate, Interpretable Scorecard (A). The rows and columns below have distinct denominators.

| Historical screening | Observed charge-off | Observed non-charge-off | Total |
|---|---:|---:|---:|
| Flagged | 5,210 | 15,396 | 20,606 |
| Not flagged | 25,859 | 164,940 | 190,799 |
| Total | 31,069 | 180,336 | 211,405 |

The displayed measures follow directly from these counts:

- Flagged share = 20,606 / 211,405 = 9.75%. This measures review workload.
- Recall = 5,210 / 31,069 = 16.77%. This measures observed events captured.
- Precision = 5,210 / 20,606 = 25.28%. This measures the observed event rate among flagged loans.
- Observed prevalence = 31,069 / 211,405 = 14.70%. This is the population event rate.
- Specificity = 164,940 / 180,336 = 91.46%. This measures non-events not flagged.

These figures describe retrospective classification outcomes, not avoided losses. The data do not show how changing lending decisions would affect repayment or revenue. False positives are historical non-charge-offs, not automatically creditworthy applicants under every policy.

For contrast, the frozen Constant Risk Baseline (A) is instructive. All 211,405 loans are flagged. Recall and flagged share are both 100%, but precision equals prevalence, 14.70%. This is why recall alone cannot establish a useful screen. Comparing at a common review capacity would require an explicitly governed evaluation design, rather than changing the frozen thresholds after seeing the holdout.

### Score ranking and probability estimation

The original Interpretable Scorecard has ROC-AUC 0.6249, average precision 0.2125 and Brier score 0.1231 on the same historical holdout. AUC is a pairwise ranking measure, with ties counting half. It is not the probability that any individual will charge off. Average precision summarizes the precision-recall curve, not the percentage of correct predictions.

Hypothetical example: two loans have observed outcomes 1 and 0. Model X predicts 0.8 and 0.2. Its Brier score is ((0.8 - 1)^2 + (0.2 - 0)^2) / 2 = 0.04. Model Y predicts 0.6 and 0.4. Its Brier score is 0.16. Both rank the event above the non-event, but Model X assigns probabilities closer to these particular outcomes. On a large set, calibration must be checked across comparable risk groups, with support and uncertainty.

Log loss penalizes confident errors particularly strongly. Calibration slope estimates how steep or compressed predictions are relative to observed outcomes, usually by regressing the binary outcome on the logit of the original probability. An ideal slope is 1 under the appropriate calibration model. A mean probability gap and a slope are different quantities. No slope estimate is newly reported here.

### WoE and logistic regression

Hypothetical example: suppose a training bin contains 20% of all non-charge-offs and 10% of all charge-offs. Ignoring smoothing for this example, WoE = ln(0.20 / 0.10) = ln(2), approximately 0.693. The model's fitted coefficient determines how that value changes log odds. If the linear predictor is -2, logistic transformation gives about 0.119, or 11.9% predicted event probability. These are illustrative calculations, not Atlas model coefficients.

In sound scorecard development, bin edges, missing-value treatment, WoE mappings and coefficients are fitted on the authorized training data. Those mappings are applied to later data without relearning them from evaluation labels. Rare categories, stability and the uncertainty of estimated relationships also need review. IV can be useful for exploratory screening, but its dependence on labels makes fitting scope important.

### The selective-label mechanism

Hypothetical example: two observed approved loans have estimated approval propensities 0.50 and 0.10. Before any capping or normalization, their inverse-probability weights would be 2 and 10. The second contributes more because similar loans are less often observed. If true approval probability becomes zero in a region, the argument breaks down. There are no labeled approved observations from that region to reweight.

The Atlas experiment distinguishes an observable selection rule, a selection rule with hidden FICO information, and a deterministic hard cutoff. Each method has registered access restrictions. Hidden FICO is excluded from the scorecards and estimated propensity models. The idealized all-label reference is possible only because the simulation begins with known eligible accepted-loan outcomes.

The primary contrast is an improvement in mean squared probability error of about 0.000044, with the interval on the improving side of zero. The registered practical criterion was 0.001, far larger than the measured improvement. A statistically detectable gain alone does not establish an operational return.

### Temporal label availability

Consider a loan originated in December 2012 whose final charge-off or repayment outcome is observed much later. A development simulation at January 2013 cannot assume that label is already available. An origination-based split orders loans, but it does not automatically reconstruct the labels known at each historical date.

A future study should compare a chronological retrospective control with a label-availability-aware historical simulation. Define an outcome horizon and its availability rule, fit each model using information available at the simulated decision date, calibrate using a separate mature cohort and assess the same later windows with Brier score as the primary metric. Use log loss, AUC and calibration slope as complementary diagnostics. Match training sample sizes and horizons in sensitivity analyses and use paired resampling that accounts for temporal dependence. This is a proposed Phase 3 design, not a completed experiment.

### Aggregation and evaluation pipelines

A segment rate depends on a clear grain: one eligible loan per record, a canonical event indicator and a denominator of eligible resolved loans. Counts are aggregated before dividing. In an already aggregated table, events and loan counts are summed separately rather than averaging subgroup percentages.

Illustrative query pattern, not a new executed project query:

```sql
SELECT segment,
       SUM(event_count) AS events,
       SUM(loan_count) AS loans,
       1.0 * SUM(event_count) / NULLIF(SUM(loan_count), 0) AS event_rate
FROM verified_segment_aggregates
GROUP BY segment
```

A sound evaluation pipeline combines schema validation, feature allowlists, training-fitted preprocessing, registered tuning, independent calibration, locked policy thresholds and evaluation. It tracks missingness and temporal changes by vintage, refuses unsupported denominators and logs sample counts. Native dashboard tests check that the selected model, source aggregate, displayed caption and chart values agree.

## Interpretation and limitations

- **Model choice:** ranking alone does not determine suitability. Feature availability, probability quality, stability, interpretability and operational capacity also matter. Protocol B uses more information, so a cross-protocol comparison cannot isolate an algorithm effect.
- **Statistical and practical importance:** the primary interval concerns the registered paired Brier contrast, not profit. The gain remains below the predefined practical threshold.
- **Separate calibration period:** probabilities are adjusted without using evaluation outcomes. Calibration must still be checked in the later population.
- **Reject inference:** repayment under a loan that was never granted is counterfactual. The simulation tests a controlled mechanism and cannot recover genuine rejected-applicant labels.
- **Target population:** the outcome is historical charge-off among accepted, resolved loans. Genuine rejected outcomes, historical as-of features and a mature prospective outcome window are not established.
- **Geography:** state rates are descriptive aggregates with different populations and confounding factors. A fairness analysis would require a separately defined question, appropriate data and uncertainty assessment.
- **Deployment:** nothing here is deployed. Production use would require monitoring of data quality, feature drift, score distribution, matured performance, calibration, stability and workload, with applicable governance.

Mature outcome windows, temporal feature validation, borrower grouping and a new untouched evaluation remain deferred Phase 3 research. They are not claims about the present release.

## Authorship and AI assistance

Sileshi T. Hirpa specified the research question and scope and remains responsible for assumptions and interpretation. AI assisted with conceptual review, implementation, testing, documentation and figures, as disclosed in the [README](../README.md#ai-assistance-and-independent-research-status).

## Suggested reading order

1. The executive summary above and the three public dashboards.
2. The period table and [protocol allowlists](ATLAS_MODEL_PROTOCOLS.md).
3. The [registered results](PART_C_RESULTS.md) and their limitations.
4. The [method audit](ATLAS_METHOD_AUDIT.md) and [reproduction guide](REPRODUCIBILITY.md).
5. The [executive](../reports/Executive_Walkthrough_Release_Edition.pptx) and [technical](../reports/CreditRisk_Atlas_Technical_Walkthrough_Release_Edition.pptx) walkthrough decks.
