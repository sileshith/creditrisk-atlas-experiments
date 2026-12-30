# Part D: reproducible notebook narrative

Part D starts from independently verified Gate C commit `38d305f2da9bfa4347ac94ef65f0ada9d86224f7`. This closeout covers the three notebooks, five authorized Phase 2 figures and private interview preparation. Part E and Part F remain outside this authorization.

## Run from the original compressed files

Install the pinned Phase 1 dependencies and audit/model dependencies in `requirements-lock.txt` and `requirements-audit.txt`. Use that Python environment for both the orchestration process and its fresh kernels. Set `LENDINGCLUB_DATA_DIR` to a private directory containing `accepted_2007_to_2018Q4.csv.gz` and `rejected_2007_to_2018Q4.csv.gz`. Set `ATLAS_READ_ONLY_DIR` if the original Atlas project is not the sibling `credit-risk-atlas` directory. Do not move private records into the repository.

Run from the project root, using the pinned interpreter:

```sh
python -m src.partd_visuals
python scripts/execute_partd_notebooks.py 01_archive_comparison.ipynb
python scripts/execute_partd_notebooks.py 02_cohort_bridge.ipynb
python scripts/execute_partd_notebooks.py 03_mock_rejection_experiment.ipynb
python scripts/verify_partd_release.py
python scripts/verify_release.py --working-tree
git diff --check
```

Each notebook also runs interactively top to bottom. Kernel startup needs local communication ports. The execution helper chooses the same interpreter as its parent, creates an isolated kernel specification and uses a new kernel for every notebook. Raw analysis writes only to newly created private temporary directories. Notebook 03 repeats all real fitting using the frozen registered implementation, including all twenty seeds and 1,000 paired bootstrap draws. It can take tens of minutes. Existing frozen results are never replaced. Byte inequality or a changed configuration hash stops execution.

The portable baseline manifest also retains relative-path fingerprints of the 191 original Atlas files, both raw archives and 34 prior evidence files. The closeout verifier does not require a previous temporary model cache. An optional private Gate C run can supply an additional cache-preservation check.

The archive and bridge reproduction require both compressed files. The experimental loader itself reads only eligible accepted loans. Raw ingestion is separate from model-development access. It may read final status for eligibility and the outcome vault, while selected-model development receives approved outcomes only. Final labels open only after the global lock. Missing files produce explicit errors naming the required input, without publishing private locations.

## Notebook and evidence map

| Notebook | Research question | Reproduction evidence | Protected content |
|---|---|---|---|
| [01 Archive comparison](../notebooks/01_archive_comparison.ipynb) | How do accepted loans and rejected applications differ in recorded fields and coverage? | [Ten aggregate outputs](../reports/tables/part_d/notebook01_reproduction.json) | Existing analyses, corrected count-based percentage-point differences and six unchanged Phase 1 figures |
| [02 Cohort bridge](../notebooks/02_cohort_bridge.ipynb) | How do date and eligibility boundaries change the population? | [Five CSVs and split/hash checks](../reports/tables/part_d/notebook02_reproduction.json) | Exact cohort, distributions and chronological membership evidence |
| [03 Mock rejection](../notebooks/03_mock_rejection_experiment.ipynb) | Do the registered correction methods improve simulated-rejected prediction? | [Twelve numerical tables, configuration and bootstrap checks](../reports/tables/part_d/notebook03_reproduction.json) | Frozen Part C implementation, settings, learned configurations and results |

The narrative explains each substantive display's question, measured finding, practical interpretation and limitations. Manual examples are explicitly made up. They do not enter experimental computations. Notebook 03 ends with Applications in credit scoring. Reusable analysis and orchestration stay in `src`.

## Controlled visual reporting

The [prospective amendment](PART_D_REPORTING_AMENDMENT.md) preceded rendering. The [figure catalog](../reports/tables/part_d/figure_validation.json) records exact authorized filenames, the six protected Phase 1 hashes, three original Gate C hashes and five current Phase 2 hashes. The Gate C images remain available byte for byte in the baseline Git commit. The historical Gate C catalog and failed-test evidence remain unchanged.

Only two new complementary cohort figures are added. The three Part C images are visual refinements generated from unchanged aggregates. There are five Phase 2 figures, leaving one unused place under the master's limit of six. An unapproved sixth figure is still rejected until separately authorized. The validator requires exact content hashes as well as exact names.

