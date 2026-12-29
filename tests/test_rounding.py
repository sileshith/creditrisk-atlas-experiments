"""Regression checks using published aggregate counts, not borrower records."""
from decimal import Decimal, localcontext
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_differences_use_counts_when_saved_shares_are_rounded(tmp_path):
    spec = importlib.util.spec_from_file_location('report_builder', ROOT / 'scripts/build_report.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.T = tmp_path
    bands = pd.read_csv(ROOT / 'reports/tables/band_distributions.csv', dtype={'year': str, 'band': str})
    module.export_band_differences(bands)
    output = pd.read_csv(tmp_path / 'band_differences_by_year.csv', dtype={'year': str, 'band': str})
    evidence = pd.read_csv(ROOT / 'reports/tables/phase1_rounding_investigation.csv')
    with localcontext() as ctx:
        ctx.prec = 70
        for _, row in evidence.iterrows():
            actual = output.iloc[int(row.row_index)]
            exact = 100 * (Decimal(int(row.rejected_count)) / Decimal(int(row.rejected_denominator)) - Decimal(int(row.accepted_count)) / Decimal(int(row.accepted_denominator)))
            # Half a unit in the final ten-significant-digit serialized output.
            bound = Decimal(5) * Decimal(10) ** (abs(exact).adjusted() - 10)
            assert abs(Decimal(str(actual.rejected_minus_accepted_pp)) - exact) <= bound
