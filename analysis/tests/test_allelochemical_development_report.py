import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_development_report import bootstrap, nested_rule_result


def cases():
    return [{'full_key': str(i), 'global_group': str(i), 'actual': i % 2,
             'probability': .1 if i % 2 == 0 else .9, 'similarity': .8,
             'threshold': .2, 'domain': .3} for i in range(20)]


def test_nested_rule_denominators_and_qualification_status():
    rows = cases()
    rows[1].update(probability=None, similarity=None)
    result = nested_rule_result(rows)
    assert result['coverage'] == .5
    assert result['all_case_fnr'] == 0
    assert result['allelochemical_retention'] == 1
    assert result['qualification_status'] == 'NOT_RUN'
    assert 'not an exact' in result['bound_interpretation']
    assert nested_rule_result([])['observed_for'] is None


def test_conditional_group_intervals_are_reproducible_not_independence_claims():
    first = bootstrap(cases(), 30)
    assert first == bootstrap(cases(), 30)
    assert first['groups'] == 20
    assert first['macro_f1']['lower'] == pytest.approx(1.)
    assert 'excludes retraining' in first['interpretation']