| Figure | Evidence and interpretation | Limitation |
|---|---|---|
| `p2b_01_cohort.png` | Eligibility funnel, excluded cases, five date windows, cohort shares and analytical roles | Retrospective issue dates do not establish historical outcome maturity |
| `p2b_02_populations.png` | DTI is the main population comparison, with employment coding warning and explicit valid, missing and invalid denominators | Units and timing differ between loans and applications, without causal or rejected-repayment inference |
| `p2c_01_selection.png` | Locked formula curves, conditional hidden FICO, exact hard cutoff, empirical period rates, overlap and weight stability | Estimated overlap and finite weights cannot restore zero true support |
| `p2c_02_corrections.png` | All four methods, correctly reversed benchmark contrasts, paired intervals, practical threshold and common-scale magnification | Tiny improvements are not practical gains, and deterministic accounting is not twenty independent seeds |
| `p2c_03_group_rates.png` | Supported seed-1001 calibration bins, identity line and seed-mean predicted/observed group rates | Evaluation is descriptive, without final-period recalibration or genuine rejected outcomes |

The [visual inventory](../reports/tables/part_d/visual_inventory.csv) and [inspection record](../reports/tables/part_d/visual_inspection.json) record source evidence, scope and rendered-size checks. Inspection uses local 1,100-pixel notebook, 1,200-pixel GitHub-style and 1,600 by 900 presentation-fit previews. It does not upload to GitHub or create the future executive presentation. Counts and supported-bin sizes remain visible at those scales. Detailed tables can be viewed at native resolution.

## Scientific interpretation and limitations

Part D adds no new scientific finding. Approved-only fitting loses accuracy relative to the all-loan benchmark in both smooth scenarios. IPW's primary improvement is statistically supported but much smaller than the registered practical threshold. Fuzzy's improvement hypothesis is unsupported. Frozen maps and matching regularization preserve a stationary solution when the source probabilities are unclipped, because fractional labels add no independent observed outcome information. Different registered C choices and numerical tolerance explain departures recorded in the existing diagnostics.

Hard-cutoff underprediction illustrates a support problem among simulated rejections inside accepted loans. It does not measure genuine rejected risk. Hidden FICO remains outside both scorecards and estimated propensity. Chronological evaluation remains retrospective, on a previously reported period. Exact historical feature availability, outcome maturity and repeated-borrower identity remain incompletely established. Month-block uncertainty does not represent every future lending environment. No production, affiliation or causal business-benefit claim is made.

The expanded interview guide is ignored under `private/`. It covers a 30-second introduction, two-minute walkthrough, manual examples, all four hypotheses, eight questions, stationary fuzzy behavior, uncertainty and prospective improvements. It is excluded from the release. Existing public AI-assistance disclosure is preserved.

## Validation closeout

Complete measured runtimes, dependency versions and preservation results are recorded in [Part D validation](../reports/tables/part_d/validation.json). Full automated output is retained in [test evidence](../reports/tables/part_d/tests.json). The original failed global PNG-count evidence from Gate C is untouched. A Part D runner import issue occurred after a successful numerical reproduction during initial execution. The helper import was corrected without changing analytical code or comparisons, and successful fresh executions are required for closeout.

Independent review and explicit approval are required before Part E. Nothing is pushed and no remote is added.

## Measured closeout results

All three notebooks completed in fresh kernels with zero error outputs. Runtimes below are separate notebook durations, not their sum as wall time.

| Notebook | Executed code cells | Byte-identical raw-derived tables | Raw reproduction seconds | Complete execution seconds |
|---|---:|---:|---:|---:|
| 01_archive_comparison.ipynb | 8 | 10 | 132.16 | 137.39 |
| 02_cohort_bridge.ipynb | 4 | 5 | 273.66 | 278.75 |
| 03_mock_rejection_experiment.ipynb | 9 | 12 | 1921.99 | 1925.95 |

- Automated suite: 66 passed, 253 warnings in 24.70s. No tests skipped.
- Release: Release-scope check passed: 135 allowlisted files. Executed aggregate notebook, no raw/row-level artifacts or detected private paths.
- Whitespace checks passed.
- Frozen scientific and prior evidence fingerprints unchanged: 66. Original Atlas files unchanged: 191. Raw archives unchanged: 2. Prior evidence files unchanged: 34.
- Configuration packets matched: 41. Private bootstrap arrays byte-identical: 492. Independent maximum absolute metric discrepancy: 5.2735593669694936e-16.
- The original seven Phase 1 analytical cells and all their outputs are unchanged. All six original figures are byte-identical. Five Phase 2 figures passed the fifteen-view rendering inspection.
- Private scratch locations for independent review are recorded in ignored `private/PART_D_REPRODUCTION_LOCATIONS.json`. Interview notes are also ignored. No trained real-data models, predictions, individual records or private absolute paths enter the release.

No numerical reproduction mismatch remains. Reproduction uses the recorded pinned environment and the preserved original Atlas references. Cross-platform byte identity is not claimed. Historical, selective-label and previously evaluated holdout limitations remain. Independent Part D review is pending.
