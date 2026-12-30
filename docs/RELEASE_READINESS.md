# Research release readiness

The proposed repository name is `creditrisk-atlas-experiments`, separate from the original CreditRisk Atlas repository. All local technical gates passed at the tested source commit `1e2f1f060171296adb884ce458a75ccb71bd1fa3`. Final publication still requires the owner's independent review and explicit approval. No remote is configured and nothing has been pushed.

## Parts and gates

| Part | Completion and verified scope | Evidence |
|---|---|---|
| A | Passed, fresh installation, independent archive reconciliation and count-based rounding corrections | [Gate A](PART_A_VALIDATION.md) |
| B | Passed, exact cohort, loan membership, months and chronological periods | [Gate B](PART_B_COHORT_BRIDGE.md) |
| Method audit | Passed, source-based governance, EDA interpretations and limitations | [Audit](ATLAS_METHOD_AUDIT.md) |
| C | Passed, registered fits, leakage tests, independent metrics and paired uncertainty | [Gate C](PART_C_RESULTS.md) |
| D | Passed, executed notebooks, raw reproduction and controlled visual reporting | [Part D](PART_D_NOTEBOOKS.md) |
| E | Passed, documentation, numerical reconciliation and executive PDF | [Part E](../reports/tables/part_e/validation.json) |
| F | Passed, editable presentation, exact cutoff step and practical-threshold annotation | [Correction](../reports/tables/part_f/correction.json) |
| G | Passed, exact-reference clean clone, privacy, history and release checks | [Final validation](../reports/tables/part_g/validation.json) |

## Both failed gates and their resolution

The first final clone failed because Git normalized two protected historical CSV files to LF. The narrow committed [CRLF policy](GIT_LINE_ENDINGS.md) restores their expected bytes. Fresh checkout tests exercise `core.autocrlf=input`, `false` and `true`. The [original failure](../reports/tables/part_g/failed_clean_clone.json) remains preserved.

The second final clone passed checkout and test gates but differed numerically under PyPI Accelerate builds. The interruption stopped its driver without every child, and the run subsequently finished in the background. This investigation found no remaining reproduction process and verified stable artifacts. All additional failure evidence is [preserved](../reports/tables/part_g/failed_backend_clone.json). It is not accepted as successful release evidence.

The [environment diagnosis](NUMERICAL_ENVIRONMENT.md) distinguishes actual fitted-parameter differences from serialization differences. A new isolated environment with the exact required Conda builds, OpenBLAS/OpenMP binaries and hash-locked pip overlay matched the representative registered configuration, benchmark and selection mechanism using development-period data only. The full gate below then passed in another new clone and newly reconstructed environment. This establishes an environment-level correction, not an attribution of every discrepancy to a single library operation.

No scientific setting, tolerance, expected hash, model, feature, seed or evaluation population was changed. Both failed runs and their logs remain preserved. No history was rewritten.

## Final clean-clone execution

The new clone started at `1e2f1f060171296adb884ce458a75ccb71bd1fa3`. All 174 protected baseline files matched immediately after checkout. Installation verified 119 Conda archives by SHA-256 and six pip artifacts by SHA-256. All required scientific and release dependency pins remain unchanged. The lock reconstructs their required build closure, rather than every unrelated tool in the original working environment. Original installer overrides are retained in the provenance audit. The compatibility preflight checked compiled numerical modules, actual loaded libraries, architecture, build provenance and effective threads. Installation took 136.54 seconds.

Full automated suite: **106 passed, 253 warnings in 65.63s (0:01:05)**. Local raw-free GitHub Actions equivalent: **99 passed, 1 deselected, 15 warnings in 19.84s**. Hosted GitHub Actions has not run and is not claimed as remotely verified.

All three notebooks executed in fresh kernels from both original raw archives. No cached fitted model or previous result replaced required computation. Registered deterministic caching within a run remains unchanged.

| Notebook | Fresh-kernel execution seconds | Reproduced tables | Agreement |
|---|---:|---:|---|
| 01 | 72.03 | 10 | Exact |
| 02 | 183.82 | 5 | Exact |
| 03 | 1567.20 | 12 | Exact |

The scientific command took 1824.59 seconds. All 27 registered aggregate tables, 41 distinct fitted configuration packets, the benchmark and selection mechanism, and 492 bootstrap arrays matched their original expected hashes. Exact cohort membership, origination dates and all Protocol A feature values passed. The deterministic hard-cutoff fit is accounted for separately from independent smooth-selection seeds. [Complete stage runtimes, package versions and hashes](../reports/tables/part_g/clean_clone.json) are saved.

