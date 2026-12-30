"""Reconstruct immutable required Conda builds and hash-locked pip overlays."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--prefix',required=True,type=Path)
    p.add_argument('--cache',required=True,type=Path)
    p.add_argument('--conda',default='conda')
    p.add_argument('--record',type=Path)
    a=p.parse_args();prefix=a.prefix.resolve();cache=a.cache.resolve()
    if prefix.exists():raise FileExistsError('Reference environment prefix must be new')
    conda=shutil.which(a.conda)
    if not conda:raise FileNotFoundError('Install Conda and provide its executable with --conda')
    manifest=json.loads((ROOT/'environments/reference-osx-64.json').read_text())
    env=os.environ.copy();env.update(CONDA_PKGS_DIRS=str(cache),CONDA_ENVS_PATH=str(cache/'envs'),
        PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    # Refuse incompatible inherited settings rather than silently changing a solver environment.
    for name in ['OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','PYTHONHASHSEED']:
        if env.get(name) is not None:raise ValueError('Unset '+name+' for the recorded reference environment')
    start=time.monotonic()
    subprocess.run([conda,'create','--prefix',str(prefix),'--file',str(ROOT/'environments/reference-osx-64.explicit.txt'),
                    '--no-default-packages','--yes'],env=env,check=True)
    verified=[]
    for row in manifest['conda_packages']:
        archive=cache/row['url'].rsplit('/',1)[-1]
        if not archive.is_file() or hashlib.sha256(archive.read_bytes()).hexdigest()!=row['sha256']:
            raise AssertionError('Conda archive SHA-256 mismatch: '+row['name'])
        verified.append(row['name'])
    python=prefix/'bin/python'
    subprocess.run([str(python),'-m','pip','install','--no-deps','--require-hashes','-r',
                    str(ROOT/'environments/reference-osx-64.pip.txt')],env=env,check=True)
    subprocess.run([str(python),'-m','pip','check'],env=env,check=True)
    subprocess.run([str(python),str(ROOT/'scripts/check_numerical_environment.py')],env=env,check=True)
    record=dict(status='PASS',elapsed_seconds=time.monotonic()-start,conda_archives_verified=len(verified),
                pip_artifacts_verified=len(manifest['pip_overlay']),
                manifest_sha256=hashlib.sha256((ROOT/'environments/reference-osx-64.json').read_bytes()).hexdigest(),
                existing_reference_environment_modified=False)
    if a.record:a.record.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
