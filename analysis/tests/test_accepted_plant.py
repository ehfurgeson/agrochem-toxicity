import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

import pytest
from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accepted_plant import (
    ECOTOX_IDENTITY_POLICY,
    ecotox_basis,
    ecotox_context_support,
    ecotox_continuous_rows,
    ecotox_detail_identity,
    ecotox_response,
    inhibition_label,
    run_ecotox_continuous,
)
from accepted_plant_models import chemical_weights, partitions
from evidence_release import structure
from sprint_toxval import identifier_crosswalk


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
              'qualifier', 'doi', 'effect_direction', 'source_chemical_id']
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


@pytest.fixture
def provider_detail():
    inchi = Chem.MolToInchi(Chem.MolFromSmiles('CCO')).replace('InChI=1S/', 'InChI=1/')
    return {'dtxsid': 'D1', 'casrn': '64-17-5', 'smiles': 'CCO',
            'inchiString': inchi, 'inchikey': Chem.InchiToInchiKey(inchi),
            'multicomponent': 0, 'isMarkush': False}


def test_provider_nonstandard_key_is_preserved_and_graphs_must_agree(provider_detail):
    identity, audit = ecotox_detail_identity(provider_detail, 'D1', '64175')
    assert identity['full_key'] == 'LFQSCWFLJHTTHZ-UHFFFAOYSA-N'
    assert audit['provider_inchikey'] == provider_detail['inchikey']
    assert audit['provider_inchikey'] != identity['full_key']
    assert audit['identity_standardization'] == 'standard_key_derived_from_agreeing_provider_InChI_and_SMILES'
    assert audit['status'] == 'verified_provider_structure_not_primary_tested_form'
    # Matching connectivity alone cannot override an inconsistent molecular graph.
    provider_detail['smiles'] = 'CCN'
    assert ecotox_detail_identity(provider_detail, 'D1', '64175')[0] is None


@pytest.mark.parametrize('field,value', [
    ('casrn', '00-00-0'), ('dtxsid', 'D2'), ('inchikey', 'wrong'),
    ('multicomponent', 1), ('isMarkush', True), ('smiles', 'CCO.[Na+]'),
])
def test_identity_recovery_never_repairs_identifier_or_form_conflicts(provider_detail, field, value):
    assert ecotox_detail_identity(provider_detail | {field: value}, 'D1', '64175')[0] is None


def test_new_crosswalk_applies_only_to_the_reviewed_native_CAS(continuous_source):
    row, mapping, identities = continuous_source
    retained, audit = ecotox_continuous_rows([row], mapping, identities, set(),
        {'D1': {'source_cas_digits': '64175', 'source_sha256': 'a' * 64}})
    assert not retained
    assert audit[0]['status'] == 'missing_or_ambiguous_structure'


def test_context_support_closes_chemical_bridges_between_provider_references(continuous_source):
    row, mapping, identities = continuous_source
    native = [row | {'doi': '10.1234/a'},
              row | {'source_record_id': 'two', 'doi': '10.1234/b'}]
    retained, _ = ecotox_continuous_rows(native, mapping, identities, set())
    [support] = ecotox_context_support(retained)
    assert support['provider_reference_ids'] == 2 and support['proxy_joint_groups'] == 1
    assert support['five_fold_proxy_status'] == 'INFEASIBLE_SPLIT'
    assert support['strict_task_status'].startswith('held_primary')
    retained[1]['media_type'] = 'different medium'
    assert len(ecotox_context_support(retained)) == 2


