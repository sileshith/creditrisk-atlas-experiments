"""Authorized Markdown additions must never exempt scientific changes."""
import copy
import csv
import hashlib
import json
import os
from pathlib import Path
import pytest
from scripts.atlas_editorial_integrity import MANIFEST, ROOT, digest, verify_baseline_file, verify_dashboard_claims, verify_notebook


def fixture():
    base={'cells':[{'id':'original','cell_type':'code','source':['x=1'],'execution_count':1,'outputs':[{'output_type':'stream','text':['1']}],'metadata':{}}],'metadata':{},'nbformat':4}
    cell={'id':'approved','cell_type':'markdown','source':['Approved context'],'metadata':{}}
    candidate=copy.deepcopy(base);candidate['cells'].append(cell)
    raw=json.dumps(base).encode()
    rule={'baseline_sha256':hashlib.sha256(raw).hexdigest(),'added_markdown_id':'approved','added_markdown_sha256':hashlib.sha256(json.dumps(cell,sort_keys=True).encode()).hexdigest()}
    return raw,candidate,rule


def test_approved_addition_passes():
    raw,candidate,rule=fixture()
    assert verify_notebook(raw,json.dumps(candidate).encode(),rule)=='authorized_markdown_only'


@pytest.mark.parametrize('change',['code','output','execution','metadata','extra','narrative'])
def test_made_up_scientific_and_unreviewed_changes_fail(change):
    raw,candidate,rule=fixture()
    if change=='code':candidate['cells'][0]['source']=['x=2']
    if change=='output':candidate['cells'][0]['outputs'][0]['text']=['2']
    if change=='execution':candidate['cells'][0]['execution_count']=2
    if change=='metadata':candidate['metadata']={'changed':True}
    if change=='extra':candidate['cells'].append({'id':'extra','cell_type':'markdown','source':['Unapproved']})
    if change=='narrative':candidate['cells'][1]['source']=['Changed']
    with pytest.raises(AssertionError):verify_notebook(raw,json.dumps(candidate).encode(),rule)


def test_individually_authorized_additions_preserve_prior_context():
    raw,candidate,rule=fixture()
    added={'id':'second','cell_type':'markdown','source':['Independently reviewed context'],'metadata':{}}
    candidate['cells'].append(added)
    rule['additional_markdown_cells']=[{'id':'second','sha256':hashlib.sha256(json.dumps(added,sort_keys=True).encode()).hexdigest(),'position':2}]
    assert verify_notebook(raw,json.dumps(candidate).encode(),rule)=='authorized_markdown_only'
    candidate['cells'][1]['source']=['Previously accepted narrative changed']
    with pytest.raises(AssertionError):verify_notebook(raw,json.dumps(candidate).encode(),rule)


def test_added_cell_reordering_is_not_authorized():
    raw,candidate,rule=fixture()
    rule['added_markdown_position']=1
    candidate['cells'].reverse()
    with pytest.raises(AssertionError,match='position'):verify_notebook(raw,json.dumps(candidate).encode(),rule)


def replacement_fixture():
    base={'cells':[{'id':'code','cell_type':'code','source':['x=1\n','y=2'],'execution_count':1,'outputs':[{'output_type':'stream','text':['1']}],'metadata':{}},
                   {'id':'prose','cell_type':'markdown','source':['Original text'],'metadata':{}},
                   {'id':'other','cell_type':'markdown','source':['Protected text'],'metadata':{}}],'metadata':{},'nbformat':4}
    candidate=copy.deepcopy(base)
    candidate['cells'][0]['source']=['# Set two values\n','x=1\n','y=2']
    candidate['cells'][1]['source']=['Reviewed text']
    added={'id':'approved','cell_type':'markdown','source':['Approved context'],'metadata':{}}
    candidate['cells'].append(added)
    raw=json.dumps(base).encode()
    cell_digest=lambda cell:digest(json.dumps(cell,sort_keys=True).encode())
    rule={'baseline_sha256':digest(raw),'added_markdown_id':'approved','added_markdown_sha256':cell_digest(added)}
    rule['replaced_cells']=[{'id':candidate['cells'][i]['id'],'kind':kind,'position':i,'baseline_sha256':cell_digest(base['cells'][i]),
                             'replacement_sha256':cell_digest(candidate['cells'][i])} for i,kind in enumerate(['comment_only','markdown'])]
    return raw,candidate,rule,cell_digest


def test_individually_authorized_replacements_pass():
    raw,candidate,rule,_=replacement_fixture()
    assert verify_notebook(raw,json.dumps(candidate).encode(),rule)=='authorized_editorial_cells'


