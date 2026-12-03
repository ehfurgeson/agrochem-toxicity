import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ensemble_review import audit_holdout, read_csv, review

EXAMPLE = Path(__file__).resolve().parents[2] / 'docs/data/example'


@pytest.fixture
def inputs():
    return [*[read_csv(EXAMPLE / name) for name in ('identities.csv', 'predictions.csv', 'observations.csv')],
            json.loads((EXAMPLE / 'policy.json').read_text())]


def test_queue_keeps_missing_axes_conflicts_and_native_accounting(inputs):
    result = review(*inputs)
    assert result['counts'] == {'native_rows': 5, 'valid_native_rows': 4, 'valid_exact_forms': 3,
                                'cards': 3, 'complete_in_domain_profiles': 1,
                                'selected_for_evidence_review': 1, 'held': 2, 'qualified': 0}
    missing = next(r for r in result['cards'] if 'missing_axis:membership_natural' in r['hold_reasons'])
    assert missing['axes']['membership_natural']['status'] == 'unknown'
    assert 'missing_axis:daphnia_ec50' in missing['hold_reasons']
    adverse = next(r for r in result['cards'] if 'known_adverse_measurement:rat_oral_ld50' in r['hold_reasons'])
    axis = adverse['axes']['rat_oral_ld50']
    assert float(axis['observations'][0]['estimate']) == 10
    assert float(axis['prediction']['estimate']) == 1000
    assert adverse['state'] == 'held'
    assert review(*[list(reversed(v)) for v in inputs[:3]], inputs[3]) == result


@pytest.mark.parametrize('field,value', [('unit', 'mg/L'), ('direction', 'lower'),
                                         ('context_id', 'another-route'), ('role', 'observed')])
def test_bad_quantity_or_prediction_role_cannot_enter_card(inputs, field, value):
    predictions = inputs[1]
    row = next(r for r in predictions if r['task_id'] == 'rat_oral_ld50')
    row[field] = value
    with pytest.raises(ValueError):
        review(*inputs)


def test_duplicate_models_and_estimates_without_uncertainty_are_rejected(inputs):
    inputs[1].append(dict(inputs[1][0], model_version='other-version'))
    with pytest.raises(ValueError, match='Select exactly one'):
        review(*inputs)
    inputs[1].pop()
    inputs[1][0]['uncertainty_unavailable_reason'] = ''
    with pytest.raises(ValueError, match='uncertainty'):
        review(*inputs)


def test_bounds_are_retained_and_cannot_be_converted_to_favorable_exact_values(inputs):
    inputs[2][0].update(relation='<', estimate='10')
    result = review(*inputs)
    held = next(r for r in result['cards'] if r['full_key'] == inputs[2][0]['full_key'])
    assert 'known_adverse_measurement:rat_oral_ld50' in held['hold_reasons']
    assert held['axes']['rat_oral_ld50']['observations'][0]['relation'] == '<'
    assert float(held['favorable_vector']['rat_oral_ld50']) == 1000


def test_unfavorable_measurement_conflicts_never_disappear_in_a_median(inputs):
    inputs[2].append(dict(inputs[2][0], observation_id='conflict', estimate='2000'))
    result = review(*inputs)
    held = next(r for r in result['cards'] if r['full_key'] == inputs[2][0]['full_key'])
    assert 'conflicting_measurements:rat_oral_ld50' in held['hold_reasons']
    assert 'rat_oral_ld50' not in held['favorable_vector']
    assert len(held['axes']['rat_oral_ld50']['observations']) == 2


def test_agreeing_measurements_retain_both_sources_and_the_axis(inputs):
    inputs[2].append(dict(inputs[2][0], observation_id='second-source'))
    result = review(*inputs)
    card = next(r for r in result['cards'] if r['full_key'] == inputs[2][0]['full_key'])
    assert card['favorable_vector']['rat_oral_ld50'] == 10
    assert len(card['axes']['rat_oral_ld50']['observations']) == 2


def test_pareto_fronts_respect_adverse_axis_and_budget(inputs):
    identities, predictions, _, policy = inputs
    first = identities[0]['full_key']
    second = identities[1]['full_key']
    complete = [copy.deepcopy(r) for r in predictions if r['full_key'] == first]
    counterparts = [dict(r, full_key=second) for r in complete]
    for row in counterparts:
        if row['task_id'] == 'weed_response':
            row['estimate'] = '80'
        if row['task_id'] == 'crop_response':
            row['estimate'] = '5'
    result = review(identities[:2], [*complete, *counterparts], [], policy)
    assert next(r for r in result['cards'] if r['full_key'] == first)['pareto_front'] == 1
    assert next(r for r in result['cards'] if r['full_key'] == second)['state'] == 'selected_for_evidence_review'


def test_cross_lane_study_overlap_is_rejected_even_with_different_task_names():
    training = [{'full_key': 'a', 'chemical_group': 'a', 'source_lineage_id': 'paper', 'task': 'membership'}]
    test = [{'full_key': 'b', 'chemical_group': 'b', 'source_lineage_id': 'paper', 'task': 'plant'}]
    with pytest.raises(ValueError, match='Cross-task'):
        audit_holdout(training, test)
