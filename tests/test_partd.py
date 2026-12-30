"""Part D invariants and explicitly made-up teaching/control fixtures."""
import copy
import hashlib
import json
from pathlib import Path
import pytest
from src.figure_validation import PHASE1,PART_B,PART_C,validate_figures
from src.notebook_reproduction import raw_directory,exact_tables
ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def made_up_partd(tmp_path):
    names=list(PHASE1)+list(PART_C)+list(PART_B)
    for name in names:(tmp_path/name).write_bytes(('Made-up figure bytes '+name).encode())
    catalog=dict(version=2,phase1=list(PHASE1),part_c=list(PART_C),part_b=list(PART_B),maximum_new_phase2_figures=6,part_d_authorized_new_phase2_figures=5,sha256={n:hashlib.sha256((tmp_path/n).read_bytes()).hexdigest() for n in names})
    return tmp_path,catalog


def test_partd_requires_exactly_five_new_figures(made_up_partd):
    directory,catalog=made_up_partd
    assert validate_figures(directory,catalog)['new_phase2_figures']==5
    changed=copy.deepcopy(catalog);changed['part_b'].append('extra.png')
    with pytest.raises(AssertionError,match='exactly five'):validate_figures(directory,changed)

@pytest.mark.parametrize('name',list(PART_B)+list(PART_C)+[PHASE1[0]])
def test_partd_missing_or_altered_required_content(made_up_partd,name):
    directory,catalog=made_up_partd
    original=(directory/name).read_bytes();(directory/name).write_bytes(b'Made-up alteration')
    with pytest.raises(AssertionError,match='content changed'):validate_figures(directory,catalog)
    (directory/name).write_bytes(original);(directory/name).unlink()
    with pytest.raises(AssertionError,match='Missing required'):validate_figures(directory,catalog)


def test_optional_sixth_figure_still_requires_explicit_authorization(made_up_partd):
    directory,catalog=made_up_partd
    (directory/'unapproved_sixth.png').write_bytes(b'Made-up extra')
    with pytest.raises(AssertionError,match='Unauthorized extra'):validate_figures(directory,catalog)
    (directory/'unapproved_seventh.png').write_bytes(b'Made-up extra')
    with pytest.raises(AssertionError,match='budget exceeded'):validate_figures(directory,catalog)


def test_missing_raw_inputs_fail_clearly(monkeypatch,tmp_path):
    monkeypatch.delenv('LENDINGCLUB_DATA_DIR',raising=False)
    with pytest.raises(RuntimeError,match='Set LENDINGCLUB_DATA_DIR'):raw_directory()
    monkeypatch.setenv('LENDINGCLUB_DATA_DIR',str(tmp_path))
    with pytest.raises(FileNotFoundError,match='Missing required raw archives'):raw_directory()


def test_byte_comparison_detects_even_small_change(tmp_path):
    a=tmp_path/'a';b=tmp_path/'b';a.mkdir();b.mkdir()
    (a/'x.csv').write_text('value\n0.1\n');(b/'x.csv').write_text('value\n0.1\n')
    assert exact_tables(a,b,['x.csv'])[0]['byte_identical']
    (b/'x.csv').write_text('value\n0.1000000001\n')
    with pytest.raises(AssertionError,match='reproduction mismatch'):exact_tables(a,b,['x.csv'])


def test_benchmark_reverse_orientation_and_all_methods():
    import pandas as pd
    from src.partd_visuals import primary_contrasts
    c=pd.read_csv(ROOT/'reports/tables/part_c/results/seed_averaged_contrasts.csv')
    actual=primary_contrasts()
    assert len(actual)==12
    for s in ['s1','s2','hard']:
        original=c[(c.scenario==s)&(c.group=='rejected')&(c.metric=='brier')&(c.model_a==2)&(c.model_b==1)].iloc[0]
        r=actual[(actual.scenario==s)&(actual.model==1)].iloc[0]
        assert r.difference==-original['mean'] and r.lower==-original.sampling_upper and r.upper==-original.sampling_lower


def test_notebook_sources_use_raw_entrypoints_and_protected_figures():
    for number,call in [('01','reproduce_phase1'),('02','reproduce_bridge'),('03','reproduce_partc')]:
        path=next((ROOT/'notebooks').glob(number+'*.ipynb'));n=json.loads(path.read_text())
        assert any(call in ''.join(c['source']) for c in n['cells'] if c['cell_type']=='code')
    n=json.loads((ROOT/'notebooks/03_mock_rejection_experiment.ipynb').read_text())
    assert ''.join(n['cells'][-1]['source']).startswith('## Applications in credit scoring')
