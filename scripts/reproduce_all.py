"""Fresh raw reproduction in a disposable local clone, preserving committed evidence."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='private/scientific-reproduction')
    args=parser.parse_args();output=(ROOT/args.output).resolve()
    from src.notebook_reproduction import raw_directory,atlas_directory
    raw_directory();atlas_directory()
    preflight_environment=os.environ.copy()
    preflight_environment.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    subprocess.run([sys.executable,str(ROOT/'scripts/check_numerical_environment.py')],env=preflight_environment,check=True,stdout=subprocess.DEVNULL)
    if output.exists():raise FileExistsError('Choose a new private reproduction output directory')
    if not output.is_relative_to(ROOT/'private'):raise ValueError('Reproduction output must remain under ignored private/')
    output.mkdir(parents=True);start=time.monotonic()
    work=output/'checkout'
    # No network is used. Remove the automatically created local origin immediately.
    subprocess.run(['git','clone','--no-hardlinks','--single-branch','--branch','phase-2',str(ROOT),str(work)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    subprocess.run(['git','remote','remove','origin'],cwd=work,check=True)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True).strip()
    environment=os.environ.copy();environment.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    with (output/'execution.log').open('w') as log:
        subprocess.run([sys.executable,'scripts/reproduce_notebooks.py'],cwd=work,env=environment,stdout=log,stderr=log,check=True)
    results={}
    for number in ['01','02','03']:
        evidence=work/'reports/tables/part_d'
        results[number]=dict(execution=json.loads((evidence/('execution_'+number+'.json')).read_text()),
                             reproduction=json.loads((evidence/('notebook'+number+'_reproduction.json')).read_text()))
    # Original committed reports and notebook source remain in the parent clone.
    record=dict(status='PASS',source_commit=commit,elapsed_seconds=time.monotonic()-start,
                raw_reproduction=True,cached_model_substitution=False,notebooks=results,
                metadata_changes='Runtime and execution metadata occur only in the ignored reproduction checkout',
                external_remote=False)
    (output/'validation.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
