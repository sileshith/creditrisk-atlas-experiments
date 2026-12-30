# Prospective Gate C test correction

The user authorized this correction after independently confirming the scientific results and identifying the obsolete global PNG-count assertion. This record precedes the corrected validation run. No model refit or scientific setting change is authorized.

The original failed evidence remains byte-preserved in reports/tables/part_c/final_tests.json. It records 35 passing tests and one failure because six original Phase 1 PNGs plus three authorized Part C PNGs did not equal a global total of six.

Only the final global figure-count assertion in test_calculated_summary_and_report_notebook is replaced. Every preceding data and notebook assertion remains unchanged. The replacement requires the six explicitly named Phase 1 figures, checks their SHA-256 against the verified preregistration baseline, requires exactly the three currently authorized Part C figures, freezes their existing contents, and separately enforces a maximum of six new Phase 2 figures. All other files in the figure directory are unauthorized at this closeout.

Negative controls remove each required figure, alter existing content, introduce unauthorized PNG/SVG/PDF files, exceed the separate Phase 2 budget and attempt to relax the catalog. Controls use explicitly made-up bytes in temporary test directories. No original or Part C figure is regenerated or modified.

This changes test scope to reflect the authorized phases. It does not change statistical assertions or tolerances, experimental source, the preregistered plan, model artifacts, metrics, seeds, settings or populations. The independent preliminary review is supplied by the user and is distinguished from the automated closeout checks.

Subsequent visual storytelling, notebook creation and expanded interview preparation remain pending separate authorization. This closeout stops after Part C and its local commit.

The corrected full suite passed. Its result is retained separately in [closeout_tests.json](../reports/tables/part_c/closeout_tests.json). The original failure file was not replaced. The [figure fingerprint catalog](../reports/tables/part_c/figure_validation.json) identifies the verified baseline commit and all nine expected contents.
