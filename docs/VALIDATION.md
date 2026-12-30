# Validation record: Parts A through E

This record separates completed checks from remaining research limitations. Parts A through D passed independent review. Part E updates documentation without refitting or changing scientific outputs. Stage-specific reports preserve their historical status statements and failed-test history, rather than rewriting the record.

## Historical Phase 1 versus completed Part A

The original Phase 1 release ran locally, but had not verified a fresh installation or independent raw-data reconciliation. Part A addressed those limits: a fresh installation of all pinned dependencies, pipeline and notebook reproduction, and an implementation independent of the Phase 1 scanner. The Part A suite passed <!-- E:VALIDATION_a_tests -->14<!-- /E --> tests. All <!-- E:VALIDATION_claims -->8,351<!-- /E --> numerical claims reconciled, with <!-- E:VALIDATION_failures -->0<!-- /E --> unexplained failures.

The <!-- E:VALIDATION_rounding -->18<!-- /E --> original discrepancies were exactly reproduced under intermediate share serialization. Production differences now use integer counts. The <!-- E:VALIDATION_corrections -->196<!-- /E --> serialized corrections did not change substantive findings or increase tolerances. See [Part A](PART_A_VALIDATION.md), [per-row reconciliation](../reports/tables/phase1_independent_claims.csv), [rounding bounds](../reports/tables/phase1_rounding_investigation.csv) and [correction log](../reports/tables/phase1_numerical_changes.csv).

## Cohort bridge and methodology audit

The Part B suite passed <!-- E:VALIDATION_b_tests -->18<!-- /E --> tests. Gate B verified <!-- E:VALIDATION_cohort -->454,535<!-- /E --> unique eligible loans and all chronological partitions, including membership and issue months. The supplementary audit reconstructed the Protocol A features, compared feature-period missingness, verified original models and distinguished implemented practices from partly documented or missing evidence. Its [status and governance report](ATLAS_METHOD_AUDIT.md) retains unresolved historical gaps. [Part B](PART_B_COHORT_BRIDGE.md) retains all four population comparisons, invalid/missing denominators and partial-year coverage.

## Registered experiment and Gate C

The final Gate C suite passed <!-- E:VALIDATION_c_tests -->54<!-- /E --> tests. The [plan](PHASE2_PLAN.md) was committed before fitting. [Access clarification](PART_C_ACCESS_CLARIFICATION.md) separated eligibility ingestion from modeling access. Registered synthetic tests exercise the actual implementation, hidden-label perturbation, final-label denial, frozen preprocessing, hidden FICO exclusion, paired arithmetic and fuzzy stationarity, with documented positive controls and coverage limits.

Gate C includes <!-- E:VALIDATION_modelgroups -->720<!-- /E --> model/group rows, <!-- E:VALIDATION_intervals -->5,040<!-- /E --> per-seed sampling intervals and <!-- E:VALIDATION_contrasts -->6,300<!-- /E --> paired metric contrasts. Independent arithmetic is separate from production metrics. The clean-clone run reproduced <!-- E:VALIDATION_clone -->12<!-- /E --> tables byte for byte and matched fitted configuration hashes.

The final suite initially failed an obsolete global PNG-count assertion. The [prospective correction](PART_C_TEST_CORRECTION.md) introduced named phase-aware figures and hash preservation, keeping all other assertions and statistical tolerances. The [original failure](../reports/tables/part_c/final_tests.json), [corrected result](../reports/tables/part_c/closeout_tests.json), [Gate C evidence](../reports/tables/part_c/validation.json) and [frozen hashes](../reports/tables/part_c/frozen_verification.json) remain unchanged.

## Part D reproducibility and visual reporting

The Part D suite passed <!-- E:VALIDATION_d_tests -->66<!-- /E --> tests. All three notebooks ran top to bottom in fresh kernels from raw inputs, using private scratch storage. Every original Phase 1 analytical cell and output remained unchanged. Cohort checks include <!-- E:VALIDATION_featurevalues -->6,363,490<!-- /E --> exact feature values. The experiment matched <!-- E:VALIDATION_configs -->41<!-- /E --> fitted configuration packets and <!-- E:VALIDATION_arrays -->492<!-- /E --> distinct private bootstrap arrays. Full [Part D evidence](PART_D_NOTEBOOKS.md) includes runtimes, versions and rendering inspection.

The authorized visual amendment preserved the original Phase 1 images and original Gate C image versions in Git. Active validation requires exactly the authorized Phase 2 names and separately enforces the master budget. The [figure ledger](../reports/tables/part_d/figure_validation.json) and [inspection record](../reports/tables/part_d/visual_inspection.json) are frozen. An initial runner cleanup import issue was corrected before the successful fresh executions, without a numerical mismatch.

## Part E documentation checks

Preflight confirmed the approved Part D commit, clean `phase-2` branch, no remote, <!-- E:VALIDATION_preflight_tests -->135<!-- /E --> allowlisted baseline files and passing original tests. The [Part E baseline](../reports/tables/part_e/baseline.json) fingerprints all prior tables, figures, notebooks, experimental source and frozen plan.

The new [numerical claim ledger](../reports/tables/part_e/numerical_claims.json) identifies each generated measured number and its frozen source. A separate verifier reads CSV/JSON evidence directly, recomputes displayed arithmetic, checks document markers and extracted PDF text, validates local links/images and confirms the PDF page count. New document/PDF page previews are reporting outputs, not additional analytical figures. All existing research figures remain unchanged.

The [development-check record](../reports/tables/part_e/development_check.json) retains the reporting-verifier issues and their corrections. Token and PDF-layout parsing defects were corrected with negative controls. The generic privacy detector flagged one verified public reference URL. A single exact-URL exception was added, while local paths and unapproved URLs remain rejected. No existing scientific assertion, result or statistical tolerance changed.

See [Part E validation](../reports/tables/part_e/validation.json), [full test output](../reports/tables/part_e/tests.json), [reference verification](REFERENCES.md) and the two rendered summary pages. These artifacts record actual closeout outcomes. No raw pipeline or real-data model fitting was executed in Part E. Synthetic fixture models ran only within tests. No Part F presentation or Part G readiness work was begun.

## Verified results and remaining limitations

| Verified | Remaining limitation |
|---|---|
| Exact archive identity, counts and cohort reproduction | File identity does not establish historical feature availability |
| Unique loan IDs and disjoint periods | Repeated borrowers across separate loans cannot be reliably recognized |
| Development access rules and perturbation fixtures | Outcome maturity and complete production as-of timing are not established |
| Previously frozen chronological evaluation | The holdout period was already evaluated and is not newly untouched |
| Complete simulated-selection metrics and paired comparisons | No repayment labels exist for genuinely rejected applications |
| Registered retrospective charge-off mapping | Outcome is final Charged Off versus Fully Paid, not a fixed-horizon default probability |
| Reproducibility in the recorded environment | Cross-platform byte identity and every future macroeconomic regime are not established |
| Source-specific reference checks | Dictionary evidence is secondary, web availability and source-use terms remain bounded as recorded |

No causal effects, business savings, production readiness, real approval rates, genuine rejected-applicant default probabilities or FICO affiliation are claimed. Software licensing remains an open decision. Scientific settings and evaluation populations remain frozen.

The completed Part E suite passed <!-- E:VALIDATION_e_tests -->74<!-- /E --> tests. Detailed output and dependency warnings are retained in its test evidence.