@pytest.mark.parametrize('change',['code','comment','prose','unlisted','output','execution','cell_metadata','notebook_metadata','moved','missing_rule'])
def test_changes_beyond_an_authorized_replacement_fail(change):
    raw,candidate,rule,_=replacement_fixture();cells=candidate['cells']
    if change=='code':cells[0]['source'][1]='x=3\n'
    if change=='comment':cells[0]['source'][0]='# Unreviewed comment\n'
    if change=='prose':cells[1]['source']=['Unreviewed text']
    if change=='unlisted':cells[2]['source']=['Changed text']
    if change=='output':cells[0]['outputs'][0]['text']=['9']
    if change=='execution':cells[0]['execution_count']=None
    if change=='cell_metadata':cells[1]['metadata']={'changed':True}
    if change=='notebook_metadata':candidate['metadata']={'colab':{}}
    if change=='moved':cells[1],cells[2]=cells[2],cells[1]
    if change=='missing_rule':rule['replaced_cells'].pop()
    with pytest.raises(AssertionError):verify_notebook(raw,json.dumps(candidate).encode(),rule)


@pytest.mark.parametrize('change',['code','output','execution','metadata','kind'])
def test_recorded_digest_cannot_authorize_scientific_changes(change):
    """A replacement stays limited to comments or prose even when its digest is recorded."""
    raw,candidate,rule,cell_digest=replacement_fixture();cell=candidate['cells'][0]
    if change=='code':cell['source'][1]='x=3\n'
    if change=='output':cell['outputs'][0]['text']=['9']
    if change=='execution':cell['execution_count']=2
    if change=='metadata':cell['metadata']={'changed':True}
    if change=='kind':rule['replaced_cells'][0]['kind']='markdown'
    rule['replaced_cells'][0]['replacement_sha256']=cell_digest(cell)
    with pytest.raises(AssertionError):verify_notebook(raw,json.dumps(candidate).encode(),rule)


def test_current_notebooks_match_their_editorial_authorization():
    for name,rule in json.loads(MANIFEST.read_text())['notebooks'].items():
        assert verify_baseline_file(ROOT,name,rule['baseline_sha256'])=='authorized_editorial_cells'


def test_dashboard_claims_reject_unapproved_or_changed_rows():
    row={'id':'made_up','document':'README.md','spec':{'kind':'json','file':'reports/tables/tableau_release/dashboard_reference_values.json','path':['values','x']}}
    approved={'made_up':digest(json.dumps(row,sort_keys=True).encode())}
    verify_dashboard_claims([row],approved)
    with pytest.raises(AssertionError):verify_dashboard_claims([row,dict(row,id='extra')],approved)
    with pytest.raises(AssertionError):verify_dashboard_claims([dict(row,reported='2')],approved)


def test_dashboard_reference_values_match_original_aggregates():
    reference=json.loads((ROOT/'reports/tables/tableau_release/dashboard_reference_values.json').read_text())
    tables=Path(os.environ.get('ATLAS_READ_ONLY_DIR',ROOT.parent/'credit-risk-atlas'))/reference['source_directory']
    data={}
    for name,expected in reference['source_sha256'].items():
        raw=(tables/name).read_bytes();assert digest(raw)==expected,name
        data[name]=list(csv.DictReader(raw.decode().splitlines()))
    values=reference['values'];total=lambda rows,k:sum(float(r[k]) for r in rows)
    grades=data['risk_by_grade.csv'];archive=data['source_vintage_term.csv']
    assert total(grades,'n')==values['portfolio_loans'] and total(grades,'events')==values['portfolio_chargeoffs']
    assert values['portfolio_rate']==pytest.approx(total(grades,'events')/total(grades,'n'))
    assert values['portfolio_principal_billion']==pytest.approx(total(data['region_monitoring.csv'],'originated_principal')/1e9)
    for letter in ['a','g']:
        row=next(r for r in grades if r['segment']==letter.upper())
        assert values[f'grade_{letter}_rate']==pytest.approx(float(row['observed_rate']))
    for key,term in [('archive_unresolved',None),('archive_unresolved_36','36'),('archive_unresolved_60','60')]:
        rows=[r for r in archive if term in (None,r['term_months'])]
        assert values[key]==pytest.approx(sum(float(r['unresolved_or_other_share'])*float(r['n']) for r in rows)/total(rows,'n'))
    assert total(archive,'n')==values['archive_records']
    assert values['archive_principal_billion']==pytest.approx(total(archive,'requested_or_listed_principal')/1e9)
    metrics={r['model']:r for r in data['holdout_metrics.csv']};screen={r['model']:r for r in data['holdout_frozen_screen.csv']}
    for prefix,model in [('scorecard','A_scorecard'),('boosting_a','A_boosting'),('boosting_b','B_boosting')]:
        assert values[prefix+'_auc']==pytest.approx(float(metrics[model]['roc_auc'])) and values[prefix+'_ap']==pytest.approx(float(metrics[model]['ap']))
    row=metrics['A_scorecard']
    for key,column in [('holdout_loans','n'),('holdout_rate','prevalence'),('scorecard_brier','brier'),('scorecard_mean_predicted','mean_predicted')]:
        assert values[key]==pytest.approx(float(row[column]))
    for key,column in [('flagged','flagged'),('flagged_share','flagged_share'),('recall','recall'),('precision','precision')]:
        assert values['scorecard_'+key]==pytest.approx(float(screen['A_scorecard'][column]))
