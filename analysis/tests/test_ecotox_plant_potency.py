"""Synthetic contract checks; fixtures are not experimental measurements."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ecotox_plant_potency import FIELDS, POLICY, context_support, observations


@pytest.fixture
def native():
    row = dict.fromkeys((*FIELDS, 'doi'), '')
    row.update(source_record_id='one', dtxsid='D1', source_chemical_id='123', endpoint='EC50',
               plant_species='Plant fixture', measurement='BMAS', effect_direction='NC')
    result = {'conc1_mean': '2.5', 'conc1_mean_op': '', 'conc1_unit': 'ug/L',
              'conc1_type': 'A', 'chem_analysis_method': 'U', 'effect_pct_mean': 'NR'}
    return row, result


def review(native, **changes):
    row, result = native
    row = row | {'source_record_json': json.dumps({
        'result': result | changes, 'test': {'reference_number': 'R1'}})}
    return observations([row], {'D1': {'K1'}}, {
        'K1': {'identity_status': 'valid', 'connectivity': 'C1', 'scaffold': 'S1'}},
        {}, json.loads(POLICY.read_text()))


def test_native_endpoint_is_not_a_percent_response_or_an_administered_dose(native):
    [record], [audit] = review(native)
    assert record['potency_value'] == '2.5' and record['potency_unit'] == 'ug/L'
    assert record['relation'] == '=' and record['value_kind'] == 'uncensored'
    assert record['effect_direction'] == 'NC' and record['chemical_analysis_method'] == 'U'
    assert record['primary_source_review'] == 'unverified'
    assert 'signed_inhibition_percent' not in record and 'label' not in record
    assert audit['status'] == 'retained_provider_endpoint'


def test_bounds_remain_bounds_and_do_not_enter_uncensored_support(native):
    [record], _ = review(native, conc1_mean_op='>=')
    assert record['potency_value'] == '2.5' and record['relation'] == '>='
    assert record['value_kind'] == 'censored'
    [support] = context_support([record])
    assert support['uncensored_rows'] == 0 and support['proxy_joint_groups'] == 0


@pytest.mark.parametrize('changes,reason', [
    ({'conc1_mean': 'NR'}, 'missing_or_nonpositive'),
    ({'conc1_mean': '0'}, 'missing_or_nonpositive'),
    ({'conc1_mean_op': '?'}, 'unsupported_concentration_qualifier'),
    ({'conc1_unit': 'ppm'}, 'unresolved_native_dose_axis'),
    ({'conc1_type': 'F'}, 'formulation_or_unresolved'),
    ({'conc2_mean': '1', 'conc2_unit': 'ug/L', 'conc2_type': 'T'}, 'multiple_concentration_slots'),
])
def test_ambiguous_or_incompatible_native_values_stay_in_audit(native, changes, reason):
    retained, [audit] = review(native, **changes)
    assert not retained and audit['status'] == 'held' and reason in audit['reason']
    assert json.loads(audit['native_concentration_slots'])[0]['mean'] == changes.get('conc1_mean', '2.5')


def test_noec_is_outside_the_potency_frame_and_never_becomes_inactivity(native):
    row, result = native
    retained, [audit] = review((row | {'endpoint': 'NOEC'}, result))
    assert not retained and audit['status'] == 'outside_frame'


def test_duplicate_results_fail_and_source_cas_mismatch_cannot_use_an_identity(native):
    row, result = native
    row['source_record_json'] = json.dumps({'result': result, 'test': {'reference_number': 'R1'}})
    policy = json.loads(POLICY.read_text())
    identities = {'K1': {'identity_status': 'valid', 'connectivity': 'C1', 'scaffold': 'S1'}}
    with pytest.raises(ValueError, match='unique nonempty'):
        observations([row, row], {'D1': {'K1'}}, identities, {}, policy)
    retained, [audit] = observations([row], {'D1': {'K1'}}, identities,
        {'D1': {'source_cas_digits': 'different'}}, policy)
    assert not retained and 'unresolved_structure' in audit['reason']


def test_source_reference_counts_do_not_create_independent_joint_groups(native):
    [record], _ = review(native)
    other = record | {'observation_id': 'two', 'reference_id': 'another_reference'}
    [support] = context_support([record, other])
    assert support['provider_reference_ids'] == 2 and support['proxy_joint_groups'] == 1
    assert support['strict_task_status'].startswith('held_primary')
