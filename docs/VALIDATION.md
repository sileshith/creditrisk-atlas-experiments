# Validation record

The original Phase 1 release was executed locally on Python 3.13 using the user-supplied original gzip files. Both archive SHA-256 values, source record counts, dates, schemas and full missingness are preserved in [archive audit](../reports/tables/archive_audit.json) and [missingness](../reports/tables/missingness.csv).

| Check | Actual result |
|---|---|
| Accepted archive record reconciliation | 2,260,701 source records = 2,260,668 loans + 33 recognized summaries |
| Rejected archive reconciliation | 27,648,741 records; no unresolved row-count discrepancy |
| Pytest | 13 passed, 0 failures, 0 errors, 0 skipped |
| Executed aggregate notebook | 7 code cells, every cell executed without a cell error |
| Aggregate figures | 6 |
| Two-page summary | Visually checked, final PDF regenerated |

Tests verify date and score boundaries, missingness, strict DTI and employment parsing, recognized accepted footers, coarse geography, binned overlap, per-band differences and aggregate count reconciliations. Unit literals test functions only; they are not substitute lending archives. The release-scope checker validates the tracked allowlist and searches for private-path and credential-like text.

PyArrow and the Jupyter kernel emitted macOS sandbox/environment warnings (hardware discovery, font cache and process enumeration during kernel shutdown). Only known hardware-discovery warning lines containing build-machine paths were removed from the published notebook output; all analytical output was retained. The archive scan and report builder exited successfully; notebook cell outputs show no execution errors. At the original Phase 1 release, no clean environment installation or second full raw-data pass had been performed. These historical limitations were addressed in Part A as described below. The lock records installed dependency versions. No GitHub repository, push, or hosted CI run is part of Phase 1.

The DTI gap may partly reflect lending rules. It is not evidence of default risk. Employment length is a data quality warning, not a population finding. Secondary sources report the November 2013 change from FICO to VantageScore. The original version-specific dictionary remains unavailable.

## Part A closeout

All 54 pinned dependencies were installed successfully in a fresh environment. The pipeline, original tests and notebook were rerun, and all ten reproduced numerical tables matched the original committed tables exactly before corrections. A separate pandas implementation then rescanned both raw archives without importing src/phase1.py. All 8,351 numerical claims now pass independent reconciliation. All 14 tests pass, including the regression check for count-based percentage-point calculations.

The 18 original discrepancies were conclusively traced to subtracting intermediate shares serialized to ten significant digits. Each original value was exactly reproduced and its discrepancy bounded mathematically. Production differences now use underlying integer counts. All 196 resulting serialized corrections are recorded. Notebook percentage-point tables read these corrected saved results. No substantive findings changed and reconciliation tolerances were not increased.

See the [complete Part A explanation](PART_A_VALIDATION.md), [independent reconciliation](../reports/tables/phase1_independent_claims.csv), [per-row rounding evidence](../reports/tables/phase1_rounding_investigation.csv), [all numerical corrections](../reports/tables/phase1_numerical_changes.csv), and [machine-readable validation](../reports/tables/part_a_validation.json). Report generation, notebook execution, PDF inspection, release verification and whitespace checks passed. Independent review confirmed the claims, corrections, explanations and tests. Part B requires explicit authorization.

## Part B cohort bridge

Gate B passes. The independently reproduced cohort and all five chronological split counts match Atlas exactly. See the [complete cohort bridge and validation evidence](PART_B_COHORT_BRIDGE.md) for the funnel, four groups, annual missingness and invalid values, Phase 1 bands, overlap, exclusions and limits. Part C remains on hold for independent review and explicit authorization.

## Supplementary Atlas methodology audit

The [independent methodology audit](ATLAS_METHOD_AUDIT.md) distinguishes implemented practices from incomplete documentation and missing historical evidence. It includes the complete status table, feature governance, fitting periods, gaps, recommendations and exact leakage-test scope. The [audit evidence directory](../reports/tables/atlas_method_audit) contains aggregate period membership checks, feature missingness, staging fields, notebook inventory and preservation results. The actual Atlas imports were read only with bytecode disabled. All added modeling fixtures are explicitly made up. No Part C modeling was begun.

## Part C Gate C closeout

The [Part C report](PART_C_RESULTS.md) now records the complete automated closeout. The [prospective test correction](PART_C_TEST_CORRECTION.md) replaces only the obsolete global six-PNG assertion with named, hash-checked Phase 1 and Part C sets and a separate Phase 2 budget. All other original assertions and every statistical tolerance remain unchanged. Original failure evidence is retained separately from the corrected suite result.

See [Gate C validation](../reports/tables/part_c/validation.json), [corrected tests](../reports/tables/part_c/closeout_tests.json), [historical failed test](../reports/tables/part_c/final_tests.json), [frozen hashes](../reports/tables/part_c/frozen_verification.json) and [clone comparison](../reports/tables/part_c/clean_clone.json). No real model refit, numerical change or visual regeneration occurred in closeout. Part D and all pending reporting work require separate authorization after independent review.
