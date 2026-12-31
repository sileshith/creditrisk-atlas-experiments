"""Independent Part E document arithmetic, links, privacy and preservation checks."""
import argparse
from collections import Counter
import csv
from decimal import Decimal,localcontext
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote,urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
E=ROOT/'reports/tables/part_e'
MARKER=re.compile(r'<!-- E:([^ ]+) -->(.*?)<!-- /E -->',re.S)
DOCS=['README.md','docs/EXPLAIN.md','docs/VALIDATION.md','docs/REFERENCES.md']


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def independent_value(spec):
    kind=spec['kind']
    if kind=='json':
        value=json.loads((ROOT/spec['file']).read_text(),parse_float=Decimal)
        for field in spec['path']:value=value[field]
        return Decimal(value) if isinstance(value,(int,float)) else value
    if kind=='test_count':
        text=independent_value(dict(kind='json',file=spec['file'],path=spec['path']))
        return Decimal(re.search(r'(\d+) passed',text).group(1))
    if kind=='csv':
        with (ROOT/spec['file']).open() as stream:
            rows=[r for r in csv.DictReader(stream) if all(r[k]==str(v) for k,v in spec['where'].items())]
        if len(rows)!=1:raise AssertionError('Claim selector must identify exactly one aggregate row')
        return Decimal(rows[0][spec['column']])
    if kind=='plan':
        text=(ROOT/spec['file']).read_text();token=spec['token']
        if not re.search(r'(?<![\d.])'+re.escape(token)+r'(?!\d|\.\d)',text):raise AssertionError('Unregistered design value')
        return Decimal(token)
    args=[independent_value(s) for s in spec['args']]
    if kind=='count':return Decimal(len(args[0]))
    if kind=='sub':return args[0]-args[1]
    if kind=='neg':return -args[0]
    if kind=='sum':return sum(args,Decimal(0))
    if kind=='percent':return args[0]*Decimal(100)
    if kind=='minutes':return args[0]/Decimal(60)
    raise AssertionError('Unknown claim source operation')


def independent_format(value,fmt):
    if fmt=='s':return str(value)
    if fmt=='n':return format(int(value),',d')
    if fmt=='pct2':return format(value*Decimal(100),'.2f')+'%'
    if fmt=='sci':return format(value,'.6g')
    return format(value,fmt)


def pdf_number_present(token,text):
    return bool(re.search(r'(?<![\d.,+-])'+re.escape(token)+r'(?!\d|[.,]\d)',text))


def verify_pdf_rows(rows,pdf):
    by_id={r['id']:r['reported'] for r in rows}
    if 'Phase_2_Summary_brier_s1_1' in by_id:
        labels=['All-loan benchmark','Approved only','Estimated IPW','Fuzzy augmentation']
        for model,label in enumerate(labels,1):
            expected=[by_id[f'Phase_2_Summary_brier_{scenario}_{model}'] for scenario in ['s1','s2','hard']]
            candidates=[re.findall(r'-?\d+\.\d+',line)[:3] for line in pdf.splitlines() if line.strip().startswith(label)]
            assert expected in candidates,'PDF scorecard/scenario association changed'
            if model!=2:
                expected=[by_id[f'Phase_2_Summary_paired_{model}_{i}'] for i in range(3)]
                assert expected in candidates,'PDF contrast direction or interval association changed'


def verify_claims(rows,overrides=None):
    overrides=overrides or {};reconciliation=[]
    assert len({r['id'] for r in rows})==len(rows)
    text_cache={}
    pdf=subprocess.check_output(['pdftotext','-layout',str(ROOT/'reports/Phase_2_Summary.pdf'),'-'],text=True).replace(chr(8722),'-')
    for row in rows:
        with localcontext() as ctx:
            ctx.prec=60;expected=independent_format(independent_value(row['spec']),row['format'])
        if row['reported']!=expected:raise AssertionError('Independent arithmetic mismatch: '+row['id'])
        name=row['document']
        if name.endswith('.pdf'):
            assert pdf_number_present(expected,pdf),'PDF claim missing: '+row['id']
        else:
            if name not in text_cache:text_cache[name]=overrides.get(name,(ROOT/name).read_text())
            found=dict(MARKER.findall(text_cache[name]))
            if found.get(row['id'])!=expected:raise AssertionError('Published claim changed: '+row['id'])
        reconciliation.append(dict(claim_id=row['id'],document=name,reported=row['reported'],independently_recomputed=expected,status='PASS',source=json.dumps(row['spec'],sort_keys=True)))
    verify_pdf_rows(rows,pdf)
    for name,text in text_cache.items():
        markers=MARKER.findall(text);expected={r['id'] for r in rows if r['document']==name}
        assert len(markers)==len({k for k,v in markers}) and {k for k,v in markers}==expected
    return reconciliation


