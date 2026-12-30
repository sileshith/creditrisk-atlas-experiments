"""Release configuration and explicitly labeled made-up privacy fixtures."""
import json
from pathlib import Path
import re
import subprocess
import sys
import yaml
import pytest
from scripts.verify_release import private_text

ROOT=Path(__file__).resolve().parents[1]


def test_workflow_is_raw_free_read_only_and_pinned():
    workflow=yaml.load((ROOT/'.github/workflows/validate.yml').read_text(),Loader=yaml.BaseLoader)
    assert set(workflow['on'])=={'push','pull_request','workflow_dispatch'}
    assert workflow['permissions']=={'contents':'read'}
    job=workflow['jobs']['validate'];assert job['timeout-minutes']=='20'
    actions=[s['uses'] for s in job['steps'] if 'uses' in s]
    assert len(actions)==2 and all(re.fullmatch(r'actions/[a-z-]+@[0-9a-f]{40}',a) for a in actions)
    checkout=next(s for s in job['steps'] if s.get('uses','').startswith('actions/checkout'))
    assert checkout['with']=={'fetch-depth':'0','persist-credentials':'false'}
    assert job['steps'][-1]['run']=='python scripts/ci_checks.py'
    assert not any('LENDINGCLUB_DATA_DIR' in str(s) or 'kaggle' in str(s).lower() for s in job['steps'])


def test_complete_release_dependency_pins():
    visited=set();pins={}
    def read(name):
        if name in visited:return
        visited.add(name)
        for line in (ROOT/name).read_text().splitlines():
            if not line or line.startswith('#'):continue
            if line.startswith('-r '):read(line[3:]);continue
            assert re.fullmatch(r'[A-Za-z0-9_.-]+==[0-9][A-Za-z0-9_.-]*',line)
            package,version=line.split('==');assert package not in pins or pins[package]==version;pins[package]=version
    read('requirements-release.txt')
    assert {'numpy','pandas','scikit-learn','scipy','joblib','nbclient','pytest','PyYAML'}<=set(pins)


def test_made_up_private_paths_and_credentials_are_rejected():
    assert private_text(('/'+'home'+'/'+'made_up_person'+'/'+'file').encode())
    assert private_text(('ghp_'+'x'*30).encode())
    assert not private_text(b'Made-up aggregate: population,count\nall,10\n')


def test_all_scientific_scratch_locations_are_ignored():
    for name in ['private/fixture.npy','private/fixture.pkl','private/FICO_INTERVIEW_NOTES.md',
                 'data/fixture.parquet','.venv/fixture.npy','fixture.csv.gz','fixture.joblib']:
        subprocess.run(['git','check-ignore','--quiet',name],cwd=ROOT,check=True)


def test_new_reproduction_command_requires_authorized_raw_files(monkeypatch,tmp_path):
    from src.notebook_reproduction import raw_directory
    monkeypatch.setenv('LENDINGCLUB_DATA_DIR',str(tmp_path))
    with pytest.raises(FileNotFoundError,match='Missing required raw archives'):raw_directory()
    source=(ROOT/'scripts/reproduce_all.py').read_text()
    assert "'scripts/reproduce_notebooks.py'" in source
    assert "'cached_model_substitution'" not in source or 'cached_model_substitution=False' in source
