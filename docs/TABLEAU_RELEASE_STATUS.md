# Tableau release status

The three CreditRisk Atlas dashboards were published on Tableau Public on December 30, 2026, using the owner-approved decorated edition of the v49 workbook.

- [1 of 3: Archive Overview](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ArchiveOverview)
- [2 of 3: Portfolio Risk](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/PortfolioRisk)
- [3 of 3: Model Validation](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ModelValidation)

The numbered edition (v50) replaced that workbook at the same addresses on December 31, 2026. It numbers the headings, orders the tabs and opens on Archive Overview.

## Published workbook

| Item | Value |
|---|---|
| Workbook SHA-256 | `d8214d49491d09f517ca74671ead64d5d8c86bf1d59e288924b622272bd0672e` |
| Archive Overview preview | `057df049da8354843e670a763069bb3acfcbbc3ae84597b27a2ab5bb96eecda5` |
| Portfolio Risk preview | `3338e857bf5b4706f6466d62e5ab2e687ed0f67db3babdc69788494b813657d0` |
| Model Validation preview | `db74c8988e60df0272845e160b250d4a24c13a5249fc6ae3e339764cc8a2d407` |

The previews in [reports/tableau](../reports/tableau) are native Tableau image exports at 3840 x 2160. The workbook contains 11 aggregate extracts. They are byte-identical to those in the accepted plain v49 workbook. The decorated edition changes title text styling, accent marks and background colors only. The numbered edition changes only the three dashboard headings, tab order, opening page and visibility of the 39 supporting worksheets. Neither edition changes a calculation, filter, threshold or model result. The packaged workbook contains no borrower-level records, credentials or private file paths.

## What was tested

The table records observations on the decorated v49 workbook. For v50, a structural comparison found identical data sources, extracts, worksheets and actions. Native exports of all three dashboards match the v49 previews pixel for pixel outside the heading bar. On the public website, all three v50 pages load without an account. Tab navigation, the term filter, benchmark selection and map selection returned the expected values. Interactive controls were not retested by hand on v50 in Tableau Desktop.

| Environment | Observed behavior |
|---|---|
| Tableau Desktop 2026.3.1 | Saved defaults on reopening; map single and multiple selection; geography, purpose and income filters; all five segment modes, including scrolling to the last category; year, measure and amount controls; the empty Archive state and its restoration; model dropdown and benchmark selection; tooltips; Presentation Mode and laptop-size access |
| Tableau Public Desktop 2026.1.0 | A copy in a separate folder opened without conversion or sign-in; representative map, filter, segment, year, term, measure, amount, model, tooltip and navigation checks |
| Tableau Public website | All three pages load without an account; map selection, tooltips, term filter, benchmark selection and model list respond with the expected values |

Selecting one loan term across all years was observed on the public website for this edition. The earlier Tableau Desktop evidence for that case comes from the accepted term-filter review. The ten-model numerical review was completed on earlier accepted checkpoints and was not repeated, because the extracts and calculations are unchanged.

## Known display limitations

- Larger sample circles in the calibration size legend are cropped. Labels and values remain readable.
- Loan Purpose and Employment Length have more categories than fit at once. Scroll within the chart to see the rest.
- In small browser windows the dashboards scale down. Use the full-screen control for comfortable reading.
- The cause of an earlier, no longer observed, runtime discrepancy remains undetermined. Later checks reconcile the current workbook with its sources, but they do not explain that event.

## Preserved scientific evidence

The original Atlas repository, frozen results, model probabilities and thresholds remain authoritative. No model was refit for this release. The original ten-model benchmark and the Phase 2 four-scorecard experiment remain separate.

Notebook edits are limited to Markdown explanations, individually approved wording or mathematical formatting changes, and code comments. Executable statements, outputs and execution metadata are verified against the baseline commit in the [editorial authorization record](../reports/tables/tableau_release/editorial_authorization.json). The numerical claim ledger keeps every historical binding; two added claims count the documented Protocol A and Protocol B features. The README dashboard summaries add 30 individually approved claims, each bound to [reference values](../reports/tables/tableau_release/dashboard_reference_values.json) recomputed from the original project's aggregate tables.

Both release walkthrough decks use the same dashboard images as the README. A later editorial pass corrected outdated status wording in the technical deck, linked the previews to the live dashboards and adjusted axis labels and plot alignment on two executive slides. Chart data and reported results did not change.

Phase 3 research is deferred. The [technical walkthrough](INTERVIEW_REVIEW.md) explains how to read the results.
