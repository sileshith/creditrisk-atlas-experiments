# CreditRisk Atlas interview review

Start with this guide, then the [project overview](../README.md), [model protocols](ATLAS_MODEL_PROTOCOLS.md), [method audit](ATLAS_METHOD_AUDIT.md) and [registered experiment results](PART_C_RESULTS.md). The dashboards are published on Tableau Public: [Portfolio Risk](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/PortfolioRisk), [Archive Overview](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ArchiveOverview) and [Model Validation](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ModelValidation). The [release status](TABLEAU_RELEASE_STATUS.md) records what was tested.

## Executive walkthrough

Credit-risk analysis needs more than a model ranking. We need to know which population a model describes, whether its probabilities agree with outcomes and which repayment outcomes are missing. CreditRisk Atlas studies those questions using historical LendingClub data.

Portfolio Risk describes the resolved development cohort. Archive Overview shows the broader accepted archive and its incomplete outcomes. Model Validation compares the original Atlas benchmark, with ranking, reported calibration bins and historical frozen-threshold screening. These descriptive views are separate from the Phase 2 selective-label experiment.

The experiment hides some known outcomes among already accepted loans. It compares an idealized all-label scorecard, approved-only fitting, estimated inverse probability weighting and fuzzy augmentation. Weighting improved probability error slightly, below the registered practical threshold. Fuzzy augmentation did not support its improvement hypothesis. A deterministic cutoff created a region with no observed approvals that weighting could not recover.

These findings concern a controlled retrospective simulation. They do not establish actual rejected-applicant risk, causal underwriting gains, prevented losses or production readiness. I used AI assistance for implementation, testing, documentation and presentation, as disclosed in the README. I remain responsible for the research choices and interpretation. This is independent work without FICO affiliation.

## Technical walkthrough

### Data preparation and population boundaries

The archive audit hashes the original compressed source files, streams records, identifies recognized non-loan summaries and applies explicit date and numeric parsers. The analytical cohort retains canonical Fully Paid or Charged Off, accepted, 36-month loans issued January 2009 through June 2015. Missing and invalid values are not silently converted into genuine zeros. Feature engineering uses documented validity rules, training-fitted encodings and explicit allowlists.

The broader accepted archive contains 2,260,668 records; the analytical cohort contains 454,535 loans. The held-out period contains 211,405 loans. Rejected applications are a different unit from granted loans. Their record count is not an approval-rate denominator, and their repayment under a granted loan is unobserved. Repeated borrowers cannot be reliably matched across loans.

### Why chronological periods?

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

Information Value (IV) summarizes separation across bins: sum of (non-charge-off share minus charge-off share) times WoE. It is a descriptive, label-dependent measure, not proof of future predictive usefulness, causal relevance or historical availability. Do not claim that a new IV feature-selection experiment was performed. Original Atlas and Phase 2 have different documented binning procedures; the common term scorecard does not make their training protocols identical.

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

The project retains prior scientific reproduction and test evidence. Final dashboard acceptance, privacy, clean-clone and publication checks must be reported with their actual scope and status. The dashboards are publicly available, but do not claim a fresh model-fitting reproduction merely from old evidence. Editorial notebook changes preserve code cells, execution outputs and fitted-model evidence; they do not require refitting.

## Likely interview questions and grounded answers

1. **What problem did you investigate?** How population selection changes the data available to a historical credit-risk model, and whether registered corrections improve probability error in a controlled simulation.
2. **Why not use a random split?** Earlier-to-later origination periods better test temporal transfer. I still qualify feature availability, outcome maturity and the previously evaluated holdout.
3. **Why compare several metrics?** Ranking, probability quality and screening workload are different objectives. A model can rank usefully while systematically underpredicting risk.
4. **How do you explain WoE to a nontechnical reviewer?** It summarizes the relative outcome mix in a training bin, then the logistic model learns how those encoded inputs combine. Sparse-bin handling and fitting scope matter.
5. **What did weighting achieve?** A statistically supported but practically small probability-error improvement in the primary registered scenario. It did not solve genuine reject inference.
6. **What happens without positivity?** There is no observed repayment information in the excluded region. Large or finite estimated weights cannot supply it.
7. **Why are the original benchmark and Phase 2 separate?** They answer different questions, use different fitting and label-access protocols and have ten versus four models. Protocol B also adds information.
8. **What is the most important limitation?** The target is historical accepted, resolved loans. Genuine rejected outcomes, historical as-of features and a mature prospective outcome window are not established.
9. **How did you guard against misleading dashboards?** Explicit population labels, count-weighted rates, frozen thresholds, calibration coverage, separate mathematical-guide tooltips and real native interaction/persistence checks.
10. **What would you do next?** After the interview, separately authorize mature outcome windows, temporal feature validation, borrower grouping and a new untouched evaluation. These remain Phase 3, not claims about the present release.
11. **What was your role and what did AI do?** I specified the question and scope and remain responsible for assumptions and interpretation. AI assisted with conceptual review, implementation, testing, documentation and figures, as disclosed.

