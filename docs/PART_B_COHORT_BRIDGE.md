# Part B: Cohort bridge

This bridge separates differences associated with the date window from additional differences associated with Atlas eligibility. These are descriptive differences, not causal effects.

## Eligibility reproduced from Atlas

The source was read directly from the supplied gzip archives. Atlas code was inspected but not executed or imported. The implementation follows the staging term parser, cohort_mask, canonical terminal-status filter and partition_dates, with research_protocol.json supplying the documented boundaries. The provenance table records SHA-256 values of these reference files and split_design.json.

Retain numeric accepted loan identifiers after excluding recognized summary records, as verified in Part A. Parse issue month and contractual term. Select January 2009 through June 2015, then contractual term 36 months, then only Fully Paid or Charged Off. Legacy policy statuses and unresolved or other statuses are excluded. No feature-completeness filter is applied. Atlas's latest-origination age proxy does not establish a verified observation cutoff.

## Funnel and Gate B

| stage | records |
| --- | --- |
| accepted_all | 2260668 |
| accepted_window | 643451 |
| eligible_36 | 455791 |
| atlas | 454535 |

| check | observed | expected | status |
| --- | --- | --- | --- |
| source_rows | 2260668 | 2260668 | PASS |
| eligible_before_status_filter | 455791 | 455791 | PASS |
| resolved_rows | 454535 | 454535 | PASS |
| excluded_status_or_legacy | 1256 | 1256 | PASS |
| train | 70753 | 70753 | PASS |
| tune | 41124 | 41124 | PASS |
| calibration | 59298 | 59298 | PASS |
| policy | 71955 | 71955 | PASS |
| holdout | 211405 | 211405 | PASS |

Every required cohort and period count matches Atlas. Excluded statuses are individually enumerated in [excluded_statuses.csv](../reports/tables/cohort_bridge/excluded_statuses.csv).

## Four groups

| Group | Records | DTI at least 30%, valid values | Employment under one year, valid values |
|---|---:|---:|---:|
| accepted_all | 2,260,668 | 10.89% | 8.99% |
| accepted_window | 643,451 | 7.80% | 8.16% |
| atlas | 454,535 | 6.95% | 8.66% |
| rejected_window | 4,648,609 | 29.77% | 87.27% |

The all-accepted group covers the whole archive. The other groups share the calendar window, with 2015 covering January through June only. For all accepted loans, 2015 remains a full available year. Record counts are not approval rates. Accepted dates describe funding months and rejected dates describe application days, which are different events. The rejected file has no loan term, so a term-matched rejected cohort cannot be constructed. No repayment outcomes are assigned to rejected applications.

## Date-window and eligibility differences

The following differences are the right group minus the left group, computed directly from integer counts. DTI is the share of valid records with DTI at least 30%. Employment is the share of valid records recorded as under one year.

| Comparison | DTI difference, percentage points | Employment difference, percentage points |
|---|---:|---:|
| date_window_difference | -3.0933 | -0.8292 |
| atlas_rules_difference | -0.8464 | +0.5044 |
| atlas_vs_rejected | +22.8151 | +78.6089 |
| window_accepted_vs_rejected | +21.9688 | +79.1133 |

The first comparison describes the date-window difference. The second describes the additional Atlas term and status difference within that window. Their values do not identify the effect of a lending rule or establish default risk. The DTI gap may partly reflect lending rules. Employment length is a data quality warning, not a population finding.

## Distribution overlap

Overlap is the sum of the smaller valid-bin shares in the two groups. It describes similarity on the retained Phase 1 bins, not individual matching, joint support or model transferability.

| comparison | field | binned_overlap |
| --- | --- | --- |
| date_window_difference | dti | 0.969067439083499 |
| date_window_difference | employment | 0.9689154232918868 |
| date_window_difference | region | 0.9864223065089056 |
| date_window_difference | zip_first_digit | 0.9790699275211684 |
| atlas_rules_difference | dti | 0.9777661070579192 |
| atlas_rules_difference | employment | 0.9794694069229302 |
| atlas_rules_difference | region | 0.9891884677150258 |
| atlas_rules_difference | zip_first_digit | 0.9888154204389072 |
| atlas_vs_rejected | dti | 0.6764125354225551 |
| atlas_vs_rejected | employment | 0.2139107190995756 |
| atlas_vs_rejected | region | 0.9428717180278549 |
| atlas_vs_rejected | zip_first_digit | 0.9379567342745764 |
| window_accepted_vs_rejected | dti | 0.6661357454260388 |
| window_accepted_vs_rejected | employment | 0.2088665845131187 |
| window_accepted_vs_rejected | region | 0.9526338006487568 |
| window_accepted_vs_rejected | zip_first_digit | 0.9469982919039588 |

Validation: 18 passed, 15 dependency warnings in 1.59s. Release scope: PASS, 46 explicitly allowlisted files. Whitespace: PASS. Two raw archive passes produced byte-identical aggregate outputs. The final implementation reproduces the Atlas term parser.


## Complete evidence and limits

- [Annual and pooled distributions](../reports/tables/cohort_bridge/distributions.csv) contain record counts, missing and invalid counts, denominators, DTI and employment bands, and broad geographic coverage. The coverage column labels partial 2015 windows explicitly. Missing and invalid values remain separate categories.
- [Annual and pooled comparisons](../reports/tables/cohort_bridge/comparisons.csv) contain count-based percentage-point differences and overlap for the date window, Atlas rules, and accepted versus rejected comparisons.
- [Gate B checks](../reports/tables/cohort_bridge/gate_b.csv), [funnel](../reports/tables/cohort_bridge/funnel.csv), and [provenance and split counts](../reports/tables/cohort_bridge/validation.json) provide reproducibility evidence.

Geography is restricted to broad coverage checks. No numerical risk scores enter the comparisons. The archives do not establish unique-person counts, common application timing, equivalent measurement or outcomes for rejected people. The Atlas cohort has already passed LendingClub approval and additionally conditions on observed final status. Neither broad overlap nor the cohort bridge establishes representativeness for real rejected applicants.

Run locally with LENDINGCLUB_DATA_DIR set, using a new output directory:

    python -m src.cohort_bridge --atlas PATH_TO_READ_ONLY_ATLAS --out NEW_OUTPUT_DIRECTORY

The report builder reads verified aggregates from reports/tables/cohort_bridge. Tests use labeled made-up fixtures and saved aggregates. No models are fitted in Part B. Part C remains on hold pending independent review and explicit approval.
