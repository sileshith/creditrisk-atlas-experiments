# Reproduction and validation

Use Python 3.13.5 and `requirements-release.txt`. That file includes the unchanged scientific dependency closure from `requirements-audit.txt` and `requirements-lock.txt`, plus the pinned YAML parser used for release checks. Earlier comments in the historical base lock describe its original creation, not the subsequently verified fresh installations. Package versions are recorded with each validation run. Set numerical thread counts to one for the registered local reproduction.

## Authorized inputs

Obtain `accepted_2007_to_2018Q4.csv.gz` and `rejected_2007_to_2018Q4.csv.gz` from Nathan George's [Kaggle distribution](https://www.kaggle.com/datasets/wordsforthewise/lending-club), using your own authorized access and the source's applicable terms. Keep the compressed files unchanged. Expected SHA-256 values are in [archive audit evidence](../reports/tables/archive_audit.json). No raw archive is downloaded by this repository or its CI workflow.

Set `ATLAS_READ_ONLY_DIR` to an authorized, preserved original CreditRisk Atlas reference installation. Public source is at [CreditRisk Atlas](https://github.com/sileshith/credit-risk-atlas). Exact membership and feature checks additionally need its saved `data/processed/splits` partitions, `reports/public/tables/split_design.json`, protocol and other artifacts listed by relative name in the [preservation manifest](../reports/tables/part_d/baseline.json). Public source alone does not supply every private reference artifact. Obtain the required reference installation from the project owner through an authorized private channel. Never commit that reference bundle here. No original Atlas workflow is run with write access to that installation.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-release.txt
export LENDINGCLUB_DATA_DIR="path/to/authorized-compressed-archives"
export ATLAS_READ_ONLY_DIR="path/to/read-only-atlas-reference"
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
python scripts/reproduce_all.py
```

The final command starts all scientific reproduction. It creates an ignored local execution checkout, runs all three notebooks in fresh kernels from raw data, and checks regenerated aggregates against frozen results. It does not load cached fitted models as substitutes for fitting. Its local clone has its automatically created local origin removed immediately. No external remote or network data connection is created. Runtime metadata and executed notebook copies stay in the ignored execution checkout, preserving the committed scientific evidence and historical validation files. Choose a new `--output private/another-run` for each repetition. Missing archives or references raise explicit errors before fitting.

The original measured notebook runtimes and their environment are linked in the README. The final isolated-environment verification records its own installation, test and execution times separately. Installation and full scientific reproduction require substantially more resources than synthetic CI checks. Exact numerical agreement is required. Cross-platform byte identity of notebook metadata, image rendering or PowerPoint package identifiers is not promised. No mismatch in a frozen numerical table, fitted packet or bootstrap array may be silently accepted.

## Tests and CI

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
```

That complete suite includes read-only original Atlas fixture imports and preservation checks when the authorized references and archives are available. PDF text checks require Poppler's `pdftotext`, `pdfinfo` and `pdftoppm`. Linux needs its normal OpenMP runtime for LightGBM. macOS installations may need the matching OpenMP library for the installed wheel.

`python scripts/ci_checks.py` is the locally executable equivalent of [.github/workflows/validate.yml](../.github/workflows/validate.yml). CI runs labeled synthetic data and saved aggregate/document/presentation checks without raw archives. It intentionally excludes external-reference fixture modules and the preservation test that requires raw archives. Those remain required in the complete local suite. Checkout fetches full history for frozen-commit checks and privacy scanning. Action revisions and Python dependencies are pinned. The workflow has read-only repository permission and does not retain checkout credentials. A local pass does not mean GitHub Actions has run remotely.

## Reporting without scientific fitting

Use the existing documentation generator only in a disposable reporting checkout. `python scripts/build_parte_report.py` generates the README, explanation, validation document and executive PDF from saved aggregate evidence. `python scripts/build_partf_data.py` prepares presentation content without opening individual records or fitted models. `scripts/build_partf.mjs` generates the editable presentation using the installed presentation skill and bundled Artifact Tool runtime. Configure `RUNTIME_NODE`, `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON`, `RUNTIME_BIN_DIR` and `PRESENTATION_SKILL_DIR` for that installation, then syntax-check and execute the JavaScript builder with that Node executable. This proprietary bundled authoring runtime is separate from the Python scientific requirements and is not installed by pip or CI.

The saved PowerPoint can be verified without that authoring runtime using its independent Python checker, embedded worksheets and exported previews. Native PowerPoint and LibreOffice can render differently. The cutoff explicitly disables smoothing and uses an exact vertical step. Presentation XML, coordinates and numerical evidence receive automated checks. Human rendering review remains necessary after visual edits. The authoring tool's native import and structural checks do not substitute for numerical validation.

```sh
python scripts/verify_release.py
python scripts/audit_release_history.py
python scripts/verify_partf.py
git diff --check
```

The Part F verifier also checks external preservation when those private references are available. It does not refit models. Its raw-free deck and reconciliation functions are tested separately in CI. Keep all scientific scratch, row-level records, predictions and fitted models under ignored `private/`, ignored data locations or external temporary storage. The release allowlist rejects additional public files rather than assuming an untracked model is safe.
