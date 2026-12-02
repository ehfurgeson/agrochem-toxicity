import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_validation import assign_folds, grouped_targets, source_audit


def test_secondary_reclassification_keeps_original_and_unknown_edges():
    audit = source_audit([
        {'protected_source_ids': '["book"]', 'primary_status': 'reviewed_traceable_secondary',
         'full_key': 'A', 'evidence_id': 'book:A'},
        {'protected_source_ids': '["unknown"]', 'primary_status': '',
         'full_key': 'C', 'evidence_id': 'C'}])
    rows = [{'full_key': k, 'connectivity': k, 'scaffold': k, 'source_lineage_ids': studies,
             'protected_source_ids': source} for k, studies, source in
            [('A', ['study'], ['book']), ('B', ['study'], []),
             ('C', [], ['book', 'unknown']), ('D', [], ['unknown'])]]
    groups = {r['full_key']: r['global_group'] for r in grouped_targets(rows, audit, 'primary_joint')}
    assert groups['A'] == groups['B']
    assert groups['C'] == groups['D']
    assert groups['A'] != groups['C']
    assert len({r['global_group'] for r in grouped_targets(rows, audit, 'all_sources')}) == 1
    with pytest.raises(ValueError):
        grouped_targets(rows, audit, 'unrecognized')


def test_global_folds_are_deterministic_and_cross_task_protected():
    rows = [{'full_key': str(i), 'global_group': str(i // 2),
             'model_1_target': i % 2, 'model_2_target': i % 2} for i in range(40)]
    a, support = assign_folds(rows)
    assert a == assign_folds(list(reversed(rows)))[0]
    assert all(r['status'] == 'SUPPORTED_DEVELOPMENT' for r in support.values())
    for group in {r['global_group'] for r in a}:
        assert len({r['fold'] for r in a if r['global_group'] == group}) == 1


def test_insufficient_full_source_support_is_preserved():
    rows = [{'full_key': str(i), 'global_group': 'positive' if i < 10 else str(i),
             'model_1_target': int(i < 10), 'model_2_target': int(i < 10)} for i in range(30)]
    assigned, support = assign_folds(rows)
    assert assigned == []
    assert support['model_1']['class_groups']['1'] == 1
    assert support['model_1']['status'] == 'INSUFFICIENT_GROUP_SUPPORT'
