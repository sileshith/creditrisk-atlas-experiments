# Validation record

Phase 1 was executed locally on Python 3.13 using the user-supplied original gzip files. Both archive SHA-256 values, source record counts, dates, schemas and full missingness are preserved in [archive audit](../reports/tables/archive_audit.json) and [missingness](../reports/tables/missingness.csv).

| Check | Actual result |
|---|---|
| Accepted archive record reconciliation | 2,260,701 source records = 2,260,668 loans + 33 recognized summaries |
| Rejected archive reconciliation | 27,648,741 records; no unresolved row-count discrepancy |
| Pytest | 13 passed, 0 failures, 0 errors, 0 skipped |
| Executed aggregate notebook | 7 code cells, every cell executed without a cell error |
| Aggregate figures | 6 |
| Two-page summary | Visually checked, final PDF regenerated |

Tests verify date and score boundaries, missingness, strict DTI and employment parsing, recognized accepted footers, coarse geography, binned overlap, per-band differences and aggregate count reconciliations. Unit literals test functions only; they are not substitute lending archives. The release-scope checker validates the tracked allowlist and searches for private-path and credential-like text.

PyArrow and the Jupyter kernel emitted macOS sandbox/environment warnings (hardware discovery, font cache and process enumeration during kernel shutdown). Only known hardware-discovery warning lines containing build-machine paths were removed from the published notebook output; all analytical output was retained. The archive scan and report builder exited successfully; notebook cell outputs show no execution errors. No clean environment installation or second full raw-data pass was performed. The lock records installed dependency versions. No GitHub repository, push, or hosted CI run is part of Phase 1.
