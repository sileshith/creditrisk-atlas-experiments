# Research release readiness

The proposed repository name is `creditrisk-atlas-experiments`, separate from the preserved original CreditRisk Atlas repository. Publication requires the owner's explicit final approval. No remote repository or push is authorized by this report.

## Gates

| Part | Verified scope | Evidence |
|---|---|---|
| A | Fresh installation and independent archive reconciliation, explained rounding corrections | [Gate A](PART_A_VALIDATION.md) |
| B | Exact cohort, membership and chronological periods | [Gate B](PART_B_COHORT_BRIDGE.md) |
| Method audit | Original implementation, governance, notebook interpretations and limitations | [Audit](ATLAS_METHOD_AUDIT.md) |
| C | Registered experiment, leakage tests and independent metrics and uncertainty | [Gate C](PART_C_RESULTS.md) |
| D | Fresh-kernel raw notebook reproduction and controlled visual reporting | [Part D](PART_D_NOTEBOOKS.md) |
| E | Documentation, claim reconciliation and executive PDF | [Part E evidence](../reports/tables/part_e/validation.json) |
| F | Editable presentation and authorized exact-step correction | [Correction evidence](../reports/tables/part_f/correction.json) |
| G | Release implementation and final isolated clean-clone verification | [Current release evidence](../reports/tables/part_g/validation.json) |

The machine-readable release record distinguishes completed local checks from the final clean-clone execution. It must not be interpreted as passed until every required final check has completed. GitHub Actions remains unverified remotely until an actual hosted run occurs.

## Scientific result and scope

The frozen cohort and principal results remain in the [README](../README.md), [executive summary](../reports/Phase_2_Summary.pdf), [presentation](../reports/Executive_Walkthrough.pptx) and [independently verified result tables](../reports/tables/part_c/results/model_summary.csv). Approved-only scorecards underpredicted mock-rejected outcomes. Estimated weighting improved the primary Brier endpoint by much less than the registered practical threshold. Fuzzy augmentation did not support its improvement hypothesis. The hard-cutoff diagnostic violates positivity, so finite estimated weights cannot establish performance in an unsupported population.

The experiment is retrospective simulation among accepted loans. Historical feature and outcome availability remain incompletely verified, repeated borrowers cannot be identified reliably, and the evaluation period was previously reported. Charge-off among resolved loans is not a fixed-horizon default probability. No causal benefit, business saving, production readiness or genuine rejected-applicant risk estimate is established.

## Release checks

The [history audit](../reports/tables/part_g/history.json) covers all reachable commits and unique tracked blob versions, including notebook text outputs, PDF text and metadata, PNG metadata, PowerPoint XML and embedded worksheets. Row-level fields, serialized model formats, archives, private paths, credential-shaped text, private notes and oversized files are screened. No history is rewritten. This is a scoped automated and repository-level review, not a guarantee that every possible secret encoding or image can be recognized.

The [test output](../reports/tables/part_g/tests.json), [local CI equivalent](../reports/tables/part_g/ci.json), [clean-clone evidence](../reports/tables/part_g/clean_clone.json), [link checks](../reports/tables/part_g/links.json) and [implementation history](../reports/tables/part_g/commit_history.json) provide the operational trail. Original files and raw archive hashes remain preservation requirements. Frozen numerical outputs must match exactly. Runtime and notebook execution metadata are reported separately from scientific results.

## Open decisions

Read [data use and licensing](DATA_USE.md). The source distribution states CC0, with historical upstream provenance limitations retained. No raw data or third-party paper is proposed for redistribution. The owner has not selected a software license. Prospective data access and stronger outcome-timing validation remain research decisions. Final publication approval is required even after technical checks pass.

Suggested repository description: **Reproducible credit-risk research on population selection, selective labels and scorecard calibration using chronological LendingClub experiments.**

After final publication approval, commands can be prepared for creating a separate repository and pushing `phase-2`. No such commands are executed during release validation, and no remote is configured in the working project.
