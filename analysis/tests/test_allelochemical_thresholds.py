import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_thresholds import decision, evaluate, select


def test_abstention_and_operational_denominators():
    rows = [{'actual': 0, 'probability': .1, 'similarity': .9},
            {'actual': 1, 'probability': .1, 'similarity': .1},
            {'actual': 1, 'probability': None, 'similarity': None}]
    result = evaluate(rows, .1, .5)
    assert result['coverage'] == 1 / 3
    assert result['observed_for'] == result['all_case_fnr'] == 0
    assert result['allelochemical_retention'] == 1
    assert result['abstention_rate'] == 2 / 3
    assert decision(.1, .4, .1, .5) == 'abstain_review'
    assert decision(.1, .5, .1, .5) == 'screen_negative'
    assert decision(.9, .5, .1, .5) == 'prioritize_positive'


def test_empty_unresolved_and_no_qualification_from_search():
    assert evaluate([], .1, 0)['upper_for_95_descriptive'] is None
    result = evaluate([{'actual': None, 'probability': .1, 'similarity': 1}], .1, 0)
    assert result['observed_for'] is None
    assert result['worst_case_upper_for_95'] == 1
    assert select([{'actual': None, 'probability': 0, 'similarity': 1}])[0] is None
    rows = [{'actual': 0, 'probability': .1, 'similarity': 1} for _ in range(100)]
    selected, _ = select(rows)
    assert selected['coverage'] == 1
    assert selected['qualification_status'] == 'NOT_RUN'
    assert selected == select(list(reversed(rows)))[0]
    with pytest.raises(ValueError):
        decision(float('nan'), .5, .1, 0)
