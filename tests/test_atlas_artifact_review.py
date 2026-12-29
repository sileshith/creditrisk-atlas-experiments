"""Documentation regression checks on aggregates, no row-level records."""
from pathlib import Path
import os
import pandas as pd
import pytest
from src.atlas_artifact_review import build_review

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'reports/tables/atlas_method_audit'


def test_every_substantive_artifact_has_specific_interpretation():
    review=pd.read_csv(T/'notebook_artifact_review.csv')
    substantive=review[review.artifact_role.isin(['displayed_analytical','displayed_design'])]
    required=['question','population_and_periods','producer','aggregate_source','main_finding','credit_risk_implication','does_not_establish','original_interpretation','interpretation_evidence']
    assert substantive[required].notna().all().all()
    assert substantive.main_finding.str.contains(r'\d').all()
    for column in required:
        assert not substantive[column].str.contains('See adjacent|See section_question|Documentation or diagnostic display|See source aggregate',regex=True).any()
    assert set(review.original_interpretation)<= {'Adequate','Partial','Not applicable'}
    assert set(review.loc[review.artifact_role=='internal_load','cell_index_zero_based'])=={1,6}
    assert set(review.loc[review.artifact_role=='internal_load','artifact'])=={'split_design','evaluation_summary'}
    assert review.artifact.eq('cohort_summary').sum()==review.artifact.eq('partition_table').sum()==1
    assert review.loc[review.artifact_role!='internal_load',['cell_index_zero_based','artifact']].duplicated().sum()==0


def test_artifact_review_reproduces_from_saved_atlas_aggregates():
    value=os.environ.get('ATLAS_READ_ONLY_DIR')
    if not value:pytest.skip('Set ATLAS_READ_ONLY_DIR to reproduce aggregate annotations')
    review=build_review(Path(value),pd.read_csv(T/'notebook_inventory.csv'))
    saved=pd.read_csv(T/'notebook_artifact_review.csv')
    pd.testing.assert_frame_equal(review.reset_index(drop=True),saved,check_dtype=False)
    # Regression: the confusion figure must not inherit the following challenger paragraph.
    row=saved[saved.artifact=='20_confusion_matrices'].iloc[0]
    source=pd.read_csv(Path(value)/'reports/public/tables/extended_threshold_metrics.csv')
    actual=source[(source.model=='A_constant')&(source.rule=='fixed_0.5')].iloc[0]
    assert f'FN={int(actual.fn):,}' in row.main_finding
    assert 'MLP' not in row.main_finding
    # Figure uses A/B boosting income groups, whereas table also includes scorecard.
    figure=saved[saved.artifact=='23_income_monitoring'].iloc[0]
    assert 'A/B boosting income groups only' in figure.population_and_periods
