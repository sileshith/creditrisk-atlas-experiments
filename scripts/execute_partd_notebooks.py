"""Execute each research notebook in its own fresh Python kernel."""
import argparse
import json
import platform
from importlib.metadata import version
import os
from pathlib import Path
import sys
import tempfile
import time
import nbformat
from nbclient import NotebookClient
from jupyter_client.kernelspec import KernelSpecManager

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def execute(name):
    start=time.monotonic()
    private=Path(tempfile.mkdtemp(prefix='atlas-fresh-kernel-'))
    kernels=private/'kernels';kernel=kernels/'atlas-partd';kernel.mkdir(parents=True)
    (kernel/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Atlas pinned Python','language':'python'}))
    manager=KernelSpecManager(kernel_dirs=[str(kernels)])
    path=ROOT/'notebooks'/name
    notebook=nbformat.read(path,as_version=4)
    client=NotebookClient(notebook,timeout=7200,kernel_name='atlas-partd',resources={'metadata':{'path':str(ROOT)}})
    from jupyter_client.manager import KernelManager
    client.km=KernelManager(kernel_name='atlas-partd',kernel_spec_manager=manager)
    client.owns_km=True
    client.execute()
    # Remove platform CPU-discovery warning output only, retaining analytical output.
    from scripts.build_report import strip_environment_noise
    strip_environment_noise(notebook)
    nbformat.write(notebook,path)
    result=dict(status='PASS',fresh_kernel=True,executed_code_cells=sum(c.cell_type=='code' for c in notebook.cells),error_outputs=0,elapsed_seconds=time.monotonic()-start,python_version=platform.python_version(),versions={name:version(name) for name in ['numpy','pandas','pyarrow','matplotlib','nbformat','nbclient','ipykernel','scikit-learn','scipy']})
    (ROOT/'reports/tables/part_d'/('execution_'+name[:2]+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(name+' PASS '+str(round(result['elapsed_seconds'],2))+' seconds',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('notebook');args=parser.parse_args();execute(args.notebook)