def check_links(path,root=ROOT):
    path=Path(path);root=Path(root).resolve();rows=[]
    for is_image,target in re.findall(r'(!?)\[[^\]]*\]\(([^)]+)\)',path.read_text()):
        url=target.split()[0];parts=urlsplit(url)
        if parts.scheme:
            if is_image:raise AssertionError('README images must use relative local paths')
            rows.append(dict(document=path.name,target=url,kind='external_reference',status='registered separately'));continue
        relative=unquote(parts.path)
        actual=(path.parent/relative).resolve()
        if not actual.is_relative_to(root) or not actual.exists():raise AssertionError('Broken or nonlocal document link: '+relative)
        rows.append(dict(document=path.name,target=url,kind='image' if is_image else 'local_link',status='PASS'))
    return rows


def numeric_coverage(path):
    """Reject unregistered measured numerals, separating teaching and source metadata."""
    text=MARKER.sub(' CLAIM ',Path(path).read_text())
    text=re.sub(r'```.*?```','',text,flags=re.S)
    text=re.sub(r'`[^`]*`','',text)
    text=re.sub(r'\]\([^)]*\)',']',text)
    paragraphs=text.split('\n\n')
    text='\n\n'.join(p for p in paragraphs if not p.startswith('**Made-up teaching example:**'))
    text=re.sub(r'^\d+\.\s','',text,flags=re.M)
    text=re.sub(r'\bH[1-4]\b|\bModel [1-4]\b|\bPhase [1-2]\b',' LABEL ',text)
    # Only explicit, source-checked metadata and a standard formula are exempt.
    eligibility=(ROOT/'src/cohort_bridge.py').read_text();assert 'parsed.eq(36)' in eligibility
    text=re.sub(r'\b36-month\b',' TERM ',text)
    with (ROOT/'reports/tables/atlas_method_audit/periods.csv').open() as stream:
        periods=list(csv.DictReader(stream))
    boundaries={r[k] for r in periods for k in ['first_issue_month','last_issue_month']}
    months={name:i+1 for i,name in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
    def date_metadata(match):
        observed=f"{match[2]}-{months[match[1]]:02d}"
        assert observed in boundaries,'Unverified chronological boundary'
        return ' DATE '
    text=re.sub(r'\b('+('|'.join(months))+r') (\d{4})\b',date_metadata,text)
    text=text.replace('Gini = 2*AUC-1',' FORMULA ')
    text=text.replace('ESS = (sum weights)^2 / sum squared weights',' FORMULA ')
    found=re.findall(r'(?<![A-Za-z_])\d+(?:[.,]\d+)*(?:%?)(?![A-Za-z_])',text)
    if found:raise AssertionError('Unregistered numeric prose: '+str(sorted(set(found))))

    return dict(document=Path(path).name,unregistered_measured_numbers=0,metadata_and_formula_tokens_checked=True,made_up_examples_separately_labeled=True)


def preservation():
    baseline=json.loads((E/'baseline.json').read_text())
    from scripts.atlas_editorial_integrity import verify_baseline_file
    dispositions={name:verify_baseline_file(ROOT,name,digest) for name,digest in baseline['sha256'].items()}
    old=json.loads((ROOT/'reports/tables/part_d/baseline.json').read_text())
    import os
    atlas=Path(os.environ.get('ATLAS_READ_ONLY_DIR',str(ROOT.parent/'credit-risk-atlas')))
    data=Path(os.environ.get('LENDINGCLUB_DATA_DIR',str(Path.home()/'Downloads')))
    names={p.relative_to(atlas).as_posix() for p in atlas.rglob('*') if p.is_file() and '.git' not in p.relative_to(atlas).parts}
    assert names==set(old['original_atlas_sha256'])
    for name,digest in old['original_atlas_sha256'].items():assert sha(atlas/name)==digest,name
    for name,digest in old['raw_archive_sha256'].items():assert sha(data/name)==digest,name
    from src.figure_validation import validate_figures
    figures=validate_figures(ROOT/'reports/figures',json.loads((ROOT/'reports/tables/part_d/figure_validation.json').read_text()))
    return dict(protected_baseline_files_unchanged=sum(v=='byte_identical' for v in dispositions.values()),authorized_editorial_exceptions={n:v for n,v in dispositions.items() if v!='byte_identical'},prior_evidence_files_unchanged=sum(n.startswith('reports/tables/') for n in baseline['sha256']),original_atlas_files_unchanged=len(names),raw_archives_unchanged=len(old['raw_archive_sha256']),figures=figures,real_model_refits_in_part_e=0)


def pdf_structure():
    private=Path(tempfile.mkdtemp(prefix='atlas-parte-pdf-check-'));bbox=private/'text.html'
    subprocess.run(['pdftotext','-bbox',str(ROOT/'reports/Phase_2_Summary.pdf'),str(bbox)],check=True)
    tree=ET.parse(bbox);pages=tree.findall('.//{*}page');assert len(pages)==2
    count=0
    for page in pages:
        width=float(page.attrib['width']);height=float(page.attrib['height'])
        for word in page.findall('.//{*}word'):
            assert 0<=float(word.attrib['xMin'])<float(word.attrib['xMax'])<=width
            assert 0<=float(word.attrib['yMin'])<float(word.attrib['yMax'])<=height
            count+=1
    return dict(pages=2,extracted_words_inside_page=count,scope='Page bounds only. Manual rendered inspection separately checks overlaps and readability.')


def main():
    missing=[name for name in ['pdftotext','pdfinfo','pdftoppm'] if shutil.which(name) is None]
    if missing:raise RuntimeError('PDF validation requires Poppler tools on PATH: '+', '.join(missing))
    rows=json.loads((E/'numerical_claims.json').read_text());reconciled=verify_claims(rows)
    links=[];coverage=[]
    for name in DOCS:
        links.extend(check_links(ROOT/name))
        if name!='docs/REFERENCES.md':coverage.append(numeric_coverage(ROOT/name))
    references=json.loads((E/'references.json').read_text());assert len(references)==5 and all(r['opened'] for r in references)
    assert all(r['verified'] is True for r in references if r['type'] in ['primary_method','secondary_dictionary'])
    record=preservation();structure=pdf_structure()
    pdf_text=subprocess.check_output(['pdftotext',str(ROOT/'reports/Phase_2_Summary.pdf'),'-'],text=True)
    pdf_meta=subprocess.check_output(['pdfinfo',str(ROOT/'reports/Phase_2_Summary.pdf')],text=True)
    from scripts.verify_release import PATH
    assert not PATH.search((pdf_text+pdf_meta).encode()),'Private PDF text or metadata'
    assert chr(8212) not in pdf_text,'Em dash in extracted PDF text'
    for name in DOCS:
        text=(ROOT/name).read_text();assert chr(8212) not in text and ';' not in text and '...' not in text,name
    name_sentence='Like a geographical atlas, CreditRisk Atlas maps the landscape of credit risk through borrower populations, eligibility boundaries, risk segments, temporal changes and uncertainty in lending decisions.'
    assert (ROOT/'README.md').read_text().count(name_sentence)==1
    for name in ['private/FICO_INTERVIEW_NOTES.md','private/PART_D_REPRODUCTION_LOCATIONS.json']:
        subprocess.run(['git','check-ignore','--quiet',name],cwd=ROOT,check=True)
    assert subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()=='phase-2'
    assert not subprocess.check_output(['git','remote'],cwd=ROOT,text=True).strip()
    with (E/'numerical_reconciliation.csv').open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(reconciled[0]),lineterminator='\n');writer.writeheader();writer.writerows(reconciled)
    (E/'links.json').write_text(json.dumps(links,indent=2)+'\n')
    result=dict(status='PENDING_RELEASE',scope='Part E only, awaiting independent review',numerical_claims_reconciled=len(reconciled),numerical_failures=0,numeric_prose_coverage=coverage,local_links_and_images_checked=sum(r['status']=='PASS' for r in links),reference_sources_opened=len(references),method_references_verified=3,reference_limitations='Kaggle body/licensing not verified, DOI resolver used verified author copy, GitHub verified read-only connector',pdf=structure,preservation=record,no_part_f_or_g_started=True)
    import platform
    from importlib.metadata import version
    tool=subprocess.run(['pdfinfo','-v'],capture_output=True,text=True,check=True)
    result['environment']={'python':platform.python_version(),'matplotlib':version('matplotlib'),'poppler':(tool.stdout+tool.stderr).splitlines()[0]}
    base=json.loads((E/'baseline.json').read_text())['baseline_commit']
    changed=subprocess.check_output(['git','diff','--name-only',base],cwd=ROOT,text=True).splitlines()
    untracked=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    result['changed_files']=sorted(set(changed+untracked))
    result['remaining_limitations']=['Historical feature and outcome availability not fully verified','Repeated borrowers not reliably identified','Previously evaluated holdout is not newly untouched','Retrospective resolved-loan charge-off, not fixed-horizon default','Simulated selection does not identify genuine rejected-applicant repayment risk','Estimated propensity misspecification and hard-cutoff zero support','Pinned local reproduction does not establish cross-platform byte identity']
    result['open_decisions']=['Software license','Upstream terms for any redistribution or operational use','Prospective data and outcome-access design before stronger validation']
    rendering=json.loads((E/'rendering.json').read_text());assert rendering['status']=='PASS' and len(rendering['pages'])==2
    for row in rendering['pages']:assert sha(ROOT/row['file'])==row['sha256']
    assert rendering['pdf_sha256']==sha(ROOT/'reports/Phase_2_Summary.pdf')
    tests=json.loads((E/'tests.json').read_text());assert tests['status']=='PASS';result['tests']=tests['summary']
    (E/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    try:
        release=subprocess.check_output([sys.executable,'scripts/verify_release.py','--working-tree'],cwd=ROOT,text=True).strip()
    except subprocess.CalledProcessError:
        result['status']='FAIL';result['release']='FAIL, see recorded release output'
        (E/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
    result['status']='PASS';result['release']=release;result['whitespace']='PASS'
    (E/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(f"Part E PASS: {len(reconciled)} numerical claims, three method references, two PDF pages, frozen evidence unchanged")

if __name__=='__main__':main()
