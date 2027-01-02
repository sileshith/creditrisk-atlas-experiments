"""Verify explicitly authorized editorial changes against immutable Git evidence."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tokenize

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'reports/tables/tableau_release/editorial_authorization.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def executable_tokens(cell):
    """Return the code tokens of a cell, leaving out comments and blank lines."""
    source = ''.join(cell['source'])
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    return [(t.type, '' if t.type == tokenize.NEWLINE else t.string) for t in tokens
            if t.type not in (tokenize.COMMENT, tokenize.NL)]


def restore_replaced_cells(base, cells, rules):
    """Check each individually authorized replacement, then put the baseline cell back."""
    ids = [rule['id'] for rule in rules]
    assert len(set(ids)) == len(ids), 'Duplicate replacement authorization'
    originals = {c['id']: c for c in base['cells'] if c.get('id') in ids}
    restored = list(cells)
    for rule in rules:
        found = [(i, c) for i, c in enumerate(cells) if c.get('id') == rule['id']]
        assert len(found) == 1 and rule['id'] in originals, 'Unauthorized cell replacement'
        position, cell = found[0]
        original = originals[rule['id']]
        assert position == rule['position'], 'Editorial cell position changed'
        assert digest(json.dumps(original, sort_keys=True).encode()) == rule['baseline_sha256'], 'Replacement baseline mismatch'
        assert digest(json.dumps(cell, sort_keys=True).encode()) == rule['replacement_sha256'], 'Unreviewed cell replacement'
        # Only the source may differ. This holds even if a digest was recorded for other changes.
        assert {k: v for k, v in cell.items() if k != 'source'} == {k: v for k, v in original.items() if k != 'source'}, \
            'Replacement changed outputs, execution count or metadata'
        if rule['kind'] == 'comment_only':
            assert cell['cell_type'] == 'code' and executable_tokens(cell) == executable_tokens(original), 'Executable code changed'
        else:
            assert rule['kind'] == 'markdown' and cell['cell_type'] == 'markdown', 'Unauthorized replacement kind'
        restored[position] = original
    return restored


def verify_notebook(base_bytes, candidate_bytes, rule):
    assert digest(base_bytes) == rule['baseline_sha256'], 'Editorial baseline mismatch'
    base, candidate = json.loads(base_bytes), json.loads(candidate_bytes)
    approved = [{'id': rule['added_markdown_id'], 'sha256': rule['added_markdown_sha256']}]
    if 'added_markdown_position' in rule:
        approved[0]['position'] = rule['added_markdown_position']
    approved += rule.get('additional_markdown_cells', [])
    ids = [item['id'] for item in approved]
    assert len(set(ids)) == len(ids), 'Duplicate editorial authorization'
    for item in approved:
        added = [(i, c) for i, c in enumerate(candidate['cells']) if c.get('id') == item['id']]
        assert len(added) == 1 and added[0][1]['cell_type'] == 'markdown', 'Unauthorized notebook addition'
        assert digest(json.dumps(added[0][1], sort_keys=True).encode()) == item['sha256'], 'Unreviewed narrative change'
        if 'position' in item:
            assert added[0][0] == item['position'], 'Editorial cell position changed'
    original = dict(candidate)
    replacements = rule.get('replaced_cells', [])
    assert not set(ids) & {item['id'] for item in replacements}, 'Cell authorized as both addition and replacement'
    cells = restore_replaced_cells(base, candidate['cells'], replacements)
    original['cells'] = [c for c in cells if c.get('id') not in ids]
    assert original == base, 'Existing notebook content, code, outputs or metadata changed'
    return 'authorized_editorial_cells' if replacements else 'authorized_markdown_only'


def verify_dashboard_claims(rows, approved):
    """Accept only individually hashed README claims bound to the dashboard reference values."""
    assert [r['id'] for r in rows] == list(approved), 'Unauthorized claim binding'
    for row in rows:
        assert digest(json.dumps(row, sort_keys=True).encode()) == approved[row['id']], 'Claim binding changed'
        assert row['document'] == 'README.md' and row['spec']['kind'] == 'json'
        assert row['spec']['file'] == 'reports/tables/tableau_release/dashboard_reference_values.json'


def verify_baseline_file(root, name, expected):
    root = Path(root)
    current = (root / name).read_bytes()
    if digest(current) == expected:
        return 'byte_identical'
    manifest = json.loads((root / 'reports/tables/tableau_release/editorial_authorization.json').read_text())
    base = subprocess.check_output(['git', '-C', str(root), 'show', manifest['baseline_commit'] + ':' + name])
    assert digest(base) == expected, 'Historical baseline identity changed: ' + name
    if name in manifest['notebooks']:
        return verify_notebook(base, current, manifest['notebooks'][name])
    if name == 'reports/tables/part_e/numerical_claims.json':
        original, updated = json.loads(base), json.loads(current)
        assert updated[:len(original)] == original, 'Historical claim bindings changed'
        added = updated[len(original):]
        dashboard = added[2:]
        added = added[:2]
        assert {r['id'] for r in added} == {'README_protocol_a','README_protocol_b'} and len(added) == 2
        verify_dashboard_claims(dashboard, manifest.get('appended_readme_claims', {}))
        for row, field in zip(added, ['Protocol_A','Protocol_B']):
            assert row['document'] == 'README.md' and row['format'] == 'n'
            assert row['spec'] == {'kind':'count','args':[{'kind':'json','file':'docs/ATLAS_MODEL_REGISTRY.json','path':[field]}]}
        return 'authorized_claim_binding_append'
    rule = manifest['verifier_adapters'].get(name)
    assert rule and rule['baseline_sha256'] == expected and rule['after_sha256'] == digest(current), 'Protected baseline changed: ' + name
    return 'authorized_release_verifier_adapter'
