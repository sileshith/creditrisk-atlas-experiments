"""Independent presentation arithmetic, structure, privacy and preservation."""
import csv
import sys
sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from decimal import Decimal,localcontext
import hashlib
import io
import json
from pathlib import Path
import re
import posixpath
import zipfile
import xml.etree.ElementTree as ET
from scripts.verify_parte import independent_value,independent_format,preservation,verify_claims,E
from scripts.verify_release import private_text

ROOT=Path(__file__).resolve().parents[1]
F=ROOT/'reports/tables/part_f'
NS={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
D=Decimal


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def csv_value(file,where,column):
    with (ROOT/file).open() as f:rows=[r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in where.items())]
    assert len(rows)==1
    return D(rows[0][column])


def snapshot(value):return D(format(value,'.12g'))


def expected_charts():
    """Reconstruct chart data without importing authoring or scientific functions."""
    file='reports/tables/cohort_bridge/distributions.csv';pop=[]
    for group in ['accepted_all','accepted_window','atlas','rejected_window']:
        w=dict(group=group,year='ALL',field='dti')
        numerator=sum(csv_value(file,dict(w,band=b),'records') for b in ['[30,40)','[40,50)','[50,100)','100+'])
        denominator=csv_value(file,dict(w,band='[0,10)'),'valid')
        pop.append(snapshot(numerator/denominator))
    charts=[[(None,pop)]]
    manifest=json.loads((ROOT/'reports/tables/part_c/results/run_manifest.json').read_text(),parse_float=D)
    cutoff=manifest['hard_cutoff']
    # Authoring uses JavaScript binary input coordinates before snapshotting.
    xs=sorted([D(str(-3+i/10)) for i in range(61)]+[cutoff,cutoff+D('1e-8')])
    smooth=[]
    for alpha,factor in [(manifest['selection_intercepts']['s1'],D(0)),(manifest['selection_intercepts']['s2'],D('-.75')),(manifest['selection_intercepts']['s2'],D('.75'))]:
        smooth.append(([snapshot(x) for x in xs],[snapshot(D('.05')+D('.9')/(1+(-(alpha-x+factor)).exp())) for x in xs]))
    smooth.extend([([D(-3),snapshot(cutoff),snapshot(cutoff),D(3)],[D(1),D(1),D(0),D(0)]),([snapshot(x) for x in xs],[D('.05')]*len(xs)),([snapshot(x) for x in xs],[D('.95')]*len(xs))])
    charts.append(smooth)
    file='reports/tables/part_c/results/seed_averaged_contrasts.csv'
    for scenario in ['s1','s2','hard']:
        series=[]
        for model in [1,2,3,4]:
            if model==2:mean=lo=hi=D(0)
            else:
                w=dict(scenario=scenario,group='rejected',model_a=2 if model==1 else model,model_b=1 if model==1 else 2,metric='brier')
                mean=csv_value(file,w,'mean');lo=csv_value(file,w,'sampling_lower');hi=csv_value(file,w,'sampling_upper')
                if model==1:mean,lo,hi=-mean,-hi,-lo
                mean,lo,hi=[D(format(v,'.8f')) for v in [mean,lo,hi]]
            y=D(5-model);series.extend([([lo,hi],[y,y]),([mean],[y])])
        series.extend([([D(0),D(0)],[D('.5'),D('4.5')]),([D('-.001'),D('-.001')],[D('.5'),D('4.5')])])
        charts.append(series)
        charts.append(series[2:8]+[series[8]])
    file='reports/tables/part_c/results/model_summary.csv'
    rate=[]
    for col in ['predicted','observed']:
        vals=[]
        for scenario in ['s1','s2','hard']:
            val=csv_value(file,dict(scenario=scenario,model=2,group='rejected'),col)
            vals.append(D(format(val*100,'.2f'))/100)
        rate.append((None,vals))
    charts.append(rate)
    return charts


def numeric_array(series,path):
    node=series.find(path,NS)
    if node is None:return None
    pts=node.findall('.//c:pt',NS)
    return [D(p.find('c:v',NS).text) for p in sorted(pts,key=lambda p:int(p.get('idx')))]


