# Part A validation and rounding investigation

Part B remains on hold for independent review and explicit approval. No commit or push was made during this investigation. The original Phase 1 commit remains fd93ce78a15d6740c9322ad3daf1365e99f36312.

## Verified root cause

The original scanner computed each share from integer counts, then saved band_distributions.csv with pandas float_format="%.10g". The report builder reloaded these ten-significant-digit shares as binary64, subtracted the accepted share from the rejected share, multiplied by 100, and saved the result with the same format. Reconstructing this sequence reproduces the entire original band_differences_by_year.csv byte for byte. All 18 previously failed values are therefore exactly reproducible under the original rules.

The independent calculation instead divides the integer counts without this intermediate decimal serialization. This explains the discrepancies. No source count or denominator was changed. The independent raw-data rerun checks those integers again.

## Per-row mathematical evidence

reports/tables/phase1_rounding_investigation.csv records every failed row, its year, field, band, both integer counts and denominators, the 70-digit Decimal result, original and reconstructed serialized values, signed discrepancy, and each error-bound component.

For a nonzero share x, ten-significant-digit decimal serialization introduces at most 0.5 times 10^(floor(log10(abs(x)))-9) absolute error. If the two share bounds are eA and eR, the difference in percentage points has an intermediate rounding bound of 100 times (eA + eR). Add the final output's ten-significant-digit rounding bound and a conservative binary64 parsing and arithmetic allowance of 100 times 2^-48 percentage points. The latter covers parsing both shares, subtraction and multiplication for shares between zero and one. Every affected row satisfies this total bound. Decimal arithmetic uses precision 70, far beyond the reported precision.

## Correction and numerical changes

The production exporter now calculates 100 times (rejected_count / rejected_denominator minus accepted_count / accepted_denominator). Only final serialization rounds the difference. Existing reconciliation tolerances are unchanged. The change log in reports/tables/phase1_numerical_changes.csv records all 196 changed serialized cells against the original commit, including cells whose former errors were too small to fail reconciliation. All changes are in the percentage-point difference column. Existing count and share columns remain unchanged.

The regression test uses the 18 published aggregate count pairs and checks production output against high-precision arithmetic with a bound derived solely from final serialization. It would fail for the original intermediate-rounding calculation.

## Validation evidence

- Original 13 tests and the new regression test pass: 14 passed, 14 dependency deprecation warnings in 1.39s.
- Report builder completed: six figures, two-page PDF, README and executed notebook.
- Both PDF pages rendered and visually inspected with no clipping or overlap.
- Notebook execution succeeded. A local-kernel transport warning was emitted.
- Original and extended release checkers previously passed on the exact original 28-file Phase 1 tree.
- Final independent reconciliation and release results are recorded in reports/tables/part_a_validation.json.

The independent scanner uses pandas, does not import src/phase1.py, and rescans both original archives. It compares source hashes, record counts, all-column missingness, annual counts, bands, comparisons, formatting, policy diagnostics, score availability, summary facts and master reference values. It emits only aggregate evidence. Known pandas and plotting dependency deprecation warnings do not change computations. The original Atlas project and raw archives were not written to.
