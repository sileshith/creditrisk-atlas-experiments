"""Presentation checks with explicitly made-up corruption negative controls."""
import copy
import io
import json
import re
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import pytest
from scripts import verify_partf as v


def changed_deck(tmp_path,transform):
    path=tmp_path/'made_up_corrupted.pptx'
    with zipfile.ZipFile(v.ROOT/'reports/Executive_Walkthrough.pptx') as source,zipfile.ZipFile(path,'w') as target:
        for name in source.namelist():
            data=transform(name,source.read(name))
            if data is not None:target.writestr(name,data)
    return path


def test_executive_deck_is_editable_and_independently_reconciled():
    result=v.validate_deck()
    assert result['slides']==8 and result['native_charts']==9
    assert result['independently_checked_chart_values']==810
    assert len(v.reconcile())==80


def test_made_up_slide_count_and_missing_notes_detected(tmp_path):
    path=changed_deck(tmp_path,lambda n,b:None if n=='ppt/slides/slide8.xml' else b)
    with pytest.raises(AssertionError,match='eight slides'):v.validate_deck(path)
    path=changed_deck(tmp_path,lambda n,b:b.replace(b'Notes',b'xxxxx') if n=='ppt/notesSlides/notesSlide8.xml' else b)
    with pytest.raises(AssertionError,match='notes missing'):v.validate_deck(path)


def test_made_up_changed_claim_even_if_ledger_is_changed_detected():
    rows=json.loads((v.F/'numerical_claims.json').read_text());rows[0]['reported']='123,456'
    with pytest.raises(AssertionError,match='arithmetic mismatch'):v.reconcile(rows)


def test_made_up_changed_displayed_count_detected(tmp_path):
    path=changed_deck(tmp_path,lambda n,b:b.replace(b'454,535',b'454,536') if n=='ppt/slides/slide3.xml' else b)
    with pytest.raises(AssertionError,match='text/source association'):v.validate_deck(path)


def test_made_up_changed_native_chart_value_detected(tmp_path):
    def change(name,data):
        if name.endswith('/chart1.xml'):
            root=ET.fromstring(data);value=root.find('.//c:ser/c:val//c:pt/c:v',v.NS)
            assert value is not None;value.text='0.999999'
            return ET.tostring(root)
        return data
    with pytest.raises(AssertionError,match='Chart values differ'):v.validate_deck(changed_deck(tmp_path,change))


def test_made_up_axis_clipping_detected(tmp_path):
    def change(name,data):
        if name.endswith('/chart8.xml'):
            root=ET.fromstring(data)
            for axis in root.findall('.//c:valAx',v.NS):
                low=axis.find('c:scaling/c:min',v.NS)
                if low is not None and low.get('val').startswith('-'):low.set('val','-0.00001')
            return ET.tostring(root)
        return data
    with pytest.raises(AssertionError,match='Axis clips'):v.validate_deck(changed_deck(tmp_path,change))


def test_made_up_probability_smoothing_defect_detected(tmp_path):
    def change(name,data):
        if name.endswith('/chart2.xml'):
            root=ET.fromstring(data)
            smooth=root.find('.//c:ser/c:smooth',v.NS);assert smooth is not None
            smooth.set('val','1')
            return ET.tostring(root)
        return data
    with pytest.raises(AssertionError,match='smoothing must be disabled'):
        v.validate_deck(changed_deck(tmp_path,change))


def test_exact_step_and_unrounded_practical_fraction():
    from decimal import Decimal,localcontext
    with localcontext() as context:
        context.prec=60
        charts=v.expected_charts();xs,ys=charts[1][3]
        assert len(xs)==4 and xs[1]==xs[2] and ys==[1,1,0,0]
        rows=json.loads((v.F/'numerical_claims.json').read_text())
        claim=next(r for r in rows if r['id']=='primary_threshold_fraction')
        estimate=v.csv_value('reports/tables/part_c/results/hypotheses.csv',dict(hypothesis='H2',scenario='s1'),'estimate')
        actual=-estimate/Decimal('.001')*100
        assert actual==Decimal('4.367419931310124300')
        assert claim['reported']==format(actual,'.2f')=='4.37'


def test_made_up_private_path_in_notes_and_workbook_detected(tmp_path):
    local=('/'+'home'+'/'+'made_up_user'+'/'+'fixture').encode()
    path=changed_deck(tmp_path,lambda n,b:b.replace(b'Notes',b'Notes '+local) if n=='ppt/notesSlides/notesSlide1.xml' else b)
    with pytest.raises(AssertionError,match='Private path'):v.validate_deck(path)
    def workbook(name,data):
        if not name.endswith('.xlsx'):return data
        buf=io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(data)) as src,zipfile.ZipFile(buf,'w') as out:
            for item in src.namelist():
                content=src.read(item)
                if item=='xl/workbook.xml':content=content.replace(b'</',b'<!--'+local+b'--></',1)
                out.writestr(item,content)
        return buf.getvalue()
    with pytest.raises(AssertionError,match='Private embedded'):v.validate_deck(changed_deck(tmp_path,workbook))


def test_made_up_em_dash_and_unregistered_numeric_prose_detected(tmp_path):
    path=changed_deck(tmp_path,lambda n,b:b.replace(b'Notes',b'Notes '+chr(8212).encode()) if n=='ppt/notesSlides/notesSlide1.xml' else b)
    with pytest.raises(AssertionError,match='Em dash'):v.validate_deck(path)
    path=changed_deck(tmp_path,lambda n,b:b.replace(b'Weighting helped slightly.',b'Weighting helped 12345.') if n=='ppt/slides/slide1.xml' else b)
    with pytest.raises(AssertionError,match='Unregistered numeric'):v.validate_deck(path)


def test_phase_f_has_no_scientific_changes_and_private_notes_stay_ignored():
    import subprocess
    protected=v.preserve()
    assert protected['part_e_baseline_files_unchanged']+len(protected['part_e_authorized_editorial_exceptions'])==150
    assert set(protected['part_e_authorized_editorial_exceptions']) <= {'notebooks/01_archive_comparison.ipynb','notebooks/02_cohort_bridge.ipynb','notebooks/03_mock_rejection_experiment.ipynb','scripts/verify_parte.py','reports/tables/part_e/numerical_claims.json'}
    assert subprocess.check_output(['git','check-ignore','private/FICO_INTERVIEW_NOTES.md'],cwd=v.ROOT,text=True).strip()=='private/FICO_INTERVIEW_NOTES.md'
    allowed=__import__('scripts.verify_release',fromlist=['PART_F_PRESENTATION']).PART_F_PRESENTATION
    assert all((v.ROOT/name).is_file() for name in allowed)
