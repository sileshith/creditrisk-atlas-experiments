# Tableau release status

The three CreditRisk Atlas dashboards were published on Tableau Public on December 30, 2026, using the owner-approved decorated edition of the v49 workbook.

- [Portfolio Risk](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/PortfolioRisk)
- [Archive Overview](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ArchiveOverview)
- [Model Validation](https://public.tableau.com/app/profile/sileshi.hirpa1285/viz/CreditRiskAtlas/ModelValidation)

## Published workbook

| Item | Value |
|---|---|
| Workbook SHA-256 | `1b7c6fbb6302f24e7b4116b5f87a50b80d31cbef7250948bd3d3c34f70e7c3a1` |
| Portfolio Risk preview | `cbe5d44f86e3f53a37b72a131553dd7ae18e8dd84061eba2f84348222d9f2c5e` |
| Archive Overview preview | `b8ff8118a787b275bb7054309712af205bd53ce9e375bab22bd44d95517b8758` |
| Model Validation preview | `4f2375bb552e40d8cc2bef365f6b1c8bf6669b5fe107223916e6cd707564e645` |

The previews in [reports/tableau](../reports/tableau) are native Tableau image exports at 3840 x 2160. The workbook contains 11 aggregate extracts. They are byte-identical to those in the accepted plain v49 workbook. The decorated edition changes title text styling, accent marks and background colors only. It does not change a calculation, filter, threshold or model result. The packaged workbook contains no borrower-level records, credentials or private file paths.

## What was tested

Observations were made on the exact decorated workbook unless stated otherwise.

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

Notebook additions are Markdown explanations only. Original cells, code, outputs and execution metadata are verified against the baseline commit in the [editorial authorization record](../reports/tables/tableau_release/editorial_authorization.json). The numerical claim ledger keeps every historical binding; two added claims count the documented Protocol A and Protocol B features. The README dashboard summaries add 30 individually approved claims, each bound to [reference values](../reports/tables/tableau_release/dashboard_reference_values.json) recomputed from the original project's aggregate tables.

Both release walkthrough decks use the same dashboard images as the README. A later editorial pass corrected outdated status wording in the technical deck, linked the previews to the live dashboards and adjusted axis labels and plot alignment on two executive slides. Chart data and reported results did not change.

Phase 3 research is deferred. The [technical walkthrough](INTERVIEW_REVIEW.md) explains how to read the results.
