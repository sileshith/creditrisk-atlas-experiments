"""Phase-aware figure presence, byte preservation and budget validation."""
import hashlib
from pathlib import Path

PHASE1=(
    '01_record_counts.png','02_dti.png','03_employment.png',
    '04_overlap.png','05_coverage.png','06_score_availability.png',
)
PART_C=('p2c_01_selection.png','p2c_02_corrections.png','p2c_03_group_rates.png')
PART_B=('p2b_01_cohort.png','p2b_02_populations.png')
MAX_NEW_PHASE2=6


def validate_figures(directory,catalog):
    directory=Path(directory)
    if catalog['phase1']!=list(PHASE1) or catalog['part_c']!=list(PART_C):
        raise AssertionError('Figure catalog does not match explicitly authorized names')
    if catalog['maximum_new_phase2_figures']!=MAX_NEW_PHASE2:
        raise AssertionError('Phase 2 maximum must remain six new figures')
    part_d=catalog.get('version')==2
    if part_d:
        if catalog.get('part_b')!=list(PART_B) or catalog.get('part_d_authorized_new_phase2_figures')!=5:
            raise AssertionError('Part D requires exactly five explicitly authorized Phase 2 figures')
    expected=set(PHASE1)|set(PART_C)|(set(PART_B) if part_d else set())
    if set(catalog['sha256'])!=expected:
        raise AssertionError('Incomplete or unauthorized preservation fingerprint catalog')
    actual={p.name for p in directory.iterdir()}
    missing_old=set(PHASE1)-actual
    if missing_old:raise AssertionError('Missing required Phase 1 figures: '+str(sorted(missing_old)))
    new=actual-set(PHASE1)
    if len(new)>MAX_NEW_PHASE2:raise AssertionError('Phase 2 figure budget exceeded')
    missing_new=set(PART_C)-actual
    if missing_new:raise AssertionError('Missing required Part C figures: '+str(sorted(missing_new)))
    if part_d and set(PART_B)-actual:raise AssertionError('Missing required Part B figures')
    if actual!=expected:raise AssertionError('Unauthorized extra figures: '+str(sorted(actual-expected)))
    for name in sorted(expected):
        p=directory/name
        if p.is_symlink() or not p.is_file():raise AssertionError('Nonregular figure artifact: '+name)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=catalog['sha256'][name]:
            raise AssertionError('Previously validated figure content changed: '+name)
    return {'phase1_figures':len(PHASE1),'part_c_figures':len(PART_C),'new_phase2_figures':len(new),'maximum_new_phase2_figures':MAX_NEW_PHASE2,'all_required_contents_preserved':True}
