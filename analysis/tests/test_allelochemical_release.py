import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_release import dump, release, verify_products


def test_changed_inputs_cannot_publish_a_completion_manifest(tmp_path):
    source = tmp_path / 'source'
    source.write_text('before')
    output = tmp_path / 'release'
    with pytest.raises(ValueError, match='Input changed'), release(output, [source]) as dest:
        dump(dest / 'product.json', {'status': 'incomplete'})
        source.write_text('after')
    assert not output.exists()


def test_tampered_products_are_rejected_and_existing_release_preserved(tmp_path):
    output = tmp_path / 'release'
    with release(output, []) as dest:
        dump(dest / 'product.json', {'status': 'complete'})
    manifest = (output / 'manifest.json').read_bytes()
    with pytest.raises(FileExistsError), release(output, []):
        pytest.fail('Existing directory must be refused before yielding')
    assert (output / 'manifest.json').read_bytes() == manifest
    (output / 'product.json').write_text('changed')
    with pytest.raises(ValueError, match='hash mismatch'):
        verify_products(output)
