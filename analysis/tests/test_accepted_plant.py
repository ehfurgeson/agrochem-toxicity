import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accepted_plant import ecotox_basis, ecotox_continuous_rows, ecotox_response, inhibition_label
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
    row = {'observed_response': 'NR', 'effect_direction': 'NEF', 'qualifier': '',
           'response_basis': 'percent_change'}
    assert ecotox_response(row) == (None, None)
    assert ecotox_response(row | {'observed_response': '118', 'effect_direction': 'INC'}) == (-118, 0)
    assert ecotox_response(row | {'observed_response': '80', 'effect_direction': 'DEC'}) == (80, 1)
    assert ecotox_response(row | {'observed_response': '80', 'effect_direction': 'NR'}) == (None, None)


def test_percent_control_is_converted_before_response_classification():
    row = {'observed_response': '70', 'effect_direction': 'DEC', 'qualifier': '',
           'response_basis': 'percent_control'}
    assert ecotox_response(row) == (30, None)
    assert ecotox_response(row | {'observed_response': '95'}) == (5, 0)
    assert ecotox_response(row | {'observed_response': '40'}) == (60, 1)
    assert ecotox_response(row | {'observed_response': '120', 'effect_direction': 'INC'}) == (-20, 0)
    assert ecotox_response(row | {'observed_response': '80', 'qualifier': '>='}) == (20, 0)
    assert ecotox_response(row | {'observed_response': '60', 'qualifier': '<='}) == (40, 1)
    assert ecotox_response(row | {'response_basis': 'unknown'}) == (None, None)


@pytest.fixture
def continuous_source():
    fields = ['source_record_id', 'source_assay_id', 'plant_species', 'endpoint', 'measurement',
              'response_site', 'concentration', 'concentration_unit', 'duration', 'duration_unit',
              'exposure_duration', 'exposure_duration_unit', 'control_context', 'organism_habitat',
              'media_type', 'chemical_name', 'dtxsid', 'source_locator', 'observed_response',
              'qualifier', 'doi', 'effect_direction']
    row = dict.fromkeys(fields, '') | {
        'source_record_id': 'one', 'observed_response': '70', 'effect_direction': 'DEC',
        'dtxsid': 'D1', 'endpoint': 'NOEC', 'source_record_json': json.dumps({
            'test': {'reference_number': 'R1'},
            'result': {'effect_pct_comments': 'PERCENT OF CONTROL'},
        }),
    }
    identity = {'K1': {'identity_status': 'valid', 'connectivity': 'C1',
                       'scaffold': 'S1', 'smiles': 'CCO'}}
    return row, {'D1': {'K1'}}, identity


def test_continuous_recovers_intermediates_without_binary_or_primary_admission(continuous_source):
    row, mapping, identities = continuous_source
    retained, audit = ecotox_continuous_rows([row], mapping, identities, set())
    assert retained[0]['signed_inhibition_percent'] == 30
    assert retained[0]['binary_label'] == ''
    assert retained[0]['reference_id'] == 'ecotox_ref:r1'
    assert retained[0]['baseline_overlap'] == 'false'
    assert retained[0]['identity_scope'] == 'unique_DTXSID_crosswalk_not_primary_tested_form_review'
    assert audit[0]['status'] == 'retained_provider_continuous'
    missing = row | {'observed_response': 'NR'}
    assert ecotox_continuous_rows([missing], mapping, identities, set())[0] == []


@pytest.mark.parametrize('comment,direction,value,expected', [
    ('PERCENT OF CONTROL', 'DEC', '70', 30),
    ('PERCENT INCREASE', 'INC', '20', -20),
    ('OF CONTROL, SIGNIFICANT INCREASE', 'INC', '20', -20),
])
def test_continuous_bounds_reverse_for_decreasing_transforms(
        continuous_source, comment, direction, value, expected):
    row, mapping, identities = continuous_source
    row = row | {'qualifier': '<', 'effect_direction': direction, 'observed_response': value,
                 'source_record_json': json.dumps({'test': {'reference_number': 'R1'},
                     'result': {'effect_pct_comments': comment}})}
    retained, _ = ecotox_continuous_rows([row], mapping, identities, {'ECOTOX:one'})
    assert retained[0]['signed_inhibition_percent'] == expected
    assert retained[0]['normalized_qualifier'] == '>'
    assert retained[0]['baseline_overlap'] == 'true'


def test_continuous_identity_ambiguity_and_duplicate_results_fail_closed(continuous_source):
    row, mapping, identities = continuous_source
    retained, audit = ecotox_continuous_rows([row], {'D1': {'K1', 'K2'}}, identities, set())
    assert not retained
    assert audit[0]['status'] == 'missing_or_ambiguous_structure'
    with pytest.raises(ValueError, match='Duplicate native'):
        ecotox_continuous_rows([row, row], mapping, identities, set())
    assert not ecotox_continuous_rows([row | {'qualifier': 'unparsed'}],
                                     mapping, identities, set())[0]


@pytest.mark.parametrize('comment,basis', [
    ('PERCENT OF CONTROL', 'percent_control'), ('OF CONTROL, FROM GRAPH', 'percent_control'),
    ('PERCENT CONTROL', 'percent_control'), ('PERCENTAGE OF CONTROL', 'percent_control'),
    ('PERCENT REDUCTION', 'percent_change'), ('PERCENT INCREASE OVER CONTROL', 'percent_change'),
    ('FROM GRAPH', 'unknown'), ('', 'unknown'),
])
def test_response_scale_requires_explicit_native_documentation(comment, basis):
    assert ecotox_basis({'effect_pct_comments': comment}) == basis


def test_cl20_increase_over_control_is_low_not_high_inhibition():
    """Rocheleau et al. 2008: CL-20 had no adverse effect on ryegrass growth."""
    comment = 'OF CONTROL, FROM GRAPH, SIGNIFICANT INCREASE OVER CONTROL'
    assert ecotox_basis({'effect_pct_comments': comment}) == 'percent_control'
    row = {'observed_response': '20', 'effect_direction': 'INC', 'qualifier': '~',
           'response_basis': 'percent_control', 'effect_pct_comments': comment}
    assert ecotox_response(row) == (-20, 0)
    # 8% of control is 92% inhibition. Direction INC does not override a bare scale comment.
    lemna = row | {'observed_response': '8', 'qualifier': '',
                   'effect_pct_comments': 'PERCENT OF CONTROL'}
    assert ecotox_response(lemna) == (92, 1)
    documented_decrease = row | {'observed_response': '40', 'qualifier': '',
                                 'effect_pct_comments': 'PERCENT OF CONTROL, DECREASE'}
    assert ecotox_response(documented_decrease) == (60, 1)
    # Extra wording that is neither increase nor a bare scale stays unlabeled.
    ambiguous = row | {'observed_response': '20', 'qualifier': '',
                       'effect_pct_comments': 'OF CONTROL, FROM GRAPH'}
    assert ecotox_response(ambiguous) == (None, None)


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
