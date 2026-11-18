import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accepted_plant import ecotox_response, inhibition_label
from accepted_plant_models import chemical_weights, partitions


def test_accepted_missing_and_cross_threshold_responses_remain_unknown():
    assert inhibition_label(None) is None
    assert inhibition_label('nan') is None
    assert inhibition_label(30) is None
    assert inhibition_label(40, '>') == 1
    assert inhibition_label(40, '<') is None
    assert inhibition_label(20, '<') == 0
    assert inhibition_label(20, '>') is None
    assert inhibition_label(-60) == 0


def test_direction_and_endpoint_do_not_invent_numeric_no_effect():
    row = {'observed_response': 'NR', 'effect_direction': 'NEF', 'qualifier': ''}
    assert ecotox_response(row) == (None, None)
    assert ecotox_response(row | {'observed_response': '118', 'effect_direction': 'INC'}) == (-118, 0)
    assert ecotox_response(row | {'observed_response': '80', 'effect_direction': 'DEC'}) == (80, 1)
    assert ecotox_response(row | {'observed_response': '80', 'effect_direction': 'NR'}) == (None, None)


def test_training_weights_give_equal_total_mass_to_repeated_structures():
    rows = [{'full_key': 'a'}, {'full_key': 'a'}, {'full_key': 'b'}]
    w = chemical_weights(rows)
    assert w[0] + w[1] == pytest.approx(w[2])
    assert w.sum() == pytest.approx(3)


def test_publication_and_chemical_splits_protect_the_declared_axis():
    rows = [{'label': (ref + compound) % 2, 'reference_id': f'R{ref}',
             'full_key': f'K{compound}', 'connectivity': f'C{compound}', 'scaffold': f'S{compound}'}
            for ref in range(6) for compound in range(6)]
    for protocol, field in [('publication', 'reference_id'), ('chemical_group', 'full_key')]:
        splits = partitions(rows, protocol)
        assert len(splits) == 5
        for train, test in splits:
            assert not {rows[i][field] for i in train} & {rows[i][field] for i in test}
