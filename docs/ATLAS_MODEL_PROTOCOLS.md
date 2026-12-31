# Original Atlas model protocols

This document describes the original Atlas benchmark displayed in Model Validation. It changes no model, probability, threshold, outcome or historical conclusion. The detailed [Atlas Method Audit](ATLAS_METHOD_AUDIT.md) remains the methodological reference.

## What information is permitted?

Protocol A permits 14 engineered conservative borrower-related features, verified from `src/creditrisk/features.py: A_NUM, A_CAT, feature_names, matrix` in the preserved original Atlas source.

| Protocol A feature |
|---|
| log_income |
| dti |
| emp_years |
| credit_age_months |
| delinq_2yrs |
| inq_last_6mths |
| open_acc |
| pub_rec |
| log_revol_bal |
| revol_util |
| total_acc |
| open_to_total_ratio |
| home_ownership |
| purpose |

Protocol B permits all Protocol A features plus these 7 additions, for 21 features total. The exact implementation name for the monthly installment burden is `installment_to_monthly_income`.

| Additional Protocol B feature |
|---|
| fico_mid |
| interest_rate |
| log_loan_amount |
| loan_to_income |
| installment_to_monthly_income |
| grade |
| verification_status |

The FICO midpoint is the mean of the recorded low and high bounds, with domain checks. Income and loan balances use the original log1p transformations; burden ratios use positive income denominators. These are implemented transformations, not proof of historical as-of availability. The raw-field registry corroborates the role of the contract, FICO, grade and verification fields.

## Which models use those features?

The model identifiers and families are verified from `src/creditrisk/models.py: make_model, train` and agree one-to-one with the frozen aggregate metrics. Feature counts describe permitted engineered inputs, not the number of one-hot columns or WoE bins. Individual baselines use fewer predictors than their protocol permits.

| Original identifier | Display name | Actual predictor scope |
|---|---|---|
| A_constant | Constant Risk Baseline (A) | prior baseline, no feature relationship learned |
| A_dti_rule | DTI-Only Model (A) | dti only |
| A_logistic | Logistic Regression (A) | A full feature allowlist |
| A_scorecard | Interpretable Scorecard (A) | A full feature allowlist |
| A_forest | Random Forest (A) | A full feature allowlist |
| A_boosting | Gradient Boosting (A) | A full feature allowlist |
| B_fico_rule | FICO-Only Model (B) | fico_mid only |
| B_logistic | Logistic Regression (B) | B full feature allowlist |
| B_scorecard | Enhanced Scorecard (B) | B full feature allowlist |
| B_boosting | Enhanced Gradient Boosting (B) | B full feature allowlist |

The constant baseline learns an outcome prior. The DTI-only and FICO-only models are logistic baselines using their named single predictor after the original preprocessing, not undocumented hand-written cutoffs. Protocol B scorecard and boosting names describe the added feature set, not a guarantee of superior performance.

## How should comparisons be interpreted?

Protocol B has access to additional information, including potentially policy-dependent contractual and verification signals. Better observed ranking performance cannot be attributed exclusively to a better algorithm. Historical feature availability and timing limitations remain documented.

These original models estimate retrospective charge-off risk among historical accepted, resolved loans. They are not proprietary FICO scoring models, models for all applicants or validated production underwriting systems. LendingClub loan grades A through G are historical lender-assigned grades. They are unrelated to the Protocol A and Protocol B prefixes.

The original Atlas final estimators refit on training plus tuning after model selection. Calibration is fitted on the calibration period; calibration choice and historical screening threshold use the policy period. The later evaluation was already examined. In the separate Phase 2 selective-label experiment, the four registered WoE scorecards use training-only preprocessing and their preregistered population restrictions. The original ten-model benchmark is not that four-scorecard experiment.

## Read the metrics correctly

ROC-AUC measures ranking: higher is better; chance ranking is 0.5. Average precision summarizes the precision-recall curve and depends on prevalence; higher is better when populations are comparable. Neither is classification accuracy. Brier score is mean squared probability error: lower is better. Calibration compares predicted probability with observed charge-off rates; points above the identity line indicate underprediction for that reported bin. Reported bins can omit support and must not replace the full-cohort prevalence.

Historical screening precision is charge-offs among flagged loans divided by flagged loans. Recall is flagged charge-offs divided by all observed charge-offs. A frozen threshold trades screening workload against captured charge-offs. It demonstrates neither actual credit denials, prevented losses nor causal business savings.

## Limitations retained

Exact historical feature snapshots and outcome availability are not fully verified. Loan durations can extend into later chronological periods. Borrowers cannot be reliably linked across loans. Resolved retrospective status is not a fixed-horizon default definition. The holdout has previously been evaluated. Accepted-loan observations and simulated selective labels do not establish genuine rejected-applicant outcomes. Source-use qualifications and the existing AI-assistance disclosure remain unchanged.
