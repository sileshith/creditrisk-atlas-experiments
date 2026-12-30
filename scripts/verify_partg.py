"""Read-only release concordance and original scientific evidence preservation."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--external-preservation',action='store_true');args=parser.parse_args()
    from scripts.verify_parte import verify_claims,E,numeric_coverage,check_links,pdf_structure
    from scripts.verify_partf import validate_deck,reconcile,preserve
    from src.figure_validation import validate_figures
    claims=verify_claims(json.loads((E/'numerical_claims.json').read_text()))
    for name in ['README.md','docs/EXPLAIN.md','docs/VALIDATION.md']:numeric_coverage(ROOT/name)
    links=[]
    for path in [ROOT/'README.md',*sorted((ROOT/'docs').glob('*.md'))]:links.extend(check_links(path))
    baseline=json.loads((ROOT/'reports/tables/part_g/baseline.json').read_text())
    for name,expected in baseline['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,'Protected release baseline changed: '+name
    figures=validate_figures(ROOT/'reports/figures',json.loads((ROOT/'reports/tables/part_d/figure_validation.json').read_text()))
    result=dict(status='PASS',prior_documentation_claims=len(claims),presentation_bindings=len(reconcile()),
                presentation=validate_deck(),pdf=pdf_structure(),figures=figures,
                local_link_checks=sum(r['kind']!='external_reference' for r in links),
                protected_release_baseline_files=len(baseline['sha256']),links=links)
    if args.external_preservation:result['external_preservation']=preserve()
    assert not subprocess.check_output(['git','remote'],cwd=ROOT,text=True).strip()
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
