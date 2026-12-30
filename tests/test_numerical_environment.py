"""Explicitly made-up backend fixtures test preflight rejection, without real data."""
import copy
import json
from pathlib import Path
import re
import pytest
from scripts.check_numerical_environment import assess

ROOT=Path(__file__).resolve().parents[1]


def fixture():
    expected=dict(system='MadeUpOS',architecture='fixture_cpu',python='fixture_python',compiler='fixture_compiler',
        conda_packages=[dict(name='fixture_numpy',version='1.0',build='exact_build',sha256='a'*64,url='https://example.org/fixture.conda')],
        required_python_versions={'fixture_numpy':'1.0'},
        libraries=[dict(filename='fixture_blas',user_api='blas',internal_api='openblas',num_threads=16,
                        version='1.0',binary_sha256='b'*64,threading_layer='openmp',architecture='fixture_cpu')],
        compiled_modules={'fixture_math':'d'*64},required_environment={'OMP_NUM_THREADS':None})
    actual={k:expected[k] for k in ['system','architecture','python','compiler']}
    actual.update(conda_packages={'fixture_numpy':expected['conda_packages'][0]},python_versions={'fixture_numpy':'1.0'},
                  libraries=expected['libraries'],compiled_modules=expected['compiled_modules'],environment={'OMP_NUM_THREADS':None})
    return copy.deepcopy(actual),copy.deepcopy(expected)


def test_made_up_exact_reference_passes():
    actual,expected=fixture()
    assert assess(actual,expected)==[]


@pytest.mark.parametrize('defect',['backend','threads','binary','compiled_module','build','version','missing_library','extra_library','environment','architecture'])
def test_made_up_backend_defects_are_rejected(defect):
    actual,expected=fixture()
    if defect=='backend':actual['libraries'][0]['internal_api']='accelerate'
    elif defect=='threads':actual['libraries'][0]['num_threads']=1
    elif defect=='binary':actual['libraries'][0]['binary_sha256']='c'*64
    elif defect=='compiled_module':actual['compiled_modules']['fixture_math']='e'*64
    elif defect=='build':actual['conda_packages']['fixture_numpy']['build']='different_build'
    elif defect=='version':actual['python_versions']['fixture_numpy']='2.0'
    elif defect=='missing_library':actual['libraries']=[]
    elif defect=='extra_library':actual['libraries'].append(copy.deepcopy(actual['libraries'][0]))
    elif defect=='environment':actual['environment']['OMP_NUM_THREADS']='1'
    elif defect=='architecture':actual['architecture']='different_cpu'
    assert assess(actual,expected)


def test_reference_artifacts_are_immutable_and_scientific_pins_unchanged():
    manifest=json.loads((ROOT/'environments/reference-osx-64.json').read_text())
    explicit=(ROOT/'environments/reference-osx-64.explicit.txt').read_text().splitlines()
    assert explicit[1]=='@EXPLICIT'
    assert set(explicit[2:])=={r['url']+'#'+r['md5'] for r in manifest['conda_packages']}
    for row in manifest['conda_packages']:
        assert re.fullmatch('[0-9a-f]{64}',row['sha256'])
        assert row['url'].startswith(('https://conda.anaconda.org/conda-forge/','https://repo.anaconda.com/pkgs/main/'))
    for line in (ROOT/'environments/reference-osx-64.pip.txt').read_text().splitlines():
        if not line.startswith('#'):assert re.fullmatch(r'[A-Za-z0-9_.-]+==[0-9][A-Za-z0-9_.-]* --hash=sha256:[0-9a-f]{64}',line)
    for name in ['requirements-lock.txt','requirements-audit.txt','requirements-release.txt']:
        for line in (ROOT/name).read_text().splitlines():
            if line and not line.startswith(('#','-')):
                package,version=line.split('==')
                assert manifest['required_python_versions'][package]==version


def test_compatibility_preflight_precedes_expensive_reproduction():
    source=(ROOT/'scripts/reproduce_all.py').read_text()
    assert source.index('scripts/check_numerical_environment.py')<source.index('output.mkdir')<source.index("'scripts/reproduce_notebooks.py'")