def test_provider_pair_resolves_ambiguity_in_new_view_without_changing_frozen_inputs(
        tmp_path, continuous_source, provider_detail):
    def save_csv(path, records, fields):
        with path.open('w', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(records)

    def bundle(path, name):
        (path / 'manifest.json').write_text(json.dumps({
            'products': {name: hashlib.sha256((path / name).read_bytes()).hexdigest()}, 'inputs': {},
        }))

    sprint, frozen, baseline, snapshots = [tmp_path / n for n in ('sprint', 'frozen', 'baseline', 'snapshots')]
    inventory = sprint / 'plant-inventory-v2'
    for path in (inventory, frozen, baseline, snapshots):
        path.mkdir(parents=True)
    native = continuous_source[0] | {'source_chemical_id': '64175'}
    with gzip.open(inventory / 'plant_activity_observations.csv.gz', 'wt', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(native))
        writer.writeheader()
        writer.writerow(native)
    bundle(inventory, 'plant_activity_observations.csv.gz')
    a, b = structure('CCO'), structure('CCN')
    identities = [{**{k: identity[k] for k in ('full_key', 'identity_status', 'connectivity', 'scaffold', 'smiles')},
                   'native_id': f'ICE{i}', 'source_cohort': 'ICE'}
                  for i, identity in enumerate((a, b), 1)]
    save_csv(frozen / 'chemical_identity.csv', identities, list(identities[0]))
    save_csv(frozen / 'A_observations.csv', [{'source_record_id': 'ICE1', 'dtxsid': 'D1'}],
             ['source_record_id', 'dtxsid'])
    save_csv(frozen / 'B_predictions.csv', [{'status': 'eligible', 'dtxsid': 'D1', 'full_key': b['full_key']}],
             ['status', 'dtxsid', 'full_key'])
    save_csv(baseline / 'plant_training_observations.csv', [], ['observation_id', 'full_key', 'reference_id'])
    bundle(baseline, 'plant_training_observations.csv')
    payload = json.dumps({'response': provider_detail}).encode()
    (snapshots / 'detail.json').write_bytes(payload)
    review = tmp_path / 'review.json'
    review.write_text(json.dumps({'reviewer_type': 'AI', 'identity_policy': ECOTOX_IDENTITY_POLICY,
        'records': [{'dtxsid': 'D1', 'source_cas_digits': ['64175'], 'status': 'retrieved',
                     'path': 'detail.json', 'sha256': hashlib.sha256(payload).hexdigest()}]}))
    original = {p: p.read_bytes() for folder in (frozen, baseline) for p in folder.iterdir()}
    output = tmp_path / 'release'
    result = run_ecotox_continuous(sprint, frozen, baseline, output,
                                   identity_review=review, identity_snapshots=snapshots)
    assert result['continuous_observations'] == result['observations_with_detail_identity'] == 1
    audit = list(csv.DictReader((output / 'identity_source_audit.csv').open()))
    assert audit[0]['crosswalk_resolution'] == 'provider_pair_resolves_prior_ambiguous_crosswalk'
    assert identifier_crosswalk(frozen)['D1'] == {a['full_key'], b['full_key']}
    assert all(p.read_bytes() == data for p, data in original.items())
    (snapshots / 'detail.json').write_text('corrupt')
    with pytest.raises(ValueError, match='snapshot hash mismatch'):
        run_ecotox_continuous(sprint, frozen, baseline, tmp_path / 'failed',
                              identity_review=review, identity_snapshots=snapshots)
    assert not (tmp_path / 'failed/manifest.json').exists()


@pytest.mark.parametrize('comment,basis', [
    ('PERCENT OF CONTROL', 'percent_control'), ('OF CONTROL, FROM GRAPH', 'percent_control'),
    ('PERCENT CONTROL', 'percent_control'), ('PERCENTAGE OF CONTROL', 'percent_control'),
    ('PERCENT REDUCTION', 'percent_change'), ('PERCENT INCREASE OVER CONTROL', 'percent_change'),
    ('FROM GRAPH', 'unknown'), ('', 'unknown'),
])
def test_response_scale_requires_explicit_native_documentation(comment, basis):
    assert ecotox_basis({'effect_pct_comments': comment}) == basis


def test_cl20_scale_increase_conflict_is_held_pending_primary_review():
    """User review holds result 2063905 instead of choosing -20 or +80."""
    comment = 'OF CONTROL, FROM GRAPH, SIGNIFICANT INCREASE OVER CONTROL'
    assert ecotox_basis({'effect_pct_comments': comment}) == 'percent_control'
    row = {'observed_response': '20', 'effect_direction': 'INC', 'qualifier': '~',
           'response_basis': 'percent_control', 'effect_pct_comments': comment}
    assert ecotox_response(row) == (None, None)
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


def test_continuous_conflicting_scale_keeps_native_audit_without_numeric_label(continuous_source):
    row, mapping, identities = continuous_source
    row = row | {'observed_response': '20', 'effect_direction': 'INC', 'qualifier': '~',
                 'source_record_json': json.dumps({'test': {'reference_number': 'R1'},
                     'result': {'effect_pct_comments': 'OF CONTROL, FROM GRAPH, '
                                'SIGNIFICANT INCREASE OVER CONTROL'}})}
    retained, [audit] = ecotox_continuous_rows([row], mapping, identities, set())
    assert not retained
    assert audit['status'] == 'missing_or_ambiguous_response'
    assert audit['response_basis'] == 'percent_control'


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
