"""Labeled made-up byte fixtures test missing, altered and extra figures."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import pytest
from src.figure_validation import PHASE1,PART_C,validate_figures

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def made_up_figures(tmp_path):
    names=list(PHASE1)+list(PART_C)
    hashes={}
    for name in names:
        content=('explicitly made-up test bytes: '+name).encode()
        (tmp_path/name).write_bytes(content)
        hashes[name]=hashlib.sha256(content).hexdigest()
    return tmp_path,dict(phase1=list(PHASE1),part_c=list(PART_C),maximum_new_phase2_figures=6,sha256=hashes)


def test_authorized_set_and_independent_phase_budget(made_up_figures):
    directory,catalog=made_up_figures
    result=validate_figures(directory,catalog)
    assert result['phase1_figures']==6 and result['part_c_figures']==3
    assert result['new_phase2_figures']==3 and result['maximum_new_phase2_figures']==6


@pytest.mark.parametrize('name',list(PHASE1)+list(PART_C))
def test_missing_required_figure_rejected(made_up_figures,name):
    directory,catalog=made_up_figures
    (directory/name).unlink()
    with pytest.raises(AssertionError,match='Missing required'):validate_figures(directory,catalog)


@pytest.mark.parametrize('name',[PHASE1[0],PART_C[0]])
def test_altered_content_rejected(made_up_figures,name):
    directory,catalog=made_up_figures
    (directory/name).write_bytes(b'different made-up bytes')
    with pytest.raises(AssertionError,match='content changed'):validate_figures(directory,catalog)


@pytest.mark.parametrize('extra',['unapproved.png','unapproved.svg','unapproved.pdf'])
def test_unauthorized_extra_rejected(made_up_figures,extra):
    directory,catalog=made_up_figures
    (directory/extra).write_bytes(b'not an authorized figure')
    with pytest.raises(AssertionError,match='Unauthorized extra'):validate_figures(directory,catalog)


def test_new_phase2_budget_is_separately_enforced(made_up_figures):
    directory,catalog=made_up_figures
    for i in range(4):(directory/f'extra_{i}.png').write_bytes(b'made-up budget control')
    with pytest.raises(AssertionError,match='budget exceeded'):validate_figures(directory,catalog)


def test_catalog_cannot_relax_names_or_budget(made_up_figures):
    directory,catalog=made_up_figures
    changed=copy.deepcopy(catalog);changed['maximum_new_phase2_figures']=7
    with pytest.raises(AssertionError,match='maximum must remain six'):validate_figures(directory,changed)
    changed=copy.deepcopy(catalog);changed['part_c'].append('unapproved.png')
    with pytest.raises(AssertionError,match='explicitly authorized names'):validate_figures(directory,changed)


def test_original_figure_fingerprints_match_validated_git_baseline():
    catalog=json.loads((ROOT/'reports/tables/part_c/figure_validation.json').read_text())
    assert catalog['phase1_reference_commit']=='6afbe520b541e421f6bd1a91ef2aaaffe9476c08'
    for name in PHASE1:
        data=subprocess.check_output(['git','show',catalog['phase1_reference_commit']+':reports/figures/'+name],cwd=ROOT)
        assert hashlib.sha256(data).hexdigest()==catalog['sha256'][name]
    # Gate C figure bytes remain preserved in Git after authorized visual revisions.
    for name in PART_C:
        data=subprocess.check_output(['git','show','38d305f2da9bfa4347ac94ef65f0ada9d86224f7:reports/figures/'+name],cwd=ROOT)
        assert hashlib.sha256(data).hexdigest()==catalog['sha256'][name]
    current=json.loads((ROOT/'reports/tables/part_d/figure_validation.json').read_text())
    assert all(current['sha256'][name]==catalog['sha256'][name] for name in PHASE1)
    assert current['gate_c_figure_sha256']=={name:catalog['sha256'][name] for name in PART_C}
    validate_figures(ROOT/'reports/figures',current)
