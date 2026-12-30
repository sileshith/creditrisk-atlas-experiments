"""Fail before reference fitting if numerical builds or loaded libraries differ."""
import argparse
import hashlib
import importlib
from importlib.metadata import version, PackageNotFoundError
import json
import os
from pathlib import Path
import platform
import sys

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'environments/reference-osx-64.json'


def snapshot():
    import numpy as np
    import scipy.linalg
    import sklearn.linear_model
    from threadpoolctl import threadpool_info
    np.dot(np.ones((3,3)),np.ones((3,3)))
    scipy.linalg.solve(np.eye(2),np.ones(2))
    libraries=[]
    for row in threadpool_info():
        path=Path(row['filepath'])
        libraries.append({k:v for k,v in row.items() if k!='filepath'}|{
            'filename':path.name,'binary_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    packages={}
    for path in (Path(sys.prefix)/'conda-meta').glob('*.json'):
        row=json.loads(path.read_text())
        packages[row['name']]={k:row.get(k) for k in ['version','build','sha256','url']}
    expected=json.loads(MANIFEST.read_text())
    compiled={name:hashlib.sha256(Path(importlib.import_module(name).__file__).read_bytes()).hexdigest() for name in expected['compiled_modules']}
    versions={}
    for name in expected['required_python_versions']:
        try:versions[name]=version(name)
        except PackageNotFoundError:versions[name]=None
    return dict(system=platform.system(),architecture=platform.machine(),python=sys.version,
                compiler=platform.python_compiler(),conda_packages=packages,libraries=libraries,compiled_modules=compiled,
                python_versions=versions,environment={k:os.environ.get(k) for k in expected['required_environment']})


def assess(actual,expected):
    """Pure comparison also exercised with explicitly made-up backend fixtures."""
    failures=[]
    for key in ['system','architecture','python','compiler']:
        if actual.get(key)!=expected[key]:failures.append('Reference '+key+' differs')
    for row in expected['conda_packages']:
        found=actual.get('conda_packages',{}).get(row['name'],{})
        if any(found.get(k)!=row[k] for k in ['version','build','sha256','url']):
            failures.append('Conda build/provenance differs: '+row['name'])
    for name,want in expected['required_python_versions'].items():
        if actual.get('python_versions',{}).get(name)!=want:failures.append('Python dependency differs: '+name)
    for name,want in expected['compiled_modules'].items():
        if actual.get('compiled_modules',{}).get(name)!=want:failures.append('Compiled numerical module differs: '+name)
    for row in expected['libraries']:
        matches=[r for r in actual.get('libraries',[]) if r.get('filename')==row['filename']]
        keys=['user_api','internal_api','num_threads','version','binary_sha256','threading_layer','architecture']
        if len(matches)!=1 or any(matches[0].get(k)!=row.get(k) for k in keys):
            failures.append('Loaded numerical library differs: '+row['filename'])
    if len(actual.get('libraries',[]))!=len(expected['libraries']):
        failures.append('Unexpected or missing loaded numerical library')
    for name,want in expected['required_environment'].items():
        if actual.get('environment',{}).get(name)!=want:failures.append('Thread/seed environment differs: '+name)
    return failures


def require_reference_environment():
    expected=json.loads(MANIFEST.read_text());actual=snapshot();failures=assess(actual,expected)
    if failures:
        raise RuntimeError('Incompatible exact-reference numerical environment. Use the locked osx-64 reconstruction. '
                           'Portable synthetic-fixture tests are separate. '+' | '.join(failures))
    return dict(status='PASS',manifest_sha256=hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
                architecture=actual['architecture'],libraries=actual['libraries'],
                python_versions=actual['python_versions'],environment=actual['environment'])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args()
    result=require_reference_environment()
    if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
