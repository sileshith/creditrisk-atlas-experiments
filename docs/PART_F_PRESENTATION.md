# Executive presentation validation

Part F summarizes the independently reviewed experiment. It adds an editable [executive walkthrough](../reports/Executive_Walkthrough.pptx), speaker notes and rendered slide previews. It does not reopen model development. Part G requires separate authorization.

The approved parent is `d5402ce4b7a6baeb12855737578d6641b35aefd1` on `phase-2`. The [preflight](../reports/tables/part_f/preflight.json) records the clean tree, absent remote, existing tests, document reconciliation, release scope and preservation checks before authoring.

## Presentation and evidence

| Slide | Message | Frozen source | Render |
|---|---|---|---|
| 1 | Research question and short answer | Preregistration and hypothesis results | [Opening](../reports/previews/executive/slide-1.png) |
| 2 | Approval decisions determine observed outcomes | Atlas audit and verified selective-label reference | [Missing outcomes](../reports/previews/executive/slide-2.png) |
| 3 | Cohort boundaries and chronological periods | Cohort funnel and audited split counts | [Cohort](../reports/previews/executive/slide-3.png) |
| 4 | DTI composition differs across populations | Cohort-bridge distribution counts and valid denominators | [Composition](../reports/previews/executive/slide-4.png) |
| 5 | Mock selection and the scorecard comparison | Registered formulas and locked training parameters | [Design](../reports/previews/executive/slide-5.png) |
| 6 | Small weighting gains and unsupported fuzzy hypothesis | Saved paired Brier contrasts and group sizes | [Results](../reports/previews/executive/slide-6.png) |
| 7 | Probability underprediction and interpretation limits | Calibrated model summaries | [Calibration](../reports/previews/executive/slide-7.png) |
| 8 | Prospective validation before policy interpretation | Audit gaps and registered limitations | [Next steps](../reports/previews/executive/slide-8.png) |

The [content snapshot](../reports/tables/part_f/content.json), [claim bindings](../reports/tables/part_f/numerical_claims.json), [independent reconciliation](../reports/tables/part_f/numerical_reconciliation.csv) and [validation record](../reports/tables/part_f/validation.json) provide the arithmetic trail. Bindings include absolute Brier reference values used to check the comparisons as well as values displayed on slides. Design quantities, dates and uncertainty labels receive separate source checks.

The independent verifier reads aggregate CSV and JSON files using decimal arithmetic. It does not call the authoring calculations or production metric functions. It reconstructs DTI shares from integer counts and valid denominators, reverses benchmark contrasts and interval endpoints, recreates conditional selection curves from locked parameters, and checks chart caches against embedded worksheets. Named text objects bind counts, dates and annotations to their intended exhibits. Axis checks reject clipping of required points or interval endpoints.

## Prospective reporting decisions

This is a presentation-only transformation. Native charts and text reproduce the validated cohort, population, selection, Brier and group-rate exhibits. Existing analytical figures remain byte-identical. Slide previews are presentation renders, outside the analytical figure directory. The existing figure catalog and research figure budget remain unchanged.

PowerPoint worksheet snapshots use twelve significant digits for chart coordinates and formula curves. The largest coordinate-rounding bound over the plotted selection-index range is five trillionths. Displayed Brier differences and endpoints use eight decimal places, with a maximum rounding error of five billionths. Probability-rate graphics use the displayed two-decimal percentage values, with at most 0.005 percentage points of rounding. The underlying scientific tables retain their original precision. No statistical tolerance or experimental quantity changed.

The full-scale Brier view includes the idealized benchmark and the practical threshold. A separately labeled magnified view shows the correction differences on comparable scales across scenarios. The approved-only reference is zero. The deterministic stress test retains its own accounting rather than implying independent repeated selections. Smooth conditional curves are formula-derived, not empirical approval rates. The hard cutoff includes the locked boundary and its immediate right-hand limit.

The exact requested subtitle retains its final period. This is a user-required wording exception to the presentation helper's default heading-punctuation preference. All other authored headings follow the master writing rules. Workbook fonts and source notes were added without changing chart data. Initial draft-export issues and rendered-layout corrections remain in ignored private build logs. No original failed-test history was modified.

## Checks and reproduction

Run the numerical, package and preservation checks with the pinned project interpreter:

```bash
python scripts/verify_partf.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
python scripts/verify_release.py
git diff --check
```

The authoring workflow first runs `scripts/build_partf_data.py`, then syntax-checks and executes `scripts/build_partf.mjs`. It uses the bundled Artifact Tool runtime described by the installed presentation skill. Configure `RUNTIME_NODE`, `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON`, `RUNTIME_BIN_DIR` and `PRESENTATION_SKILL_DIR` for that installation. The builder reads saved aggregates only, creates a private draft, validates a separate output and copies the validated deck to the requested report path. `scripts/style_partf_workbooks.py` styles new embedded worksheets and adds source notes without changing data cells. Rebuilding does not require raw records or fitted models.

The [test output](../reports/tables/part_f/tests.json) retains the complete suite result. New labeled corruption controls cover missing slides, missing notes, altered text counts, changed chart values, clipped intervals, unregistered numeric prose and private paths in notes or embedded workbooks. Existing assertions remain intact. The release allowlist adds only the approved presentation, reporting sources, validation evidence and previews. Privacy scanning now also covers JavaScript reporting sources and PowerPoint XML relationships.

The [rendering record](../reports/tables/part_f/rendering.json) records final hashes, manual slide inspection and application checks. Every slide was rendered with the bundled LibreOffice renderer and reviewed at presentation size. The deck was also opened directly in Microsoft PowerPoint, with its native notes available. An earlier automated PowerPoint PDF-export attempt timed out at file access. The successful renders do not depend on that export. Automated package and text-fit checks complement visual inspection, but do not prove identical rendering on every platform.

## Preserved scope and remaining limits

The [baseline hashes](../reports/tables/part_f/baseline.json) protect every previously tracked file except the explicitly authorized README link, its generation source and the extended release verifier. The checker also verifies original Atlas files, both raw archives, the figure catalog and all prior document claims. Private interview notes remain ignored. No real-data models were fitted, no original workflow was changed, and no remote was added or used.

The presentation preserves the distinction between simulated rejection among accepted loans and genuine rejected applications. Historical feature availability and outcome maturity remain incompletely established. Repeated borrowers cannot be reliably identified. The evaluation period has already been reported. Outcomes are retrospective resolved-loan charge-off, not a fixed-horizon default probability. Estimated propensities may be misspecified, and finite weights cannot restore zero support. The results do not establish causal effects, business savings, production readiness or FICO affiliation.

Charts, source worksheets, text and diagrams are editable. They are reporting snapshots rather than live links to upstream CSV files. Editing their contents requires renewed numerical validation, including annotations. Cross-platform rendering and an actual interview rehearsal remain sensible final user checks. Software licensing and prospective outcome access remain open decisions.

## Independent-audit correction

The [correction record](../reports/tables/part_f/correction.json) preserves the prior baseline and explains the prospectively authorized changes. The funnel is explicitly schematic. Probability-series smoothing is disabled. The hard cutoff uses a duplicate boundary coordinate and a vertical step, verified in PowerPoint and independently from chart XML and embedded data. The new threshold annotation uses unrounded frozen evidence. The reduced chart-coordinate count reflects the exact step representation and changes no scientific result. The previous versions remain in Git.
