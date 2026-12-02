import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_inventory import registry
from allelochemical_splits import freeze


def cases():
    return [{'full_key': f'key{i}', 'connectivity': f'conn{i}', 'scaffold': f'scaffold{i}',
             'source_lineage_ids': [f'lineage{i}'], 'model_1_target': i % 2,
             'model_2_target': i % 2} for i in range(20)]


def test_representative_selection_does_not_use_labels():
    rows = cases()
    rows[1]['scaffold'] = rows[0]['scaffold']
    group = registry(rows)[0]['global_group']
    plan = {'group_roles': {group: 'qualification'}, 'qualification_group_count': 1,
            'selection_seed': 'frozen', 'population': 'fixture frame',
            'sampling_design': 'group representatives', 'evidence_cutoff': '2026-12-02'}
    exposure = {r['full_key']: 'unused_verified' for r in rows}
    result = freeze(rows, plan, exposure)
    for r in rows:
        r['model_1_target'] = 1 - r['model_1_target']
        r['model_2_target'] = None
    assert result[2] == freeze(rows, plan, exposure)[2]
    memberships = result[0]
    assert all(r['partition'] == 'qualification' for r in memberships[:2])
    assert not ({r['global_group'] for r in memberships if r['partition'] == 'development'} &
                {r['global_group'] for r in memberships if r['partition'] == 'qualification'})


def test_unknown_or_exposed_groups_cannot_enter_qualification():
    rows = cases()
    group = registry(rows)[0]['global_group']
    plan = {'group_roles': {group: 'qualification'}, 'qualification_group_count': 1}
    for exposure in ({}, {r['full_key']: 'previously_evaluated' for r in rows}):
        with pytest.raises(ValueError, match='historical exposure'):
            freeze(rows, plan, exposure)


def test_class_support_deficit_is_explicit():
    _, folds, frame, support = freeze(cases()[:4], {}, {})
    assert folds == frame == []
    assert support['model_1']['status'] == 'INSUFFICIENT_GROUP_SUPPORT'
    assert support['model_1']['class_group_deficits'] == {'0': 3, '1': 3}


def test_connectivity_and_shared_lineage_transitively_protect_both_tasks():
    rows = cases()
    rows[1]['connectivity'] = rows[0]['connectivity']
    rows[2]['source_lineage_ids'] = rows[1]['source_lineage_ids']
    records, folds, _, _ = freeze(rows, {}, {})
    assert len({r['global_group'] for r in records if r['full_key'] in {'key0', 'key1', 'key2'}}) == 1
    assert len({r['fold'] for r in folds if r['full_key'] in {'key0', 'key1', 'key2'}}) == 1
