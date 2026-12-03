import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from within_task_ensemble import compare


def cases(values):
    return [{'case_id': str(i), 'fold': str(i), 'group': str(i), 'actual': str(i % 2),
             'estimate': value, 'task': 'fixture', 'unit': 'probability'} for i, value in enumerate(values)]


def test_mean_is_paired_and_missing_model_never_becomes_negative():
    left, right = cases([.9, .8, .1, None]), cases([.1, .8, .1, .7])
    result = compare(left, right, classification=True)
    assert result['eligible'] == 4 and result['common_scored'] == 3
    assert result['cases'][3]['mean'] is None
    assert result['metrics'][2]['coverage'] == .75
    assert result['metrics'][2]['positive_recall_all_eligible'] == .5
    assert result['status'] == 'RETROSPECTIVE_DEVELOPMENT_NOT_PROMOTED'
    assert compare(list(reversed(left)), list(reversed(right)), classification=True) == result


@pytest.mark.parametrize('field,value', [('actual', '99'), ('fold', '99'), ('group', 'other'),
                                         ('unit', 'mg/L'), ('task', 'different')])
def test_pairing_rejects_incompatible_targets_memberships_and_units(field, value):
    left, right = cases([.2, .8]), cases([.3, .7])
    right[0][field] = value
    with pytest.raises(ValueError, match='must agree'):
        compare(left, right, classification=True)


def test_fold_name_alone_cannot_hide_repeated_protected_group():
    left, right = cases([.2, .8]), cases([.3, .7])
    left[1]['group'] = right[1]['group'] = '0'
    with pytest.raises(ValueError, match='crosses saved OOF folds'):
        compare(left, right, classification=True)
