"""Authorized Markdown additions must never exempt scientific changes."""
import copy
import hashlib
import json
import pytest
from scripts.atlas_editorial_integrity import verify_notebook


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
