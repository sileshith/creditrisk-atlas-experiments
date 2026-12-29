# CreditRisk Atlas Experiments | Phase 1

**Historical archive comparison and selection-aware credit risk.** Independent research by Sileshi T. Hirpa.

## Research question

How do rejected LendingClub application records differ from accepted loan records, and what does this mean for a credit-risk model trained only on accepted loans? This descriptive audit complements [CreditRisk Atlas](https://github.com/sileshith/credit-risk-atlas). No new model, approval model, or lending policy experiment is built.

## Data

Both locally supplied original gzip archives are from Nathan George's [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club), through 2018 Q4. Every record was scanned in bounded batches. No raw records or row-level results are committed.

| Archive | Records retained | Columns | Date coverage |
|---|---:|---:|---|
| Accepted loans | 2,260,668 | 151 | 2007-06 to 2018-12 |
| Rejected applications | 27,648,741 | 9 | 2007-05-26 to 2018-12-31 |

The accepted stream contained 33 recognized non-loan summary/heading records excluded before profiling. There are 0 exactly matching column names; the documented crosswalk covers all nine rejected fields. Funding month and application day are different events.

## Findings

**Percentages below use valid dated records within each source**, not a common approval denominator. All numeric statements are regenerated from aggregate output.

| Recorded attribute | Accepted | Rejected | Difference (rejected minus accepted) |
|---|---:|---:|---:|
| DTI ≥ 30% | 10.89% | 34.60% | +23.71 pp |
| Employment <1 year | 8.99% | 86.13% | +77.14 pp |

- The DTI gap may partly reflect lending rules. It is not evidence of default risk. Higher recorded DTI burden appears in rejected records in every year, with a gap of 20.03 to 28.50 percentage points. Rejected DTI has 1,203,063 invalid readings (4.35% of all rejected records). The 100+% tail is 0.11% versus 8.21%; excluding this open tail still yields a gap of 17.97 pp among remaining valid values.
- Employment length is a data quality warning, not a population finding. Recorded short employment differs sharply, but overlap drops from 0.882 in 2009 to 0.433 in 2010. Coding/default-value changes, measurement or archive population shift may contribute. Do not interpret this as verified employment history.
- Pooled binned overlap: DTI 0.688, employment 0.229, broad region 0.946, ZIP first digit 0.941. Geography is a coverage diagnostic only.
- Secondary sources report a change from FICO to VantageScore around November 5, 2013. Numeric score availability in rejected records is 97.47% before and 29.65% after that date. Availability is not score quality. Score values are excluded from all cross-source comparisons.

![Archive counts by record year](reports/figures/01_record_counts.png)

![Recorded DTI distributions](reports/figures/02_dti.png)

![Recorded employment distributions](reports/figures/03_employment.png)

![Binned overlap by year](reports/figures/04_overlap.png)

See [coverage](reports/figures/05_coverage.png) and [score availability](reports/figures/06_score_availability.png) for the remaining two figures.

## What this means for Atlas

Atlas estimates historical charge-off risk conditional on older-vintage, resolved 36-month accepted loans. These archive comparisons show why we must independently establish whether training data represent another intended population. Rejected applicants have no observed repayment outcomes under a granted loan. No true rejected-loan repayment risk, approval probability, causal effect, or fairness conclusion is established. The new audit uses all accepted records, not the precise Atlas model cohort. Repeat applicants, coverage and original as-of feature snapshots are unverified.

## Evidence and reproducibility

- [Two-page research summary](reports/Phase_1_Summary.pdf)
- [Executed notebook](notebooks/01_archive_comparison.ipynb) (aggregate data only)
- [Field crosswalk and source citations](docs/FIELD_COMPARABILITY.md)
- [Plain-English methods and interview questions](docs/EXPLAIN.md)
- [File hashes, schemas and dates](reports/tables/archive_audit.json)
- [All-column missingness](reports/tables/missingness.csv)
- [Annual comparisons](reports/tables/comparison_by_year.csv), [bin distributions](reports/tables/band_distributions.csv), [per-band percentage-point differences](reports/tables/band_differences_by_year.csv), [year counts](reports/tables/year_counts.csv), [format and policy diagnostics](reports/tables/format_and_policy_audit.csv), [risk score eras](reports/tables/rejected_score_eras.csv), [summary calculations](reports/tables/summary_facts.json)

Python 3.13; [exact dependency lock](requirements-lock.txt) reflects the tested macOS environment. The original Phase 1 release did not verify a fresh installation or a second raw-data pass. Part A subsequently installed all 54 pinned dependencies in a fresh environment, reproduced the pipeline and notebook, and independently reconciled all 8,351 claims from the raw archives. All 14 tests pass. Gate A passes. See the [Part A validation](docs/PART_A_VALIDATION.md), [validation record](docs/VALIDATION.md), [independent reconciliation](reports/tables/phase1_independent_claims.csv), [rounding investigation](reports/tables/phase1_rounding_investigation.csv), [numerical change log](reports/tables/phase1_numerical_changes.csv), and [Gate A evidence](reports/tables/part_a_validation.json). To reproduce without overwriting the supplied results, use the original archives in a fresh copy. Adjust the two file variables to your authorized sources. The scanner refuses to overwrite a nonempty output folder.

    python -m pip install -r requirements-lock.txt
    export ACCEPTED_DATA="path/to/accepted_2007_to_2018Q4.csv.gz"
    export REJECTED_DATA="path/to/rejected_2007_to_2018Q4.csv.gz"
    python -m src.phase1 --accepted "$ACCEPTED_DATA" --rejected "$REJECTED_DATA" --out reports/reproduced-tables
    python -m pytest -q

Compare the newly computed tables to the saved evidence. To regenerate public artifacts from those results, put the verified aggregate tables in reports/tables in a fresh copy and run python scripts/build_report.py --kernel python3, using a Python 3.13 Jupyter kernel. Do not modify the original Atlas project or private data.

## AI assistance and attribution

ChatGPT assisted with conceptual review, implementation, testing, documentation and figure generation. The research question and scope were specified by Sileshi Hirpa. Numerical results come from the persisted aggregate computations, not AI-generated estimates. Dataset credit: Nathan George and LendingClub. The author is responsible for independent review of assumptions, dictionary evidence and source-use terms. Phase 1 only. No simulated intervention, predictive model, dashboard or orchestration.

## Part B cohort bridge

Gate B passes. The independently reproduced cohort and all five chronological split counts match Atlas exactly. See the [complete cohort bridge and validation evidence](docs/PART_B_COHORT_BRIDGE.md) for the funnel, four groups, annual missingness and invalid values, Phase 1 bands, overlap, exclusions and limits. Part C remains on hold for independent review and explicit authorization.
