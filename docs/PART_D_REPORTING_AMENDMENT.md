# Part D prospective reporting amendment

Authorization starts from Gate C commit `38d305f2da9bfa4347ac94ef65f0ada9d86224f7` on `phase-2`. This amendment is recorded before rendering revised figures or running notebook reproduction.

The scientific design, implementation in `src/partc`, preregistration, learned configurations, outcomes, seeds, metric definitions, tolerances and numerical evidence remain frozen. Fresh raw-data runs use the registered implementation and must reproduce the saved aggregate tables exactly. A mismatch stops closeout. New code outside the experimental package orchestrates reproduction and presents saved aggregates only.

The six Phase 1 figures remain byte-identical. The three Gate C figures may be refined for communication. Their original bytes remain in the Gate C commit and their SHA-256 fingerprints remain in `reports/tables/part_c/figure_validation.json`. The baseline inventory in `reports/tables/part_d/baseline.json` records the protected files before changes. The final Part D catalog records both old and new figure hashes.

Only two additional figures are authorized: `p2b_01_cohort.png` and `p2b_02_populations.png`. Together with the three refined Part C figures this makes five Phase 2 figures. Validation requires these exact names, protects all six Phase 1 hashes, checks the approved revised hashes and independently retains the master limit of six. Historical Gate C evidence and failed-test output are retained without alteration.

Notebook execution may update execution metadata and outputs in notebook 01 while preserving its original analyses and figures. Notebooks 02 and 03 start from raw files through `LENDINGCLUB_DATA_DIR`. Intermediate records, fitted models, logs and predictions stay in private temporary storage. Published reproduction evidence contains aggregate checks, hashes and runtimes only.

This is a reporting amendment, not an experimental amendment. Part E and Part F remain unauthorized. No README executive-summary rewrite or presentation work is included.

## Final authorized figure hash ledger

The original hashes were captured before rendering. The new hashes below close that ledger after visual inspection. All three original images remain in the Gate C commit. The machine-readable authority is the [Part D catalog](../reports/tables/part_d/figure_validation.json).

p2c_01_selection.png

- Gate C: `db121c4f7612376e216bfe1be09a94198304f15f1c858ab43894af5b9d95c817`
- Part D: `0e2e0149e45e18141341cb5016ec58c63f7ff3789e36fb749c1293632b183dc0`

p2c_02_corrections.png

- Gate C: `4058849fcf737ecce26d490288abce5e1fce45e8cea04490227c1413508c7802`
- Part D: `cf1f336da0f79bea0cb4831a122c817fdad58b037a3fd82c86b4351c7cf7fb6e`

p2c_03_group_rates.png

- Gate C: `1f44371793ac7b79f4287647941e02c36d7fc2175221f8ba91acc494369c1e65`
- Part D: `9a3df4048c72d597ab5612fea54952fcb538e04cff9925febbe715ddb4d5c258`
