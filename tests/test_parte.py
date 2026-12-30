"""Part E independent documentation checks and labeled made-up negative controls."""
import copy
import importlib.util
import json
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('parte_verifier',ROOT/'scripts/verify_parte.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)


def test_all_published_numerical_claims_independently_reconcile():
    rows=json.loads((ROOT/'reports/tables/part_e/numerical_claims.json').read_text())
    assert len(v.verify_claims(rows))==len(rows)
    pdf=v.subprocess.check_output(['pdftotext','-layout',str(ROOT/'reports/Phase_2_Summary.pdf'),'-'],text=True)
    with pytest.raises(AssertionError,match='association changed'):
        v.verify_pdf_rows(rows,pdf.replace('0.130569','0.999999',1))


def test_made_up_altered_number_detected_even_if_ledger_and_text_change():
    rows=json.loads((ROOT/'reports/tables/part_e/numerical_claims.json').read_text());changed=copy.deepcopy(rows)
    changed[0]['reported']='123.45678900'
    with pytest.raises(AssertionError,match='arithmetic mismatch'):v.verify_claims(changed)


def test_made_up_broken_image_and_unregistered_claim_detected(tmp_path):
    p=tmp_path/'README.md';p.write_text('![Made-up missing image](missing.png)')
    with pytest.raises(AssertionError,match='Broken'):v.check_links(p,root=tmp_path)
    for number in ['987654321','1','2015']:
        p.write_text('A made-up unregistered measured result is '+number+'.')
        with pytest.raises(AssertionError,match='Unregistered numeric'):v.numeric_coverage(p)


def test_teaching_example_arithmetic():
    from decimal import Decimal as D
    assert (D('.2')**2+(1-D('.7'))**2)/2==D('.065')
    assert D(1)/D('.8')==D('1.25') and D(1)/D('.2')==D(5)
    assert (D(1)+D(3))**2/(D(1)**2+D(3)**2)==D('1.6')
    bad=[D('.8'),D('.6')];good=[D('.6'),D('.2')]
    auc=sum(D(1) if b>g else D('.5') if b==g else D(0) for b in bad for g in good)/4
    assert auc==D('.875') and 2*auc-1==D('.75')
    ks=max(abs(sum(b>=t for b in bad)/D(len(bad))-sum(g>=t for g in good)/D(len(good))) for t in set(bad+good))
    assert ks==D('.5')
    assert (D(20)/100)/(D(10)/100)==2


def test_pdf_structure_and_local_document_paths():
    assert v.pdf_structure()['pages']==2
    for name in v.DOCS:v.check_links(ROOT/name)


def test_opt_in_reproduction_command_never_runs_during_document_generation(monkeypatch):
    spec=importlib.util.spec_from_file_location('notebook_reproduction_command',ROOT/'scripts/reproduce_notebooks.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    calls=[]
    monkeypatch.setattr(module.subprocess,'run',lambda args,**kwargs:calls.append((args,kwargs)))
    module.main()
    assert len(calls)==3 and all(item[1]['check'] for item in calls)
    assert [args[-1] for args,_ in calls]==list(module.NAMES)


def test_plan_number_accepts_sentence_punctuation_but_rejects_other_value():
    from decimal import Decimal
    assert v.independent_value(dict(kind='plan',file='docs/PHASE2_PLAN.md',token='0.95'))==Decimal('0.95')
    with pytest.raises(AssertionError,match='Unregistered design'):
        v.independent_value(dict(kind='plan',file='docs/PHASE2_PLAN.md',token='0.95123456789'))

    assert v.pdf_number_present('95.00%','Made-up bound 95.00%.')
    assert not v.pdf_number_present('95','Made-up value 95.001')
    assert not v.pdf_number_present('0.5','Made-up value -0.5')


def test_verified_public_url_exception_does_not_exempt_private_paths():
    from scripts.verify_release import PUBLIC_REFERENCE_URLS,private_text
    public=PUBLIC_REFERENCE_URLS[0].encode()
    made_up_local=('/'+'home'+'/'+'made_up_user'+'/'+'fixture.txt').encode()
    assert not private_text(public)
    assert private_text(made_up_local)
    assert private_text(b'https://unapproved.example'+made_up_local)
    assert private_text(public+b'\n'+made_up_local)
