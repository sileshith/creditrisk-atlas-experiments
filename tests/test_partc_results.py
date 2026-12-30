"""Aggregate end-to-end accounting checks, separate from model fixtures."""
from pathlib import Path
import importlib.util
import pytest


def test_full_registered_results_and_prior_evidence():
    root=Path(__file__).resolve().parents[1]
    if not (root/'reports/tables/part_c/results/metrics.csv').exists():pytest.skip('Real evaluation has not run yet')
    spec=importlib.util.spec_from_file_location('partc_release_checks',root/'scripts/verify_partc_release.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    # The main suite is invoked from the project root in both repository and clone.
    result=module.check_results()
    assert result['complete_configurations']==60 and result['scorecard_group_rows']==720