Documentation and the executive PDF regenerated byte for byte in a separate reporting copy. The original Phase 1 PDF remains protected and its underlying raw aggregate reproduction passed. The presentation regenerated privately and passed independent checks of its eight slides, notes, nine native charts, 80 claim bindings and 810 chart values. The private regenerated PowerPoint has 59 differing ZIP members, inventoried in the evidence record. Its numerical content, native charts and notes pass independent verification. Its Artifact Tool raster images are not pixel-identical to the retained LibreOffice previews. Every fresh slide was inspected. These packaging and renderer differences are disclosed, while exact agreement remains mandatory for scientific evidence. The frozen published PowerPoint, both PDFs, all rendered previews and all figures remain unchanged.

The privately regenerated presentation was additionally rendered with the bundled Artifact Tool and all eight slides were inspected at full size. An initial extra-render invocation did not start because runtime variables were omitted. Its error log was preserved, the documented runtime was supplied and the render then passed. This was an invocation error, not a scientific or slide-content mismatch. The package-level differences and private render hashes are recorded in the clean-clone evidence. The saved presentation's exact-step cutoff, editable content, previous native PowerPoint opening and rendered inspection evidence remain preserved. The original six Phase 1 figures and five Phase 2 figures match the validated catalog. The analytical figure budget remains unchanged.

## Scientific findings and limits

The cohort and principal results remain in the [README](../README.md), [executive summary](../reports/Phase_2_Summary.pdf), [presentation](../reports/Executive_Walkthrough.pptx) and [frozen aggregate results](../reports/tables/part_c/results/model_summary.csv). Approved-only fitting underpredicted simulated-rejected outcomes. The primary estimated-IPW Brier contrast is -4.3674199313101236e-05, with paired interval [-5.3420502618377711e-05, -3.4554283085207783e-05]. Its improvement is 4.37% of the registered practical threshold of 0.001. The statistically supported improvement is practically small. Fuzzy augmentation did not support its registered improvement hypothesis. The hard cutoff creates zero true support that finite estimated weights cannot repair.

This is retrospective simulation among accepted loans. Historical feature and outcome availability remain incompletely verified. Repeated borrowers cannot be identified reliably. The evaluation period was previously reported. Charge-off among resolved loans is not a fixed-horizon default probability. Estimated propensities may be misspecified and hidden selection remains. No causal benefit, business saving, production readiness or genuine rejected-applicant risk estimate is established. No FICO affiliation or endorsement is implied. Prospective validation and independently observed outcomes require new authorized data.

## Privacy, preservation and release scope

The [history audit](../reports/tables/part_g/history.json) covers all reachable source commits and unique tracked blob versions, including notebook text outputs, PDF text and metadata, PNG metadata, presentation XML and embedded worksheets. It screens private paths, credential-shaped text, row-level fields, private notes, raw archives, trained-model formats and oversized files. No sensitive or unauthorized content was detected. The final evidence commit receives an additional read-only history audit in the closeout handoff. This scoped review is not a guarantee against every possible secret encoding or image content.

Release verification passed for 210 allowlisted files. All 180 local document links resolve. After closeout evidence preparation, the complete suite passed again: 106 passed, 253 warnings in 26.81s. Whitespace validation passed. Original Atlas files, both raw archives, frozen scientific source and prior evidence remain unchanged. Ignored private notes, raw scratch, predictions and fitted real-data models stay outside Git. [Tests](../reports/tables/part_g/tests.json), [CI equivalent](../reports/tables/part_g/ci.json), [link checks](../reports/tables/part_g/links.json) and [implementation commit history](../reports/tables/part_g/commit_history.json) provide the trail. The final evidence commit follows the tested implementation without changing scientific code or results. Its exact hash is reported in the handoff and available through `git rev-parse HEAD`.

## Licensing and publication decisions

Read [data use and licensing](DATA_USE.md). Source distribution metadata states CC0, with historical upstream provenance and third-party-rights limitations retained. No raw data or third-party paper is included. The owner has not selected a software license. No license was selected by this release preparation. Final publication approval and any software licensing choice remain owner decisions.

Suggested repository description: **Reproducible credit-risk research on population selection, selective labels and scorecard calibration using chronological LendingClub experiments.**

Only after explicit publication approval, substitute the intended GitHub owner and run:

```sh
gh repo create OWNER/creditrisk-atlas-experiments --public --description "Reproducible credit-risk research on population selection, selective labels and scorecard calibration using chronological LendingClub experiments."
git remote add origin https://github.com/OWNER/creditrisk-atlas-experiments.git
git push -u origin phase-2
gh repo edit OWNER/creditrisk-atlas-experiments --default-branch phase-2
```

These commands are proposals only. No repository was created, no remote was added and nothing was pushed.
