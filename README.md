# CreditRisk Atlas Experiments

**What changes when credit-risk models learn only from selected loans?** In this registered simulation, estimated inverse probability weighting improved probability error slightly, below the predetermined practical threshold. Fuzzy augmentation did not support its improvement hypothesis. A hard cutoff exposed a region that weighting cannot recover from observed approvals.

Independent research by Sileshi T. Hirpa, extending [CreditRisk Atlas](https://github.com/sileshith/credit-risk-atlas). The study combines an independent methodology audit with preregistered chronological experiments.

Like a geographical atlas, CreditRisk Atlas maps the landscape of credit risk through borrower populations, eligibility boundaries, risk segments, temporal changes and uncertainty in lending decisions.

## Population boundaries

The original accepted archive retains <!-- E:README_accepted -->2,260,668<!-- /E --> loan records. The rejected archive contains <!-- E:README_rejected -->27,648,741<!-- /E --> application records. These are different units, without a common approval denominator or reliable cross-loan borrower matching. The source is Nathan George's [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club). Exact compressed-file hashes are in the [archive audit](reports/tables/archive_audit.json).

The analytical cohort contains <!-- E:README_cohort -->454,535<!-- /E --> canonical Fully Paid or Charged Off, 36-month loans issued from January 2009 through June 2015. It is narrower than the source archive. Training, tuning, calibration, policy and evaluation are chronological. The final period contains <!-- E:README_holdout -->211,405<!-- /E --> loans issued July 2014 through June 2015. See the [cohort bridge](docs/PART_B_COHORT_BRIDGE.md) and [population figure](reports/figures/p2b_02_populations.png).

![Recorded DTI and employment comparisons across the four registered populations](reports/figures/p2b_02_populations.png)

Selective labels matter because repayment under a granted loan is unobserved for genuine rejected applications. This experiment instead hides outcomes among already accepted, eligible loans. It never invents genuine rejected repayment labels. The selective-labels motivation is supported by [Lakkaraju et al.](https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf), not by an assumption that the simulation reproduces real underwriting.

![Locked simulated approval formulas, realized rates and support diagnostics](reports/figures/p2c_01_selection.png)

Smooth rules use observable features alone or additionally hidden FICO, with probabilities bounded by <!-- E:README_floor -->5.00%<!-- /E --> and <!-- E:README_ceiling -->95.00%<!-- /E --> and a <!-- E:README_target -->60.00%<!-- /E --> training-mean target. FICO never enters scorecards or estimated propensities. The deterministic cutoff has zero true support above its training-derived boundary. Finite estimated weights cannot create observations there. Formula curves are distinct from realized simulated approval rates.

## Four scorecards, one registered comparison

All methods use the same WoE logistic family. Preprocessing and coefficients fit on training only. Tuning selects regularization, calibration fits a fixed sigmoid, and policy changes no choices. Original Atlas instead refitted on training plus tuning. Models that simulate approval restrictions cannot access mock-rejected outcomes during development.

Calibrated Brier below is mean squared probability error on simulated-rejected final-period loans. Lower is better. Smooth results average registered selection seeds equally. Hard-cutoff results are one deterministic run, repeated only for accounting.

| Scorecard | Observable selection | Hidden-FICO selection | Hard-cutoff diagnostic |
|---|---:|---:|---:|
| All eligible loans, idealized benchmark | <!-- E:README_brier_s1_1 -->0.130569<!-- /E --> | <!-- E:README_brier_s2_1 -->0.135853<!-- /E --> | <!-- E:README_brier_hard_1 -->0.152231<!-- /E --> |
| Mock-approved only | <!-- E:README_brier_s1_2 -->0.130716<!-- /E --> | <!-- E:README_brier_s2_2 -->0.136301<!-- /E --> | <!-- E:README_brier_hard_2 -->0.155137<!-- /E --> |
| Mock-approved with estimated IPW | <!-- E:README_brier_s1_3 -->0.130672<!-- /E --> | <!-- E:README_brier_s2_3 -->0.136234<!-- /E --> | <!-- E:README_brier_hard_3 -->0.154980<!-- /E --> |
| Fuzzy augmentation from approved-only probabilities | <!-- E:README_brier_s1_4 -->0.130719<!-- /E --> | <!-- E:README_brier_s2_4 -->0.136302<!-- /E --> | <!-- E:README_brier_hard_4 -->0.155099<!-- /E --> |

The primary observable-selection IPW contrast versus approved-only fitting is **<!-- E:README_primary -->-0.00004367<!-- /E -->**, with a paired <!-- E:README_confidence -->95<!-- /E -->% confidence interval [<!-- E:README_primary_lo -->-0.00005342<!-- /E -->, <!-- E:README_primary_hi -->-0.00003455<!-- /E -->]. It supports a small improvement, far short of the registered Brier improvement threshold of <!-- E:README_threshold -->0.001<!-- /E -->. Fuzzy's observable-selection contrast is <!-- E:README_fuzzy -->0.00000293<!-- /E -->, a slight worsening. Its registered improvement hypothesis was not supported.

![All scorecards compared with approved-only fitting using paired intervals and common scales](reports/figures/p2c_02_corrections.png)

There are <!-- E:README_seeds -->20<!-- /E --> selection seeds and <!-- E:README_bootstraps -->1,000<!-- /E --> paired issue-month bootstrap replicates. Sampling intervals and variation across selection seeds answer different questions. Comparisons are exploratory, without familywise multiplicity correction. H1 and H3 have the registered directions, but H3 compares different simulated-rejected populations and is not a causal FICO effect. See [hypotheses and full results](docs/PART_C_RESULTS.md), [paired contrasts](reports/tables/part_c/results/seed_averaged_contrasts.csv) and [all model/group metrics](reports/tables/part_c/results/metrics.csv).

Calibration remains imperfect. Under the hard cutoff, approved-only mean prediction on simulated rejections is <!-- E:README_hard_pred -->12.16%<!-- /E --> against <!-- E:README_hard_obs -->18.75%<!-- /E --> observed, an underprediction of <!-- E:README_hard_gap -->6.59<!-- /E --> percentage points. See the [calibration figure](reports/figures/p2c_03_group_rates.png). These are not genuine rejected-applicant probabilities.

## Limits and reproducibility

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
