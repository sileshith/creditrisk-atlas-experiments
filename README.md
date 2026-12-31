# CreditRisk Atlas

**How do population selection and model information affect historical credit-risk analysis?** CreditRisk Atlas combines a descriptive LendingClub archive, an audited ten-model benchmark and a registered experiment on selective labels. It asks what the observed data can support, then tests the limits of those conclusions.

Independent research by Sileshi T. Hirpa, extending [the original CreditRisk Atlas](https://github.com/sileshith/credit-risk-atlas). No FICO affiliation or endorsement is implied.

Like a geographical atlas, CreditRisk Atlas maps the landscape of credit risk through borrower populations, eligibility boundaries, risk segments, temporal changes and uncertainty in lending decisions.

## Start here

- **For a hiring manager:** open the [interactive dashboards](#three-native-tableau-dashboards), then read the [executive summary](reports/Phase_2_Summary.pdf) and [editable executive walkthrough](reports/Executive_Walkthrough_Release_Edition.pptx).
- **For a model reviewer:** begin with the [population bridge](docs/PART_B_COHORT_BRIDGE.md), [feature protocols](docs/ATLAS_MODEL_PROTOCOLS.md) and [registered results](docs/PART_C_RESULTS.md).
- **For reproduction:** follow the [reproduction guide](docs/REPRODUCIBILITY.md) and the executed notebooks. The [technical walkthrough](docs/INTERVIEW_REVIEW.md) connects the implementation to credit-risk modeling decisions.

The original Atlas examines ranking, probability quality and historical screening on accepted loans. The Experiments extension first reconciles the archives and then studies selective labels using controlled mock approval rules. Together they demonstrate population definition, data-quality checks, chronological model development, feature governance, evaluation and qualified business interpretation. They answer related but distinct research questions.

## Key results

- **Ranking:** on <!-- E:README_dash_holdout_loans_key -->211,405<!-- /E --> later loans, an interpretable scorecard reached ROC-AUC <!-- E:README_dash_scorecard_auc_key -->0.6249<!-- /E -->. Gradient boosting on the same features reached <!-- E:README_dash_boosting_a_auc -->0.6358<!-- /E -->, a modest gain.
- **Calibration:** the scorecard predicted an average charge-off probability of <!-- E:README_dash_scorecard_mean_predicted_key -->12.04%<!-- /E --> against <!-- E:README_dash_holdout_rate_key -->14.70%<!-- /E --> observed. Useful ranking did not guarantee accurate probabilities.
- **Selective labels:** inverse probability weighting improved probability error slightly, below the threshold set in advance. Fuzzy augmentation did not produce the improvement predicted for it. Neither method can supply outcomes where no loans were approved.

## Three native Tableau dashboards

The dashboards are published on Tableau Public and need no account. They are numbered in reading order: first what the archive contains, then where historical risk differs, then how well the models perform on later loans. Select a title or image to open the interactive version. The images are native exports of the published workbook. The [release status](docs/TABLEAU_RELEASE_STATUS.md) lists what was tested and the known display limitations. The professional uses below describe transferable practice. No financial institution has deployed this work.

### [One of three: Archive Overview](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ArchiveOverview)

[![Historical archive activity, principal and outcome completeness](reports/tableau/archive_overview.png)](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ArchiveOverview)

- **Question:** what does the accepted-loan archive contain, and how complete are its outcomes?
- **Coverage:** <!-- E:README_dash_archive_records -->2,260,668<!-- /E --> accepted loans issued <!-- E:README_dash_archive_first_year -->2007<!-- /E --> through <!-- E:README_dash_archive_last_year -->2018<!-- /E -->, covering both loan terms and all statuses.
- **Metrics:** records, listed principal, committed funding and the unresolved or other share, which is the fraction of loans whose status is not the standard Fully Paid or Charged Off. It includes a small group with legacy credit-policy statuses.
- **Findings:** the archive lists $<!-- E:README_dash_archive_principal_billion -->34.02<!-- /E --> billion of principal, and <!-- E:README_dash_archive_unresolved -->40.49%<!-- /E --> of loans are unresolved or other. That share is <!-- E:README_dash_archive_unresolved_36 -->36.59%<!-- /E --> for the shorter term and <!-- E:README_dash_archive_unresolved_60 -->50.14%<!-- /E --> for the longer term, and it is highest in the newest vintages.
- **Controls:** year range, loan term, activity measure and amount type. The amount histogram always shows the full archive.
- **Useful to:** data quality analysts, credit researchers, model developers and data governance teams who must define eligibility before modeling.
- **Limitations:** an unresolved loan is not a successful repayment. Counting it as one would understate risk, most of all in recent vintages. The archive's observation date is unverified, and term differences also reflect maturity and year mix.

### [Two of three: Portfolio Risk](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/PortfolioRisk)

[![Historical development-cohort geography, grade and income-purpose risk](reports/tableau/portfolio_risk.png)](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/PortfolioRisk)

- **Question:** where do historical charge-off rates differ across a loan portfolio?
- **Coverage:** <!-- E:README_dash_portfolio_loans -->243,130<!-- /E --> accepted, resolved, 36-month loans issued January 2009 through June 2014. This development period excludes the final evaluation loans.
- **Metrics:** loan count, charge-offs, originated principal and the charge-off rate, which is charge-offs divided by resolved loans in the same segment.
- **Findings:** <!-- E:README_dash_portfolio_chargeoffs -->30,731<!-- /E --> loans charged off, a rate of <!-- E:README_dash_portfolio_rate -->12.64%<!-- /E --> on $<!-- E:README_dash_portfolio_principal_billion -->2.96<!-- /E --> billion of originated principal. Rates rise from <!-- E:README_dash_grade_a_rate -->5.61%<!-- /E --> in LendingClub grade A to <!-- E:README_dash_grade_g_rate -->29.37%<!-- /E --> in grade G, which has only <!-- E:README_dash_grade_g_loans -->126<!-- /E --> loans. Small-business loans in the lowest income band reached <!-- E:README_dash_small_business_lower_income_rate -->23.21%<!-- /E -->.
- **Controls:** map view, state selection, loan purpose, income band and five segment views. Purpose and income filter only their own table, so the headline figures stay fixed.
- **Useful to:** credit-risk analysts, portfolio monitoring teams, lending analysts and risk strategists who review composition, geographic concentration, segment risk and changes by origination month.
- **Limitations:** differences are descriptive associations, not causes. Originated principal is not outstanding exposure or realized loss. Gray or blank cells mean unavailable, not zero.

### [Three of three: Model Validation](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ModelValidation)

[![Original Atlas benchmark, calibration and frozen-threshold screening](reports/tableau/model_validation.png)](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ModelValidation)

- **Question:** how do ten benchmark models compare in ranking, probability quality and screening at a fixed threshold?
- **Coverage:** <!-- E:README_dash_holdout_loans -->211,405<!-- /E --> resolved, 36-month loans issued July 2014 through June 2015, with <!-- E:README_dash_holdout_rate -->14.70%<!-- /E --> observed charge-offs.
- **Metrics:** ROC-AUC and average precision measure ranking. Brier score and calibration measure probability quality. The confusion matrix gives flagged share, recall and precision at a threshold frozen before evaluation.
- **Findings:** the interpretable scorecard has ROC-AUC <!-- E:README_dash_scorecard_auc -->0.6249<!-- /E -->, average precision <!-- E:README_dash_scorecard_ap -->0.2125<!-- /E --> and Brier score <!-- E:README_dash_scorecard_brier -->0.1231<!-- /E -->. It predicts <!-- E:README_dash_scorecard_mean_predicted -->12.04%<!-- /E --> on average, below the observed rate. It flags <!-- E:README_dash_scorecard_flagged_share -->9.75%<!-- /E --> of loans and captures <!-- E:README_dash_scorecard_recall -->16.77%<!-- /E --> of charge-offs with <!-- E:README_dash_scorecard_precision -->25.28%<!-- /E --> precision. The best ROC-AUC, <!-- E:README_dash_boosting_b_auc -->0.6763<!-- /E -->, comes from boosting with added FICO, contract and lender signals.
- **Controls:** a model menu, or a click on any benchmark bar, updates every chart.
- **Useful to:** analytic scientists, scorecard developers, model validators and risk strategists who weigh ranking, calibration and limited review capacity.
- **Limitations:** flags are historical classifications. They are not underwriting decisions, prevented losses or evidence of profit. Models with extra information cannot be compared as algorithms alone, and this evaluation period had already been reported.

## Data coverage and provenance


The original accepted archive retains <!-- E:README_accepted -->2,260,668<!-- /E --> loan records. The rejected archive contains <!-- E:README_rejected -->27,648,741<!-- /E --> application records. These are different units, without a common approval denominator or reliable cross-loan borrower matching. The source is Nathan George's [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club). Exact compressed-file hashes are in the [archive audit](reports/tables/archive_audit.json).

The analytical cohort contains <!-- E:README_cohort -->454,535<!-- /E --> canonical Fully Paid or Charged Off, 36-month loans issued from January 2009 through June 2015. It is narrower than the source archive. Training, tuning, calibration, policy and evaluation are chronological. The final period contains <!-- E:README_holdout -->211,405<!-- /E --> loans issued July 2014 through June 2015. See the [cohort bridge](docs/PART_B_COHORT_BRIDGE.md) and [population figure](reports/figures/p2b_02_populations.png).

![Recorded DTI and employment comparisons across the four registered populations](reports/figures/p2b_02_populations.png)

The observational unit and denominator determine the meaning of each dashboard. A segment can contribute many charge-offs simply because it contains many loans, while a high rate within a segment answers a different question.

Each dashboard uses a different population on purpose. Separate marginal aggregates are not joined to manufacture joint distributions. Rates use event counts divided by their corresponding loan counts. See [data use and licensing](docs/DATA_USE.md).

## Cohort development and methodological design

The chronology separates training, tuning, calibration, policy and evaluation. Preprocessing and choice of model or threshold must respect their assigned periods. In the original Atlas benchmark, final estimators refit on training plus tuning. In the Phase 2 experiment, preprocessing and coefficients fit on training only. Population access restrictions are part of the experiment. Calendar ordering reduces one source of leakage but does not establish historical feature availability or a prospective outcome window. See the [cohort bridge](docs/PART_B_COHORT_BRIDGE.md), [method audit](docs/ATLAS_METHOD_AUDIT.md) and [registered experimental plan](docs/PHASE2_PLAN.md).

## Original Atlas model benchmark

Protocol A permits <!-- E:README_protocol_a -->14<!-- /E --> engineered borrower-related features. Protocol B adds seven FICO, contractual and verification signals, for <!-- E:README_protocol_b -->21<!-- /E --> permitted features. Individual baselines may use fewer predictors. The [exact allowlists and ten readable model names](docs/ATLAS_MODEL_PROTOCOLS.md) are source-verified. The [machine-readable registry](docs/ATLAS_MODEL_REGISTRY.json) retains original identifiers and source hashes.

Cross-protocol performance differences combine information differences with model differences. They cannot establish that one algorithm is intrinsically superior. The original ten-model benchmark is distinct from the four Phase 2 scorecards below. None is a proprietary FICO scoring model.

ROC-AUC measures ranking, average precision summarizes precision and recall and depends on prevalence, and Brier score measures squared probability error. Calibration compares predicted probabilities with observed rates. Reported calibration bins can omit loans. The dashboard discloses their coverage instead of inventing missing membership.

A useful reading sequence is to inspect the ranking benchmark, compare calibration and population prevalence, then examine the frozen screening outcomes. A stronger ranker need not produce better probability estimates. At a screening threshold, compare the fraction of loans flagged with the fraction of observed events captured. A constant predictor provides a useful reference for distinguishing ranking from prevalence and screening workload.

## Experimental research and principal findings

Selective labels matter because repayment under a granted loan is unobserved for genuine rejected applications. This experiment hides outcomes among already accepted eligible loans. It does not invent genuine rejected repayment labels. [Lakkaraju et al.](https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf) supports the conceptual motivation, not a claim that this simulation reproduces real underwriting.

The registered experiment found a small probability-error improvement from estimated inverse probability weighting, below its predetermined practical threshold. Fuzzy augmentation did not support its improvement hypothesis. A deterministic cutoff exposed a zero-support region that weighting cannot recover from observed approvals.

![Locked simulated approval formulas, realized rates and support diagnostics](reports/figures/p2c_01_selection.png)

Smooth rules use observable features alone or additionally hidden FICO, with probabilities bounded by <!-- E:README_floor -->5.00%<!-- /E --> and <!-- E:README_ceiling -->95.00%<!-- /E --> and a <!-- E:README_target -->60.00%<!-- /E --> training-mean target. FICO never enters scorecards or estimated propensities. The deterministic cutoff has zero true support above its training-derived boundary. Finite estimated weights cannot create observations there. Formula curves are distinct from realized simulated approval rates.

### Four scorecards, one registered comparison

All methods use the same WoE logistic family. Preprocessing and coefficients fit on training only. Tuning selects regularization, calibration fits a fixed sigmoid, and policy changes no choices. Original Atlas instead refitted on training plus tuning. Models that simulate approval restrictions cannot access mock-rejected outcomes during development.

Calibrated Brier below is mean squared probability error on simulated-rejected final-period loans. Lower is better. Smooth results average registered selection seeds equally. Hard-cutoff results are one deterministic run, repeated only for accounting.

| Scorecard | Observable selection | Hidden-FICO selection | Hard-cutoff diagnostic |
|---|---:|---:|---:|
| All eligible loans, idealized benchmark | <!-- E:README_brier_s1_1 -->0.130569<!-- /E --> | <!-- E:README_brier_s2_1 -->0.135853<!-- /E --> | <!-- E:README_brier_hard_1 -->0.152231<!-- /E --> |
| Mock-approved only | <!-- E:README_brier_s1_2 -->0.130716<!-- /E --> | <!-- E:README_brier_s2_2 -->0.136301<!-- /E --> | <!-- E:README_brier_hard_2 -->0.155137<!-- /E --> |
| Mock-approved with estimated IPW | <!-- E:README_brier_s1_3 -->0.130672<!-- /E --> | <!-- E:README_brier_s2_3 -->0.136234<!-- /E --> | <!-- E:README_brier_hard_3 -->0.154980<!-- /E --> |
| Fuzzy augmentation from approved-only probabilities | <!-- E:README_brier_s1_4 -->0.130719<!-- /E --> | <!-- E:README_brier_s2_4 -->0.136302<!-- /E --> | <!-- E:README_brier_hard_4 -->0.155099<!-- /E --> |

The primary observable-selection IPW contrast versus approved-only fitting is **<!-- E:README_primary -->-0.00004367<!-- /E -->**, with a paired <!-- E:README_confidence -->95<!-- /E -->% confidence interval [<!-- E:README_primary_lo -->-0.00005342<!-- /E -->, <!-- E:README_primary_hi -->-0.00003455<!-- /E -->]. It supports a small improvement, far short of the registered Brier improvement threshold of <!-- E:README_threshold -->0.001<!-- /E -->. Fuzzy's observable-selection contrast is <!-- E:README_fuzzy -->0.00000293<!-- /E -->, a slight worsening. Its registered improvement hypothesis was not supported.

**Decision interpretation:** the primary interval supports the direction of the registered IPW improvement, while the measured gain falls short of the practical criterion. That is a useful negative result for model development. Additional correction complexity is difficult to justify on this evidence alone. A defensible recommendation would require a genuinely later, mature outcome window and assessment of operational costs and model risk before deployment.

![All scorecards compared with approved-only fitting using paired intervals and common scales](reports/figures/p2c_02_corrections.png)

There are <!-- E:README_seeds -->20<!-- /E --> selection seeds and <!-- E:README_bootstraps -->1,000<!-- /E --> paired issue-month bootstrap replicates. Sampling intervals and variation across selection seeds answer different questions. Comparisons are exploratory, without familywise multiplicity correction. H1 and H3 have the registered directions, but H3 compares different simulated-rejected populations and is not a causal FICO effect. See [hypotheses and full results](docs/PART_C_RESULTS.md), [paired contrasts](reports/tables/part_c/results/seed_averaged_contrasts.csv) and [all model/group metrics](reports/tables/part_c/results/metrics.csv).

Calibration remains imperfect. Under the hard cutoff, approved-only mean prediction on simulated rejections is <!-- E:README_hard_pred -->12.16%<!-- /E --> against <!-- E:README_hard_obs -->18.75%<!-- /E --> observed, an underprediction of <!-- E:README_hard_gap -->6.59<!-- /E --> percentage points. See the [calibration figure](reports/figures/p2c_03_group_rates.png). These are not genuine rejected-applicant probabilities.

## Validation and reproducibility


This is retrospective charge-off analysis among resolved accepted loans, not a fixed-horizon production default model. Historical feature and outcome availability are not fully verified. Contract durations can extend into later development periods. Repeated borrowers cannot be reliably identified. The evaluation period was previously reported. Estimated propensities can be misspecified, hidden selection drivers remain, and a hard cutoff violates positivity. The study establishes neither causal effects, business savings, genuine rejected risk nor production readiness. No FICO affiliation or endorsement is implied.

Use Python <!-- E:README_python -->3.13.5<!-- /E --> and the pinned [base](requirements-lock.txt) and [audit/model](requirements-audit.txt) requirements. Obtain authorized local copies of `accepted_2007_to_2018Q4.csv.gz` and `rejected_2007_to_2018Q4.csv.gz`. Set `LENDINGCLUB_DATA_DIR` to their directory and `ATLAS_READ_ONLY_DIR` to the preserved original Atlas project. Its saved partitions are read-only verification references, not fitted inputs to the new experiment. Raw files, private rows, predictions and fitted real-data models stay out of Git.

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
| Archive comparison | <!-- E:README_runtime_01 -->132.16<!-- /E --> |
| Cohort bridge | <!-- E:README_runtime_02 -->273.66<!-- /E --> |
| Mock rejection experiment | <!-- E:README_runtime_03 -->1921.99<!-- /E --> |

Times describe the recorded pinned environment and exclude installation. Other systems can differ. PDF validation and page rendering require Poppler tools `pdftotext`, `pdfinfo` and `pdftoppm` on PATH. Generation uses the pinned Matplotlib PDF backend. Scientific reproduction and documentation or presentation regeneration are separate workflows, documented in the [reproduction guide](docs/REPRODUCIBILITY.md). Test with `PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q` after setting the read-only Atlas environment variable. Run `python scripts/verify_parte.py` and `python scripts/verify_release.py --working-tree` for documentation and release checks.

## Limitations and future research

The analysis is retrospective and conditional on historical accepted, resolved loans. Outcome observation dates and historical feature snapshots are not fully verified. Repeated borrowers cannot be reliably linked, and the holdout has already been evaluated. Simulated rejection does not identify genuine rejected-applicant risk. No causal policy effectiveness, production readiness, business saving or prevented loss is established.

Further research is deferred: maturity-aware evaluation, temporal feature availability and schema drift, governed feature ablation, point-in-time macroeconomic enrichment and geography or fairness research require separate scientific work. They are not prerequisites for presenting the current qualified findings.

## Repository navigation

- [Documentation guide](docs/README.md), organized by methods, reproduction and walkthrough materials.
- [Executed archive notebook](notebooks/01_archive_comparison.ipynb), [cohort notebook](notebooks/02_cohort_bridge.ipynb) and [mock-rejection notebook](notebooks/03_mock_rejection_experiment.ipynb).
- [Executive release presentation](reports/Executive_Walkthrough_Release_Edition.pptx), [technical release presentation](reports/CreditRisk_Atlas_Technical_Walkthrough_Release_Edition.pptx) and [historical presentation validation](docs/PART_F_PRESENTATION.md).
- [Two-page executive summary](reports/Phase_2_Summary.pdf) and [original Phase 1 summary](reports/Phase_1_Summary.pdf).
- [Plain-language explanation of the methods](docs/EXPLAIN.md), [validation from Parts A through E](docs/VALIDATION.md), and [verified references and their scope](docs/REFERENCES.md).
- [Part A reconciliation](docs/PART_A_VALIDATION.md), [Atlas method audit](docs/ATLAS_METHOD_AUDIT.md), [frozen experimental plan](docs/PHASE2_PLAN.md) and [Part D reproduction](docs/PART_D_NOTEBOOKS.md).
- [Release-readiness report](docs/RELEASE_READINESS.md), [full-history audit](reports/tables/part_g/history.json) and [local CI scope](docs/REPRODUCIBILITY.md).
- [Part E claim ledger](reports/tables/part_e/numerical_claims.json) and [closeout evidence](reports/tables/part_e/validation.json).
- [Original benchmark protocols](docs/ATLAS_MODEL_PROTOCOLS.md), [model registry](docs/ATLAS_MODEL_REGISTRY.json), and [technical walkthrough](docs/INTERVIEW_REVIEW.md).

## AI assistance and independent research status

ChatGPT and Claude assisted with conceptual review, implementation, testing, documentation, figure generation, dashboard design and release review. Sileshi Hirpa specified the research question and scope. Numerical claims come from saved computations and independently reviewed evidence, not AI estimates. The author remains responsible for assumptions, source-use terms and interpretation. Dataset credit belongs to Nathan George and LendingClub. Method references support concepts, while this repository supplies its own experimental results. See [data use and licensing](docs/DATA_USE.md) for source terms and the owner's software-license decision.
