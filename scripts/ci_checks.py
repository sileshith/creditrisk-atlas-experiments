"""Run synthetic fixtures and saved aggregate checks without raw archives."""
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
TESTS=['test_phase1.py','test_rounding.py','test_cohort_bridge.py','test_partc.py',
       'test_partc_results.py','test_figure_validation.py','test_partd.py','test_parte.py',
       'test_partf.py','test_partg.py','test_numerical_environment.py']


def main():
    environment=os.environ.copy()
    for key in ['LENDINGCLUB_DATA_DIR','ATLAS_READ_ONLY_DIR']:environment.pop(key,None)
    environment.update(PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    # This integration test hashes externally supplied originals and raw archives.
    # It remains mandatory in the complete local suite, outside raw-free CI.
    subprocess.run([sys.executable,'-m','pytest','-q',*[str(ROOT/'tests'/name) for name in TESTS],
                    '-k','not test_phase_f_has_no_scientific_changes_and_private_notes_stay_ignored'],
                   cwd=ROOT,env=environment,check=True)
    subprocess.run([sys.executable,'scripts/verify_release.py'],cwd=ROOT,env=environment,check=True)
    subprocess.run([sys.executable,'scripts/audit_release_history.py'],cwd=ROOT,env=environment,check=True)


if __name__=='__main__':main()
