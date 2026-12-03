import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bundle_access import Resolver, inspect_bundle, sha256


def test_relocated_bundle_verifies_products_and_dependencies_separately(tmp_path):
    root = tmp_path / 'second-root'
    root.mkdir()
    bundle = root / 'release'
    bundle.mkdir()
    upstream = root / 'inputs' / 'cells.csv'
    upstream.parent.mkdir()
    upstream.write_text('id,value\n1,60\n')
    (bundle / 'table.csv').write_text('id,value\n1,60\n')
    manifest = bundle / 'manifest.json'
    manifest.write_text(json.dumps({'products': {'table.csv': sha256(bundle / 'table.csv')},
                                    'inputs': {'/old/run/inputs/cells.csv': sha256(upstream)}}))
    frozen = manifest.read_bytes()
    resolver = Resolver(root, roots={'/old/run': root})
    assert {r['status'] for r in inspect_bundle(manifest, resolver, dependencies=True)} == {'verified'}
    upstream.write_text('changed')
    assert [r['status'] for r in inspect_bundle(manifest, resolver)] == ['verified']
    assert [r['status'] for r in inspect_bundle(manifest, resolver, dependencies=True)] == ['verified', 'hash_mismatch']
    upstream.unlink()
    assert inspect_bundle(manifest, resolver, dependencies=True)[1]['status'] == 'missing'
    assert manifest.read_bytes() == frozen


def test_resolver_rejects_traversal_symlink_escape_and_basename_guessing(tmp_path):
    root = tmp_path / 'root'
    root.mkdir()
    (root / 'cells.csv').write_text('not the requested file')
    outside = tmp_path / 'outside'
    outside.write_text('secret')
    (root / 'escape').symlink_to(outside)
    resolver = Resolver(root, roots={'/old': root})
    for name in ['../outside', '/old/../outside', 'escape']:
        with pytest.raises(ValueError, match='Escaping'):
            resolver.resolve(name)
    with pytest.raises(ValueError, match='explicit'):
        resolver.resolve('/unmapped/cells.csv')
    assert not resolver.resolve('/old/another/cells.csv').exists()
    mapped = Resolver(root, files={'/unmapped/cells.csv': {'root': str(root), 'path': 'cells.csv'}})
    assert mapped.resolve('/unmapped/cells.csv') == root / 'cells.csv'


def test_recursive_manifest_cycles_and_distinct_duplicate_basenames(tmp_path):
    a, b = tmp_path / 'a', tmp_path / 'b'
    a.mkdir()
    b.mkdir()
    (a / 'cells.csv').write_text('a')
    (b / 'cells.csv').write_text('b')
    upstream = b / 'manifest.json'
    upstream.write_text(json.dumps({'outputs': {'cells.csv': sha256(b / 'cells.csv')}}))
    downstream = a / 'manifest.json'
    downstream.write_text(json.dumps({'products': {'cells.csv': sha256(a / 'cells.csv')},
                                      'inputs': {'b/manifest.json': sha256(upstream)}}))
    findings = inspect_bundle(downstream, Resolver(tmp_path), dependencies=True, recursive=True)
    assert len(findings) == 3
    assert all(r['status'] == 'verified' for r in findings)