def verify_workbook(package,chart_part,root,expected):
    rel_id=root.find('.//c:externalData',NS).get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
    parent=posixpath.dirname(chart_part)
    rels=ET.fromstring(package.read(parent+'/_rels/'+posixpath.basename(chart_part)+'.rels'))
    links=[r for r in rels if r.get('Id')==rel_id]
    assert len(links)==1 and links[0].get('TargetMode')!='External'
    part=posixpath.normpath(posixpath.join(parent,links[0].get('Target'))).lstrip('/')
    ns={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(io.BytesIO(package.read(part))) as book:
        sheets=[n for n in book.namelist() if re.fullmatch('xl/worksheets/sheet[0-9]+.xml',n)]
        assert len(sheets)==1,'One auditable data worksheet required'
        sheet=ET.fromstring(book.read(sheets[0]));cells={c.get('r'):c.find('x:v',ns).text for c in sheet.findall('.//x:c',ns) if c.find('x:v',ns) is not None}
        for series,(xs,ys) in zip(root.findall('.//c:ser',NS),expected):
            for location,values in ([('c:xVal',xs),('c:yVal',ys)] if xs is not None else [('c:val',ys)]):
                formula=series.find(location+'/c:numRef/c:f',NS)
                assert formula is not None,'Chart must reference editable embedded data'
                match=re.search(r'!\$([A-Z]+)\$(\d+):\$\1\$(\d+)$',formula.text)
                if match:
                    col,start,end=match.groups();actual=[D(cells[col+str(i)]) for i in range(int(start),int(end)+1)]
                else:
                    match=re.search(r'!\$([A-Z]+)\$(\d+)$',formula.text);assert match
                    col,row=match.groups();actual=[D(cells[col+row])]
                assert actual==values,'Embedded worksheet differs from independently verified chart values'


def validate_deck(path=None):
    path=path or ROOT/'reports/Executive_Walkthrough.pptx'
    with zipfile.ZipFile(path) as z:
        names=z.namelist();slides=sorted([n for n in names if re.fullmatch(r'ppt/slides/slide\d+.xml',n)],key=lambda n:int(re.search(r'(\d+)\.xml',n).group(1)))
        assert len(slides)==8,'Exactly eight slides required'
        size=ET.fromstring(z.read('ppt/presentation.xml')).find('p:sldSz',NS)
        assert (size.get('cx'),size.get('cy'))==('12192000','6858000'),'Widescreen required'
        all_text=[];note_words=[];shape_text={}
        for number,name in enumerate(slides,1):
            root=ET.fromstring(z.read(name));texts=[t.text or '' for t in root.findall('.//a:t',NS)];all_text.extend(texts)
            for shape in root.findall('.//p:sp',NS):
                prop=shape.find('p:nvSpPr/p:cNvPr',NS)
                shape_text[number,prop.get('name')]=''.join(t.text or '' for t in shape.findall('.//a:t',NS))
            assert not root.findall('.//p:pic',NS),'Editable deck must not flatten exhibits into pictures'
            note=ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{number}.xml'))
            paragraphs=note.findall('.//a:p',NS)
            notes=' '.join(t.text or '' for t in note.findall('.//a:t',NS));all_text.append(notes)
            assert 'Notes' in notes and 'Sources' in notes,'Speaker notes missing'
            cues=notes.split('Notes',1)[1].split('Sources',1)[0]
            count=len(cues.split());assert 105<=count<=185,'Speaking cues must approximate one minute'
            note_words.append(count)
            assert len(note.findall('.//a:buChar',NS))>=3,'Native note bullets missing'
            for heading in ['Notes','Sources']:
                assert any(p.find('.//a:rPr[@b="1"]',NS) is not None and heading in ''.join(p.itertext()) for p in paragraphs),'Bold note heading missing'
        assert 'CreditRisk Atlas Experiments' in all_text
        assert 'Mapping population selection, credit risk and uncertainty in lending decisions.' in all_text
        assert 'Sileshi T. Hirpa' in all_text
        validate_text(shape_text)
        for name in names:
            if name.endswith(('.xml','.rels')):
                data=z.read(name)
                assert not private_text(data),'Private path or credential in presentation package'
                assert chr(8212).encode() not in data,'Em dash in presentation package'
            if name.endswith('.xlsx'):
                with zipfile.ZipFile(io.BytesIO(z.read(name))) as embedded:
                    for item in embedded.namelist():
                        if item.endswith('.xml'):assert not private_text(embedded.read(item)),'Private embedded workbook text'
        chart_names=sorted([n for n in names if re.search(r'/charts/chart\d+\.xml$',n)],key=lambda n:int(re.search(r'chart(\d+)\.xml$',n).group(1)))
        assert len(chart_names)==9
        checked=0
        with localcontext() as context:
            context.prec=60
            for name,expected in zip(chart_names,expected_charts()):
                root=ET.fromstring(z.read(name));series=root.findall('.//c:ser',NS)
                assert len(series)==len(expected),'Chart series changed'
                if name.endswith('/chart2.xml'):
                    for curve in series:
                        smoothing=curve.find('c:smooth',NS)
                        assert smoothing is not None and smoothing.get('val') in {'0','false'},'Probability curve smoothing must be disabled'
                    assert all(D(0)<=y<=D(1) for xs,ys in expected for y in ys),'Invalid approval probability'
                    assert shape_text.get((3,'Funnel schematic'))=='Schematic flow. Box widths do not represent counts.'
                for s,(x,y) in zip(series,expected):
                    actual_x=numeric_array(s,'c:xVal');actual_y=numeric_array(s,'c:yVal') if x is not None else numeric_array(s,'c:val')
                    assert actual_y==y,'Chart values differ from independently reconstructed evidence: '+name
                    assert actual_x==x,'Chart coordinates differ from independent evidence: '+name
                    checked+=len(y)+(len(x) if x else 0)
                scatter=root.find('.//c:scatterChart',NS)
                if scatter is not None:
                    axes={a.find('c:axId',NS).get('val'):a for a in root.findall('.//c:valAx',NS)}
                    ids=[a.get('val') for a in scatter.findall('c:axId',NS)]
                    for coordinate,axis_id in enumerate(ids):
                        scaling=axes[axis_id].find('c:scaling',NS)
                        low=D(scaling.find('c:min',NS).get('val'));high=D(scaling.find('c:max',NS).get('val'))
                        assert all(low<=value<=high for xy in expected for value in xy[coordinate]),'Axis clips required data or confidence interval'
                assert root.find('.//c:externalData',NS) is not None,'Embedded editable workbook missing'
                verify_workbook(z,name,root,expected)
        return dict(slides=8,native_charts=9,independently_checked_chart_values=checked,speaker_note_cue_words=note_words,privacy='PASS',editable='Native text, diagrams, charts and embedded workbooks',application_scope='Artifact Tool import and LibreOffice render. PowerPoint application check recorded separately.')


def validate_text(shapes):
    """Bind every measured text value to its intended named exhibit."""
    rows=json.loads((F/'numerical_claims.json').read_text());claims={r['id']:r['reported'] for r in rows}
    expected={}
    for i,stage in enumerate(['accepted_all','accepted_window','eligible_36','atlas']):expected[3,'Funnel count '+str(i)]=claims['funnel_'+stage]
    for i,period in enumerate(['train','tune','calibration','policy','holdout']):expected[3,'Period count '+str(i)]=claims['period_'+period]
    expected[3,'Status exclusions']=claims['excluded']+' noncanonical or unresolved statuses excluded'
    expected[7,'Calibration gap']=claims['hard_gap']+' pp'
    expected[5,'Mechanism parameters']=f"Smooth bounds {claims['smooth_lower']}% to {claims['smooth_upper']}%. Training cutoff {claims['cutoff']}. Curves are formula-derived."
    expected[6,'Threshold fraction']='Primary IPW gain: '+claims['primary_threshold_fraction']+'% of the practical threshold'
    expected[6,'Threshold annotation']='Full scale, practical threshold -'+claims['threshold']
    labels=['All accepted loans','Window accepted loans','Atlas cohort','Window rejected applications']
    groups=['accepted_all','accepted_window','atlas','rejected_window']
    expected[4,'Denominators']=''.join(f"{label}: valid {claims['valid_'+group]} of {claims['population_'+group]}" for label,group in zip(labels,groups))
    population_dates=['Jan 2009 to Dec 2012','Jan to Jun 2013','Jul to Dec 2013','Jan to Jun 2014','Jul 2014 to Jun 2015']
    date_pairs=[('2009-01','2012-12'),('2013-01','2013-06'),('2013-07','2013-12'),('2014-01','2014-06'),('2014-07','2015-06')]
    with (ROOT/'reports/tables/atlas_method_audit/periods.csv').open() as stream:periods=list(csv.DictReader(stream))
    for i,(display,pair,row) in enumerate(zip(population_dates,date_pairs,periods)):
        assert (row['first_issue_month'],row['last_issue_month'])==pair
        expected[3,'Period dates '+str(i)]=display
    for i,scenario in enumerate(['s1','s2','hard']):
        lo=claims['n_'+scenario+'_n_min'];hi=claims['n_'+scenario+'_n_max']
        expected[6,'Group count '+str(i)]='n = '+lo+(' to '+hi if lo!=hi else '')
    ns=[]
    for label,scenario in zip(['Visible features','Hidden FICO','Hard cutoff'],['s1','s2','hard']):
        lo=claims['n_'+scenario+'_n_min'];hi=claims['n_'+scenario+'_n_max'];ns.append(label+': n = '+lo+(' to '+hi if lo!=hi else ''))
    expected[7,'Calibration populations']='   '.join(ns)
    expected[6,'Uncertainty scope']='95% paired intervals, 20 smooth selection seeds, 1,000 paired month-block resamples. Hard cutoff is deterministic.'
    plan=(ROOT/'docs/PHASE2_PLAN.md').read_text()
    for token in ['1,000 paired issue-month','percentile 95%','1001 through 1020 inclusive']:assert token in plan
    manifest=json.loads((ROOT/'reports/tables/part_c/results/run_manifest.json').read_text())
    for scenario in ['s1','s2']:
        assert {r['seed'] for r in manifest['records'] if r['scenario']==scenario}==set(range(1001,1021))
    # Metadata and design quantities must be explicitly source-checked too.
    expected[3,'Funnel label 2']='36-month term'
    assert 'parsed.eq(36)' in (ROOT/'src/cohort_bridge.py').read_text()
    expected[4,'Subtitle']='Share with debt-to-income ratio at least 30%, among valid recorded DTI values'
    for key,text in expected.items():assert shapes.get(key)==text,'Presentation text/source association changed: '+str(key)
    for key,text in shapes.items():
        if re.search(r'\d',text) and key not in expected:
            assert key[1]=='Sources footer' and 'Phase 1 bins' in text,'Unregistered numeric slide text: '+str(key)


def reconcile(rows=None):
    rows=rows or json.loads((F/'numerical_claims.json').read_text());results=[]
    for row in rows:
        with localcontext() as ctx:
            ctx.prec=60
            spec=row['spec']
            value=(-independent_value(spec['numerator'])/independent_value(spec['denominator'])*100) if spec['kind']=='threshold_percentage' else independent_value(spec)
            expected=independent_format(value,row['format'])
        assert expected==row['reported'],'Presentation claim arithmetic mismatch: '+row['id']
        results.append(dict(claim_id=row['id'],slide=row['slide'],reported=row['reported'],independent=expected,status='PASS'))
    return results


def preserve():
    baseline=json.loads((F/'baseline.json').read_text())
    from scripts.atlas_editorial_integrity import verify_baseline_file
    dispositions={name:verify_baseline_file(ROOT,name,expected) for name,expected in baseline['sha256'].items()}
    previous=preservation()
    previous['part_e_baseline_files_unchanged']=sum(v=='byte_identical' for v in dispositions.values())
    previous['part_e_authorized_editorial_exceptions']={n:v for n,v in dispositions.items() if v!='byte_identical'}
    pointer=Path('/private/tmp')/'creditrisk-partc-active-root.txt'
    if pointer.exists():
        cache=Path(pointer.read_text().strip())
        if cache.is_dir():
            manifest=json.loads((ROOT/'reports/tables/part_c/results/run_manifest.json').read_text())
            for row in manifest['records']:
                assert sha(cache/(row['scenario']+'_'+str(row['seed'])+'.pkl'))==row['sha256'],'Frozen private fitted packet changed'
            for name,key in [('benchmark.pkl','benchmark_sha256'),('selection.pkl','selection_sha256')]:
                assert sha(cache/name)==manifest[key],'Frozen private benchmark or selection changed'
            frozen=json.loads((ROOT/'reports/tables/part_c/frozen_verification.json').read_text())['private_bootstrap_sha256']
            for name,expected in frozen.items():assert sha(cache/name)==expected,'Frozen private bootstrap array changed'
            previous['private_cache']={'status':'PASS','fitted_configuration_packets':len(manifest['records']),'bootstrap_arrays':len(frozen),'benchmark_and_selection':2,'method':'Read-only SHA-256 without deserializing real-data models, outcomes or predictions'}
        else:previous['private_cache']={'status':'Unavailable, private scratch was not retained'}
    else:previous['private_cache']={'status':'Unavailable, no private scratch locator'}
    return previous


def main():
    results=reconcile();deck=validate_deck();protected=preserve()
    document_claims=json.loads((E/'numerical_claims.json').read_text())
    assert len(verify_claims(document_claims))==len(document_claims)
    with (F/'numerical_reconciliation.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(results)
    record=json.loads((F/'validation.json').read_text()) if (F/'validation.json').exists() else {}
    record.update(dict(status='PASS',claims=len(results),deck=deck,preservation=protected,prior_document_claims=101,no_real_model_refits=True,no_part_g_started=True))
    (F/'validation.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(dict(claims=len(results),**deck)))


if __name__=='__main__':main()
