"""Explicit opt-in scientific reproduction. Not used during Part E generation."""
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
NAMES=('01_archive_comparison.ipynb','02_cohort_bridge.ipynb','03_mock_rejection_experiment.ipynb')

def main():
    for name in NAMES:
        subprocess.run([sys.executable,str(ROOT/'scripts/execute_partd_notebooks.py'),name],cwd=ROOT,check=True)

if __name__=='__main__':main()
