import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_expansion_comparison import fixture

from allelochemical_pycaret import feature_sets, inner_partitions, run
from allelochemical_release import release, table, verify_products
from evidence_release import structure


def test_export_preserves_frozen_cases_abstentions_and_inner_protection(tmp_path):
    rows, _, folds = fixture()
    identity = structure('CC(=O)[O-].[Na+]')
    abstention = {**rows[0], **identity, 'canonical_smiles': 'CC(=O)[O-].[Na+]',
                  'model_1_target': 0}
    rows.append(abstention)
    folds[abstention['full_key']] = 0
    for name in ('labels', 'evaluation'):
        with release(tmp_path / name, []) as dest:
            table(dest / 'compound_labels.csv', rows)
            table(dest / 'evidence_ledger.csv', [], ['evidence_id'])
    with release(tmp_path / 'validation', []) as dest:
        table(dest / 'primary_joint_folds.csv', [{'full_key': k, 'fold': f} for k, f in folds.items()])
    result = run(tmp_path / 'labels', tmp_path / 'evaluation', tmp_path / 'validation', tmp_path / 'out')
    assert result['fit_structures'] == result['scored_cases'] == 10
    assert result['outer_cases'] == 11
    verify_products(tmp_path / 'out')
    design = json.loads((tmp_path / 'out/design.json').read_text())
    assert design['feature_abstentions'] == 1 and design['model_2_changed'] is False
    assert design['columns'] == feature_sets()['combined']
    assert set(design['columns']).isdisjoint({'full_key', 'global_group', 'model_1_target'})
    assert sum(abstention['full_key'] in p['abstention_keys'] for p in design['partitions']) == 1
    assert sorted(i for p in design['partitions'] for i in p['test']) == list(range(10))
    for part in design['partitions']:
        for inner in part['inner']:
            assert not set(inner['train']) & set(inner['validation'])
            assert sorted(inner['train'] + inner['validation']) == list(range(len(part['train'])))
    with np.load(tmp_path / 'out/features.npz', allow_pickle=False) as data:
        assert data['x'].shape == (10, 2086)
        assert set(data['y']) == {0, 1}


def test_inner_groups_need_adequate_class_support():
    rows = [{'model_1_target': i % 2, 'global_group': 'group-' + str(i)} for i in range(4)]
    with pytest.raises(ValueError, match='Insufficient protected'):
        inner_partitions(rows, 42)
