import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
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


def test_source_panels_remain_distinct_with_identical_species_and_physical_context():
    policy = json.loads(POLICY.read_text())
    crop = observations()[0] | {'assay_context_id': 'crop'}
    weed = crop | {'observation_id': 'weed', 'assay_context_id': 'weedy_population'}
    [task], contexts = describe([crop, weed], policy)
    assert task['rows'] == 2 and task['source_lineages'] == 1
    assert task['dose_series'] == 2
    assert {c['assay_context_id'] for c in contexts} == {'crop', 'weedy_population'}
    assert all(c['rows'] == 1 for c in contexts)
    assert task['joint_split_status'] == 'INFEASIBLE_SPLIT'


def test_strict_inventory_keeps_cultivar_time_and_response_basis_separate():
    policy = json.loads(POLICY.read_text())
    base = observations()[0] | {'review_decision': 'accept', 'cultivar': 'fixture',
                                'response_basis': 'percent_inhibition', 'native_unit': '%'}
    other = base | {'observation_id': 'other', 'cultivar': 'another'}
    tasks, _ = describe([base, other], policy, strict=True)
    assert len(tasks) == 2
    assert all(t['distinct_exact_contexts'] == 1 for t in tasks)
    assert describe([base | {'review_decision': ''}], policy, strict=True) == ([], [])