## Review order before the interview

Read the executive walkthrough first. Explain the three dashboard populations aloud. Study the period table and protocol allowlists. Practice the metric distinctions using the Scorecard example. Then read the Phase 2 results and limitations, followed by the method audit and reproducibility guide. Finish with the walkthrough deck and the public dashboards linked above.


## FICO interview practice: work through the evidence yourself

These exercises use the frozen Atlas aggregates where identified. The small hypothetical examples are teaching exercises only. No new model was trained and no research metric was recomputed from borrower-level data.

### 1. Explain the project in ninety seconds

I developed a retrospective credit-risk research portfolio using LendingClub data. I began by reconciling what the accepted and rejected archives actually contain, then reconstructed the original eligible resolved-loan cohort. The first study compares ten historical models under two different information protocols. The second tests whether weighting or fuzzy augmentation can help when some known repayment labels are deliberately hidden during development.

The main result is nuanced. Estimated weighting modestly improved probability error in the registered primary scenario, but the gain did not reach the practical threshold. Fuzzy augmentation did not support its improvement hypothesis. The hard selection cutoff illustrated an information problem: where there are no observed approvals, weighting cannot create repayment evidence. I would use these findings to design a stronger validation study, rather than recommend a production change on the current evidence.

### 2. Read the frozen screening panel by hand

Source: original Atlas frozen screening aggregate, Interpretable Scorecard (A). The rows and columns below have distinct denominators.

| Historical screening | Observed charge-off | Observed non-charge-off | Total |
|---|---:|---:|---:|
| Flagged | 5,210 | 15,396 | 20,606 |
| Not flagged | 25,859 | 164,940 | 190,799 |
| Total | 31,069 | 180,336 | 211,405 |

Calculate:

- Flagged share = 20,606 / 211,405 = 9.75%. This measures review workload.
- Recall = 5,210 / 31,069 = 16.77%. This measures observed events captured.
- Precision = 5,210 / 20,606 = 25.28%. This measures the observed event rate among flagged loans.
- Observed prevalence = 31,069 / 211,405 = 14.70%. This is the population event rate.
- Specificity = 164,940 / 180,336 = 91.46%. This measures non-events not flagged.

If an interviewer asks whether the flags saved losses, the answer is that the data only show retrospective classification outcomes. We do not observe how changing lending decisions would affect repayment or revenue. False positives are historical non-charge-offs, not automatically creditworthy applicants under every policy.

Contrast with the frozen Constant Risk Baseline (A): all 211,405 loans are flagged. Recall and flagged share are both 100%, but precision equals prevalence, 14.70%. This is why recall alone cannot establish a useful screen. Comparing at a common review capacity would require an explicitly governed evaluation design, rather than changing the frozen thresholds after seeing the holdout.

### 3. Distinguish score ranking and probability estimation

The original Interpretable Scorecard has ROC-AUC 0.6249, average precision 0.2125 and Brier score 0.1231 on the same historical holdout. AUC is a pairwise ranking measure, with ties counting half. It is not the probability that any individual will charge off. Average precision summarizes the precision-recall curve, not the percentage of correct predictions.

Hypothetical exercise: two loans have observed outcomes 1 and 0. Model X predicts 0.8 and 0.2. Its Brier score is ((0.8 - 1)^2 + (0.2 - 0)^2) / 2 = 0.04. Model Y predicts 0.6 and 0.4. Its Brier score is 0.16. Both rank the event above the non-event, but Model X assigns probabilities closer to these particular outcomes. On a large set, calibration must be checked across comparable risk groups, with support and uncertainty.

Log loss penalizes confident errors particularly strongly. Calibration slope estimates how steep or compressed predictions are relative to observed outcomes, usually by regressing the binary outcome on the logit of the original probability. An ideal slope is 1 under the appropriate calibration model. A mean probability gap and a slope are different quantities. No slope estimate is newly reported here.

### 4. Work through WoE and logistic regression

Hypothetical exercise: suppose a training bin contains 20% of all non-charge-offs and 10% of all charge-offs. Ignoring smoothing for this example, WoE = ln(0.20 / 0.10) = ln(2), approximately 0.693. The model's fitted coefficient determines how that value changes log odds. If the linear predictor is -2, logistic transformation gives about 0.119, or 11.9% predicted event probability. These are illustrative calculations, not Atlas model coefficients.

