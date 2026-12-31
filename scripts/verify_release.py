"""Check explicitly approved release files for scope, private paths and prose style."""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ALLOWED={
    ".gitignore","README.md","requirements-lock.txt","docs/FIELD_COMPARABILITY.md","docs/EXPLAIN.md","docs/VALIDATION.md",
    "src/phase1.py","scripts/build_report.py","scripts/verify_release.py","tests/test_phase1.py",
    "notebooks/01_archive_comparison.ipynb","reports/Phase_1_Summary.pdf",
    *("reports/figures/"+s for s in ("01_record_counts.png","02_dti.png","03_employment.png","04_overlap.png","05_coverage.png","06_score_availability.png")),
    *("reports/tables/"+s for s in ("archive_audit.json","band_distributions.csv","band_differences_by_year.csv","comparison_by_year.csv","format_and_policy_audit.csv","missingness.csv","rejected_score_availability_by_year.csv","rejected_score_eras.csv","summary_facts.json","year_counts.csv"))
}
PHASE2_PART_A = {
    "scripts/independent_phase1_check.py",
    "scripts/investigate_rounding.py",
    "tests/test_rounding.py",
    "reports/tables/phase1_rounding_investigation.csv",
    "reports/tables/phase1_numerical_changes.csv",
    "reports/tables/phase1_independent_claims.csv",
    "reports/tables/part_a_validation.json",
    "docs/PART_A_VALIDATION.md",
}
PHASE2_PART_B = {
    "src/cohort_bridge.py", "tests/test_cohort_bridge.py", "scripts/build_bridge_report.py",
    "docs/PART_B_COHORT_BRIDGE.md",
    *("reports/tables/cohort_bridge/" + name for name in (
        "gate_b.csv", "funnel.csv", "excluded_statuses.csv", "distributions.csv", "comparisons.csv", "validation.json")),
}
ATLAS_METHOD_AUDIT = {
    "docs/ATLAS_METHOD_AUDIT.md", "scripts/audit_atlas_method.py", "scripts/build_atlas_audit.py",
    "tests/test_atlas_method_audit.py", "requirements-audit.txt",
    "src/atlas_artifact_review.py", "tests/test_atlas_artifact_review.py",
    "reports/tables/atlas_method_audit/artifact_closeout.json",
    *("reports/tables/atlas_method_audit/" + name for name in (
        "periods.csv", "feature_missingness.csv", "staging_fields.csv", "notebook_inventory.csv",
        "extraction.json", "feature_governance.csv", "status.csv", "notebook_artifact_review.csv",
        "pipeline_summary.json", "fit_scope.csv", "preservation.json", "acceptance.json", "leakage_tests.json")),
}
PART_C_PREREGISTRATION = {"docs/PHASE2_PLAN.md"}
PART_C_IMPLEMENTATION = {
    "docs/PART_C_ACCESS_CLARIFICATION.md", "tests/test_partc.py", "reports/tables/part_c/prefit_tests.json",
    *("src/partc/"+name for name in ("__init__.py","core.py","data.py","metrics.py","verify.py","run.py")),
}
PART_C_RESULTS = {
    "scripts/report_partc.py", "scripts/verify_partc_release.py", "tests/test_partc_results.py", "docs/PART_C_RESULTS.md",
    "reports/tables/part_c/validation.json", "reports/tables/part_c/ingestion_evidence.json",
    "reports/tables/part_c/clean_clone.json", "reports/tables/part_c/final_tests.json",
    *("reports/figures/"+name for name in ("p2c_01_selection.png","p2c_02_corrections.png","p2c_03_group_rates.png")),
    *("reports/tables/part_c/results/"+name for name in (
        "metrics.csv","sampling_intervals.csv","paired_contrasts.csv","seed_averaged_contrasts.csv","h3.csv",
        "independent_checks.csv","propensity_diagnostics.csv","calibration_bins.csv","composition.csv",
        "accounting.csv","seed_variation.csv","fuzzy_diagnostics.csv","run_manifest.json","model_summary.csv","hypotheses.csv","composition_complete.csv")),
}
PART_C_CLOSEOUT = {
    "src/figure_validation.py", "tests/test_figure_validation.py", "docs/PART_C_TEST_CORRECTION.md",
    "reports/tables/part_c/figure_validation.json", "reports/tables/part_c/closeout_frozen_hashes.json",
    "reports/tables/part_c/closeout_tests.json", "reports/tables/part_c/frozen_verification.json",
}
PART_D_REPORTING = {
    "docs/PART_D_REPORTING_AMENDMENT.md", "docs/PART_D_NOTEBOOKS.md",
    "src/notebook_reproduction.py", "src/partd_visuals.py", "tests/test_partd.py",
    "scripts/build_partd_notebooks.py", "scripts/execute_partd_notebooks.py", "scripts/verify_partd_release.py",
    "notebooks/02_cohort_bridge.ipynb", "notebooks/03_mock_rejection_experiment.ipynb",
    "reports/figures/p2b_01_cohort.png", "reports/figures/p2b_02_populations.png",
    *("reports/tables/part_d/"+name for name in (
        "baseline.json", "figure_validation.json", "notebook01_reproduction.json", "notebook02_reproduction.json",
        "notebook03_reproduction.json", "execution_01.json", "execution_02.json", "execution_03.json",
        "visual_inventory.csv", "visual_inspection.json", "validation.json", "tests.json")),
}
PART_E_DOCUMENTATION = {
    "docs/REFERENCES.md", "src/parte_reporting.py", "scripts/build_parte_report.py",
    "scripts/reproduce_notebooks.py", "scripts/verify_parte.py", "tests/test_parte.py",
    "reports/Phase_2_Summary.pdf", "reports/previews/Phase_2_Summary_page-1.png", "reports/previews/Phase_2_Summary_page-2.png",
    *("reports/tables/part_e/"+name for name in (
        "baseline.json", "numerical_claims.json", "numerical_reconciliation.csv", "references.json",
        "rendering.json", "tests.json", "links.json", "validation.json", "development_check.json")),
}
PART_F_PRESENTATION = {
    "scripts/build_partf.mjs", "scripts/build_partf_data.py", "scripts/verify_partf.py", "scripts/style_partf_workbooks.py",
    "tests/test_partf.py", "docs/PART_F_PRESENTATION.md", "reports/Executive_Walkthrough.pptx",
    *("reports/previews/executive/slide-"+str(i)+".png" for i in range(1,9)),
    *("reports/tables/part_f/"+name for name in (
        "baseline.json", "preflight.json", "content.json", "numerical_claims.json",
        "numerical_reconciliation.csv", "validation.json", "tests.json", "rendering.json", "correction.json")),
}
PART_G_RELEASE = {
    ".gitattributes", ".github/workflows/validate.yml", "requirements-release.txt", "tests/test_partg.py",
    "environments/reference-osx-64.explicit.txt", "environments/reference-osx-64.pip.txt", "environments/reference-osx-64.json",
    "scripts/check_numerical_environment.py", "scripts/create_reference_environment.py", "tests/test_numerical_environment.py",
    "docs/NUMERICAL_ENVIRONMENT.md",
    "scripts/audit_release_history.py", "scripts/ci_checks.py", "scripts/reproduce_all.py", "scripts/verify_partg.py",
    "docs/REPRODUCIBILITY.md", "docs/DATA_USE.md", "docs/RELEASE_READINESS.md", "docs/GIT_LINE_ENDINGS.md",
    *("reports/tables/part_g/"+name for name in (
        "baseline.json", "history.json", "rights.json", "ci.json", "tests.json",
        "links.json", "clean_clone.json", "validation.json", "commit_history.json",
        "line_endings.json", "failed_clean_clone.json", "numerical_environment.json", "reference_environment_audit.json", "failed_backend_clone.json")),
}
TABLEAU_RELEASE = {
    'docs/README.md',
    'docs/ATLAS_MODEL_PROTOCOLS.md', 'docs/ATLAS_MODEL_REGISTRY.json',
    'docs/INTERVIEW_REVIEW.md', 'docs/TABLEAU_RELEASE_STATUS.md',
    'scripts/atlas_editorial_integrity.py', 'tests/test_atlas_editorial_integrity.py',
    'reports/tables/tableau_release/editorial_authorization.json',
    'reports/tables/tableau_release/dashboard_reference_values.json',
    'reports/tableau/portfolio_risk.png', 'reports/tableau/archive_overview.png',
    'reports/tableau/model_validation.png',
    'reports/Executive_Walkthrough_Release_Edition.pptx',
    'reports/CreditRisk_Atlas_Technical_Walkthrough_Release_Edition.pptx',
}
# Construct the checks without embedding any path or credential examples.
PATH=re.compile(rb"(?:[/]Users[/][^/\s]+[/]|[/]home[/][^/\s]+[/]|[A-Z]:\\\\Users\\\\|ghp_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
# One verified public academic URL contains a web-directory component that
# resembles a local home path. No general URL or filesystem exception applies.
PUBLIC_REFERENCE_URLS=("https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf",)

def private_text(data):
    for url in PUBLIC_REFERENCE_URLS:data=data.replace(url.encode(),b'[verified public reference URL]')
    return bool(PATH.search(data))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--working-tree", action="store_true")
    args = parser.parse_args()
    tracked=set(subprocess.check_output(["git","-C",str(ROOT),"ls-files","-z"]).decode().strip("\0").split("\0"))
    if args.working_tree:
        tracked.update(subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "--others", "--exclude-standard", "-z"]).decode().strip("\0").split("\0"))
        tracked.discard("")
    expected = ALLOWED | PHASE2_PART_A if tracked & PHASE2_PART_A else ALLOWED
    if tracked & PHASE2_PART_B:
        expected |= PHASE2_PART_B
    if tracked & ATLAS_METHOD_AUDIT:
        expected |= ATLAS_METHOD_AUDIT
    if tracked & PART_C_PREREGISTRATION:
        expected |= PART_C_PREREGISTRATION
    if tracked & PART_C_IMPLEMENTATION:
        expected |= PART_C_IMPLEMENTATION
    if tracked & PART_C_RESULTS:
        expected |= PART_C_RESULTS
    if tracked & PART_C_CLOSEOUT:
        expected |= PART_C_CLOSEOUT
    if tracked & PART_D_REPORTING:
        expected |= PART_D_REPORTING
    if tracked & PART_E_DOCUMENTATION:
        expected |= PART_E_DOCUMENTATION
    if tracked & PART_F_PRESENTATION:
        expected |= PART_F_PRESENTATION
    if tracked & PART_G_RELEASE:
        expected |= PART_G_RELEASE
    if tracked & TABLEAU_RELEASE:
        expected |= TABLEAU_RELEASE
    if tracked != expected:
        raise SystemExit(f"Unexpected tracked file list: extra={sorted(tracked-expected)}, missing={sorted(expected-tracked)}")
    for name in sorted(tracked):
        p=ROOT/name
        if p.is_symlink() or not p.is_file():raise SystemExit("Unexpected nonregular file: "+name)
        if p.suffix in {".md",".py",".mjs",".txt",".csv",".json",".ipynb",".yml",".yaml"} and name!="scripts/verify_release.py" and private_text(p.read_bytes()):
            raise SystemExit("Private path or secret-shaped text: "+name)
        if p.suffix in {".md", ".py", ".mjs", ".txt", ".csv", ".json", ".ipynb", ".yml", ".yaml"}:
            if chr(8212) in p.read_text():
                raise SystemExit("Em dash found, including notebook outputs: " + name)
        if p.suffix == ".pptx":
            import zipfile
            with zipfile.ZipFile(p) as archive:
                for entry in archive.namelist():
                    if entry.endswith((".xml", ".rels")):
                        data=archive.read(entry)
                        if chr(8212) in data.decode("utf-8"):
                            raise SystemExit("Em dash in PowerPoint text or notes: " + name)
                        if private_text(data):
                            raise SystemExit("Private path or credential in PowerPoint: " + name)
    nb=json.loads((ROOT/"notebooks/01_archive_comparison.ipynb").read_text())
    code=[c for c in nb["cells"] if c["cell_type"]=="code"]
    assert code and all(c["execution_count"] and not any(o["output_type"]=="error" for o in c["outputs"]) for c in code)
    if tracked & PART_D_REPORTING:
        for name in ("02_cohort_bridge.ipynb", "03_mock_rejection_experiment.ipynb"):
            notebook=json.loads((ROOT/"notebooks"/name).read_text())
            cells=[c for c in notebook["cells"] if c["cell_type"]=="code"]
            assert cells and all(c["execution_count"] and not any(o["output_type"]=="error" for o in c["outputs"]) for c in cells)
    print(f"Release-scope check passed: {len(tracked)} allowlisted files; executed aggregate notebook, no raw/row-level artifacts or detected private paths.")
if __name__=="__main__": main()
