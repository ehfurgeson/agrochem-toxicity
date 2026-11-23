import json

import pytest

from plant_task_inventory import POLICY, describe


def observations():
    base = {
        'disposition': 'accepted', 'evidence_class': 'derived_from_measured',
        'endpoint': 'root_length', 'plant_species': 'Lepidium sativum',
        'duration': '5', 'duration_unit': 'd', 'medium': 'filter paper',
        'dose_basis': 'molar', 'dose_unit': 'uM', 'tissue': 'radicle', 'vehicle': 'water',
        'control_basis': 'matched', 'normalized_qualifier': '=', 'assay_id': 'series',
        'assay_context_id': 'context', 'full_key': 'one', 'connectivity': 'one',
        'scaffold': 'common', 'source_lineage_id': 'paper-a',
    }
    numeric = [dict(base, observation_id=str(i), dose=str(i + 1), normalized_inhibition_percent=v)
               for i, v in enumerate((-20, 20, 30, 40))]
    return [
        *numeric,
        dict(base, observation_id='bound', dose='6', normalized_qualifier='>',
             normalized_inhibition_percent=40),
        dict(base, observation_id='', disposition='quarantined', normalized_inhibition_percent=0),
        dict(base, observation_id='prediction', evidence_class='predicted'),
    ]


def test_inventory_preserves_numeric_grain_and_band_support():
    policy = json.loads(POLICY.read_text())
    rows = observations()
    expected = describe(rows, policy)
    assert describe(reversed(rows), policy) == expected
    [task], [context] = expected
    assert task['status'] == 'shared_only_exploratory'
    assert (task['rows'], task['exact_numeric'], task['unique_structures']) == (5, 4, 1)
    assert (task['low'], task['medium'], task['high'], task['low_structures']) == (2, 1, 1, 1)
    assert task['series_at_least_three_doses'] == 1
    assert task['joint_split_status'] == 'INFEASIBLE_SPLIT'
    assert context['duration_band'] == '72–168h'
    assert context['source_lineage_id'] == 'paper-a'


def test_inventory_rejects_overlapping_release_observation_ids():
    policy = json.loads(POLICY.read_text())
    rows = observations()
    with pytest.raises(ValueError, match='Overlapping review releases'):
        describe([*rows, rows[0]], policy)
