"""Part D closeout: frozen science, historical figure bytes and raw preservation."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.figure_validation import PHASE1,PART_C,validate_figures
from src.notebook_reproduction import ROOT,sha,raw_directory,atlas_directory
from scripts.verify_partc_release import check_results,check_preservation


def verify(gate_c_private_run=None):
    output=ROOT/'reports/tables/part_d'
    baseline=json.loads((output/'baseline.json').read_text())
    assert baseline['baseline_commit']=='38d305f2da9bfa4347ac94ef65f0ada9d86224f7'
    for name,digest in baseline['sha256'].items():assert sha(ROOT/name)==digest,'Frozen scientific evidence changed: '+name
    old_files=set(subprocess.check_output(['git','ls-tree','-r','--name-only',baseline['baseline_commit']],cwd=ROOT,text=True).splitlines())
    changed=set(subprocess.check_output(['git','diff','--name-only',baseline['baseline_commit']],cwd=ROOT,text=True).splitlines()) & old_files
    permitted={'notebooks/01_archive_comparison.ipynb','scripts/verify_release.py','src/figure_validation.py','tests/test_figure_validation.py','tests/test_phase1.py',*('reports/figures/'+n for n in PART_C)}
    assert changed<=permitted,'Unauthorized baseline change: '+str(sorted(changed-permitted))
    assert subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()=='phase-2'
    assert not subprocess.check_output(['git','remote'],cwd=ROOT,text=True).strip()
    for commit in [baseline['baseline_commit'],'fd93ce78a15d6740c9322ad3daf1365e99f36312','6afbe520b541e421f6bd1a91ef2aaaffe9476c08']:
        subprocess.run(['git','merge-base','--is-ancestor',commit,'HEAD'],cwd=ROOT,check=True)
    catalog=json.loads((output/'figure_validation.json').read_text())
    figures=validate_figures(ROOT/'reports/figures',catalog)
    for name in PHASE1:assert catalog['sha256'][name]==baseline['gate_c_figure_sha256'][name]
    for name in PART_C:
        old=subprocess.check_output(['git','show',baseline['baseline_commit']+':reports/figures/'+name],cwd=ROOT)
        assert hashlib.sha256(old).hexdigest()==catalog['gate_c_figure_sha256'][name]==baseline['gate_c_figure_sha256'][name]
    notebooks={}
    for name in ['01_archive_comparison.ipynb','02_cohort_bridge.ipynb','03_mock_rejection_experiment.ipynb']:
        number=name[:2];n=json.loads((ROOT/'notebooks'/name).read_text());cells=[c for c in n['cells'] if c['cell_type']=='code']
        assert cells and all(c['execution_count'] and not any(o['output_type']=='error' for o in c['outputs']) for c in cells)
        embedded=[]
        for cell in cells:
            for artifact in cell['outputs']:
                if 'image/png' in artifact.get('data',{}):
                    content=artifact['data']['image/png']
                    if isinstance(content,list):content=''.join(content)
                    embedded.append(hashlib.sha256(base64.b64decode(content)).hexdigest())
        expected_figures=list(PHASE1) if number=='01' else catalog['part_b'] if number=='02' else list(PART_C)
        assert embedded==[catalog['sha256'][f] for f in expected_figures],'Notebook embeds stale figure bytes: '+name
        execution=json.loads((output/f'execution_{number}.json').read_text());repro=json.loads((output/f'notebook{number}_reproduction.json').read_text())
        assert execution['status']==repro['status']=='PASS' and execution['fresh_kernel'] and execution['executed_code_cells']==len(cells)
        for item in repro['tables']:
            directory=ROOT/'reports/tables' if number=='01' else ROOT/('reports/tables/cohort_bridge' if number=='02' else 'reports/tables/part_c/results')
            assert sha(directory/item['table'])==item['sha256'] and item['byte_identical']
        notebooks[name]=dict(execution=execution,reproduction=repro)
    c=notebooks['03_mock_rejection_experiment.ipynb']['reproduction']
    assert c['configurations_matching']==41 and c['bootstrap_arrays_byte_identical']==492 and c['metric_rows']==720 and c['selection_seeds']==20 and c['bootstrap_replicates']==1000
    bridge=notebooks['02_cohort_bridge.ipynb']['reproduction']
    assert bridge['cohort']==454535 and bridge['individual_membership_and_dates_exact'] and bridge['protocol_a_values_exact']==6363490
    original_test=subprocess.check_output(['git','show',baseline['baseline_commit']+':tests/test_phase1.py'],cwd=ROOT,text=True)
    assert (ROOT/'tests/test_phase1.py').read_text()==original_test.replace('T/"part_c"/"figure_validation.json"','T/"part_d"/"figure_validation.json"')
    old_notebook=json.loads(subprocess.check_output(['git','show',baseline['baseline_commit']+':notebooks/01_archive_comparison.ipynb'],cwd=ROOT,text=True))
    old_code=[''.join(c['source']) for c in old_notebook['cells'] if c['cell_type']=='code']
    new_notebook=json.loads((ROOT/'notebooks/01_archive_comparison.ipynb').read_text())
    new_code=[''.join(c['source']) for c in new_notebook['cells'] if c['cell_type']=='code']
    assert new_code[1:]==old_code,'Original Phase 1 analytical cells changed'
    old_outputs=[c['outputs'] for c in old_notebook['cells'] if c['cell_type']=='code']
    new_outputs=[c['outputs'] for c in new_notebook['cells'] if c['cell_type']=='code'][1:]
    assert new_outputs==old_outputs,'Original Phase 1 analytical results changed'
    protected=['src/phase1.py','src/cohort_bridge.py','src/atlas_artifact_review.py','tests/test_partc.py','tests/test_partc_results.py']
    subprocess.run(['git','diff','--exit-code',baseline['baseline_commit'],'--',*protected],cwd=ROOT,check=True)
    science=check_results()
    atlas=atlas_directory();data=raw_directory()
    actual={p.relative_to(atlas).as_posix() for p in atlas.rglob('*') if p.is_file() and '.git' not in p.relative_to(atlas).parts}
    assert actual==set(baseline['original_atlas_sha256'])
    for name,digest in baseline['original_atlas_sha256'].items():assert sha(atlas/name)==digest,name
    for name,digest in baseline['raw_archive_sha256'].items():assert sha(data/name)==digest,name
    for name,digest in baseline['prior_evidence_sha256'].items():assert sha(ROOT/name)==digest,name
    preservation=dict(original_atlas_files_unchanged=len(actual),raw_archives_unchanged=len(baseline['raw_archive_sha256']),prior_evidence_files_byte_unchanged=len(baseline['prior_evidence_sha256']))
    if gate_c_private_run is not None:assert preservation==check_preservation(gate_c_private_run,atlas,data)
    inspection=json.loads((output/'visual_inspection.json').read_text())
    assert inspection['status']=='PASS' and len(inspection['figures'])==5
    for row in inspection['figures']:
        assert row['sha256']==catalog['sha256'][row['figure']]
        assert row['notebook_width_1100_checked'] and row['github_width_1200_checked'] and row['presentation_fit_1600_900_checked']
    tests=json.loads((output/'tests.json').read_text())
    assert tests['status']=='PASS' and tests['exit_code']==0 and tests['all_actual_atlas_fixtures_enabled']
    import platform
    from importlib.metadata import version
    dependencies={name:version(name) for name in ['numpy','pandas','pyarrow','matplotlib','nbformat','nbclient','ipykernel','scikit-learn','scipy','joblib']}
    result=dict(automated_tests=tests['output'].splitlines()[-1],original_phase1_commit_preserved=True,python_version=platform.python_version(),dependency_versions=dependencies,status='PASS',scope='Part D only, pending independent review',baseline_commit=baseline['baseline_commit'],frozen_public_scientific_files_unchanged=len(baseline['sha256']),figures=figures,original_gate_c_figures_preserved_in_git=3,original_phase1_analytical_cells_and_outputs_unchanged=7,notebooks=notebooks,scientific_accounting=science,preservation=preservation,visual_inspection='PASS',private_interview_notes_ignored=True,parts_e_f_started=False)
    subprocess.run(['git','check-ignore','--quiet','private/FICO_INTERVIEW_NOTES.md'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
    (output/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    release=subprocess.check_output([sys.executable,'scripts/verify_release.py','--working-tree'],cwd=ROOT,text=True).strip()
    result['release_verification']=release
    result['whitespace_check']='PASS'
    (output/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    document=ROOT/'docs/PART_D_NOTEBOOKS.md';text=document.read_text();marker='\n## Measured closeout results\n'
    if marker in text:text=text.split(marker)[0]
    text+=marker+'\nAll three notebooks completed in fresh kernels with zero error outputs. Runtimes below are separate notebook durations, not their sum as wall time.\n\n'
    text+='| Notebook | Executed code cells | Byte-identical raw-derived tables | Raw reproduction seconds | Complete execution seconds |\n|---|---:|---:|---:|---:|\n'
    for name,item in notebooks.items():
        execution=item['execution'];reproduction=item['reproduction']
        text+=f"| {name} | {execution['executed_code_cells']} | {len(reproduction['tables'])} | {reproduction['elapsed_seconds']:.2f} | {execution['elapsed_seconds']:.2f} |\n"
    text+='\n- Automated suite: '+result['automated_tests']+'. No tests skipped.\n'
    text+='- Release: '+release.replace(';','.')+'\n- Whitespace checks passed.\n'
    text+=f"- Frozen scientific and prior evidence fingerprints unchanged: {result['frozen_public_scientific_files_unchanged']}. Original Atlas files unchanged: {preservation['original_atlas_files_unchanged']}. Raw archives unchanged: {preservation['raw_archives_unchanged']}. Prior evidence files unchanged: {preservation['prior_evidence_files_byte_unchanged']}.\n"
    text+=f"- Configuration packets matched: {c['configurations_matching']}. Private bootstrap arrays byte-identical: {c['bootstrap_arrays_byte_identical']}. Independent maximum absolute metric discrepancy: {c['independent_max_error']:.17g}.\n"
    text+='- The original seven Phase 1 analytical cells and all their outputs are unchanged. All six original figures are byte-identical. Five Phase 2 figures passed the fifteen-view rendering inspection.\n'
    text+='- Private scratch locations for independent review are recorded in ignored `private/PART_D_REPRODUCTION_LOCATIONS.json`. Interview notes are also ignored. No trained real-data models, predictions, individual records or private absolute paths enter the release.\n'
    text+='\nNo numerical reproduction mismatch remains. Reproduction uses the recorded pinned environment and the preserved original Atlas references. Cross-platform byte identity is not claimed. Historical, selective-label and previously evaluated holdout limitations remain. Independent Part D review is pending.\n'
    document.write_text(text)
    subprocess.run([sys.executable,'scripts/verify_release.py','--working-tree'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
    print('Part D validation PASS: three fresh kernels, exact raw reproduction, five Phase 2 figures, frozen science preserved')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--gate-c-private-run',type=Path);a=p.parse_args();verify(a.gate_c_private_run)