When building a scorecard, fit bin edges, missing-value treatment, WoE mappings, and coefficients using the authorized training data. Apply those mappings to later data without relearning them from the evaluation labels. Review rare categories, stability, and the uncertainty of any estimated relationship. IV can be useful for exploratory screening, but its dependence on labels makes fitting scope important.

### 5. Trace the selective-label mechanism

Hypothetical exercise: two observed approved loans have estimated approval propensities 0.50 and 0.10. Before any capping or normalization, their inverse-probability weights would be 2 and 10. The second contributes more because similar loans are less often observed. If true approval probability becomes zero in a region, the argument breaks down. There are no labeled approved observations from that region to reweight.

The Atlas experiment distinguishes an observable selection rule, a selection rule with hidden FICO information, and a deterministic hard cutoff. Each method has registered access restrictions. Hidden FICO is excluded from the scorecards and estimated propensity models. The idealized all-label reference is possible only because the simulation begins with known eligible accepted-loan outcomes.

Read the primary contrast as an improvement in mean squared probability error of about 0.000044, with the interval on the improving side of zero. The registered practical criterion was 0.001, far larger than the measured improvement. A statistically detectable gain alone does not establish an operational return.

### 6. Answer a question about temporal leakage

Imagine a loan originated in December 2012, but its final charge-off or repayment outcome is observed much later. A development simulation at January 2013 cannot assume that label is already available. An origination-based split orders loans, but it does not automatically reconstruct the labels known at each historical date.

A future study should compare a chronological retrospective control with a label-availability-aware historical simulation. Define an outcome horizon and its availability rule, fit each model using information available at the simulated decision date, calibrate using a separate mature cohort and assess the same later windows with Brier score as the primary metric. Use log loss, AUC and calibration slope as complementary diagnostics. Match training sample sizes and horizons in sensitivity analyses and use paired resampling that accounts for temporal dependence. This is a proposed Phase 3 design, not a completed experiment.

### 7. Demonstrate practical analytical engineering

If asked to implement a segment rate in SQL, describe the grain before writing the expression: one eligible loan per record, a canonical event indicator and a denominator containing eligible resolved loans. Aggregate counts before dividing. In an already aggregated table, sum events and loan counts separately rather than averaging subgroup percentages.

Illustrative query pattern, not a new executed project query:

```sql
SELECT segment,
       SUM(event_count) AS events,
       SUM(loan_count) AS loans,
       1.0 * SUM(event_count) / NULLIF(SUM(loan_count), 0) AS event_rate
FROM verified_segment_aggregates
GROUP BY segment
```

For model evaluation, describe a pipeline with schema validation, feature allowlists, training-fitted preprocessing, registered tuning, independent calibration, locked policy thresholds and evaluation. Track missingness and temporal changes by vintage, refuse unsupported denominators and log sample counts. Explain how a native dashboard test checks that the selected model, source aggregate, displayed caption and chart values agree.

### 8. Practice the difficult follow-up questions

| Interviewer asks | Grounded response |
|---|---|
| Why not choose the model with the highest AUC? | Model choice depends on feature availability, probability quality, stability, interpretability and operational capacity. Protocol B has more information, so a cross-protocol comparison cannot isolate an algorithm effect. |
| Does a significant interval establish business value? | The interval concerns the registered paired Brier contrast, not profit. The gain remains below the predefined practical threshold. |
| Why use a separate calibration cohort? | It allows probability adjustment without choosing that adjustment from the evaluation outcomes. Calibration performance must still be checked in the later population. |
| Why is reject inference difficult? | The repayment outcome under a loan that was never granted is counterfactual. Our mock experiment can test a controlled mechanism but cannot recover genuine rejected-applicant labels. |
| What would you monitor after deployment? | Data quality, feature drift, score distribution, observed performance when labels mature, calibration, stability, operational workload and applicable governance. These are proposed production responsibilities, not existing deployments. |
| Why not claim fairness from the state map? | Geographic rates are descriptive aggregates with different populations and confounding factors. A properly governed fairness analysis requires a separately defined question, appropriate data and uncertainty assessment. |
| What did you personally validate? | Explain the actual cohort, feature rules, checks and results you can defend. Distinguish AI-assisted implementation from your own interpretation and review. |

### 9. Use the remaining interview preparation time

- First pass: deliver the project summary aloud. Explain the original benchmark and the registered selective-label experiment separately.
- Second pass: work through the confusion matrix, Brier and WoE examples without reading the answers.
- Third pass: practice temporal label availability, selection bias, reproducibility and limitations. Review the original executive and technical decks with their speaker notes.
- Final pass: use accepted Tableau Public views when available. Until then, the scientific evidence and the executed notebooks already provide material for a credible technical discussion.

Do not describe the dashboards as published until verified links exist. Use the interview time to demonstrate understanding rather than narrate the lengthy interface-testing ledger.
