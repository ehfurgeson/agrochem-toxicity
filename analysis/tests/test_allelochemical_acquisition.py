import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_acquisition import prioritize


def test_deficit_drives_priority_without_assuming_model_2_is_worse():
    inventory = {'tasks': {'model_1': {'class_bearing_groups': {'0': 0, '1': 5}},
                           'model_2': {'class_bearing_groups': {'0': 5, '1': 5}}}}
    evidence = [{'full_key': 'K1', 'compound_name': 'commercial', 'evidence_tier': 'U',
                 'candidate_route': 'N1', 'evidence_id': 'one', 'canonical_smiles': 'CCO'},
                {'full_key': 'K2', 'compound_name': 'dietary', 'evidence_tier': 'N2',
                 'evidence_id': 'two', 'canonical_smiles': 'CCC'}]
    result = prioritize(evidence, inventory, 1)
    assert result[0]['full_key'] == 'K1'
    assert result[0]['expected_new_independent_groups'] is None
    assert result[0]['qualification_role'] == 'development_only'
    assert result[0]['review_status'] == 'not_reviewed'
    assert result == prioritize(list(reversed(evidence)), inventory, 1)


def test_preparation_does_not_call_network(tmp_path, monkeypatch):
    import allelochemical_acquisition as module
    from allelochemical_release import dump, release, verify_products
    input_dir = tmp_path / 'inventory'
    with release(input_dir, []) as dest:
        dump(dest / 'candidate_evidence.json', [
            {'full_key': 'K1', 'compound_name': 'fixture', 'evidence_tier': 'P3',
             'evidence_id': 'one', 'canonical_smiles': 'CCO'}])
        dump(dest / 'inventory.json', {'tasks': {
            task: {'class_bearing_groups': {'0': 0, '1': 0}}
            for task in ('model_1', 'model_2')}})
    monkeypatch.setattr(module, 'retrieve', lambda *a, **k: pytest.fail('Unexpected retrieval'))
    result = module.run(input_dir, tmp_path / 'batch')
    assert result['status'] == 'NOT_RUN'
    assert result['labels_automatically_added'] == 0
    verify_products(tmp_path / 'batch')
