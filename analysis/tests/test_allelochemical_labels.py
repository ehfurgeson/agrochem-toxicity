import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_labels import POLICY, build, run
from data_sprint import sha256
from structure import structure_features


def evidence(tier='P1', smiles='CCO', **updates):
    return {'evidence_id': tier, 'full_key': structure_features(smiles)['structure_inchikey'],
            'canonical_smiles': smiles, 'compound_name': 'fixture', 'evidence_tier': tier,
            'evidence_route': tier, 'source_id': 'doi:fixture', 'source_locator': 'Table 1',
            'reviewer': 'fixture reviewer', 'review_date': '2026-12-02',
            'identity_status': 'exact_form_verified', 'primary_status': 'reviewed_primary',
            'explicit_allelochemical_designation': True, 'natural_occurrence_supported': True,
            'experimental_inhibition_supported': True, 'reported_inhibition': True,
            'support_rationale': 'Supported controlled inhibitory response, including uncertainty',
            'commercial_status_supported': True, 'accepted_dietary_membership': True,
            'tested_low_reviewed': True, 'response_quantity': 'percent_inhibition',
            'normalized_inhibition': 10, 'endpoint': 'root length', 'plant_species': 'fixture',
            'dose': 1, 'dose_basis': 'mol/L', 'duration': '24h', 'control_basis': 'vehicle',
            'positive_search': {'terms': 'ethanol allelopathy', 'databases': ['PubMed'],
                                'date': '2026-12-02', 'identifiers': ['fixture'],
                                'review_outcome': 'no_qualifying_positive_found',
                                'uncertainty': 'conditional on search'}, **updates}


@pytest.mark.parametrize('tier', ['P1', 'P2'])
def test_independent_positive_routes_and_no_40_percent_requirement(tier):
    _, targets = build([evidence(tier, normalized_inhibition=5)])
    assert targets[0]['model_1_target'] == targets[0]['model_2_target'] == 1


@pytest.mark.parametrize('negative', ['N1', 'N2', 'N3'])
def test_global_precedence_preserves_roles(negative):
    _, targets = build([evidence('P2'), evidence(negative)])
    assert targets[0]['positive_precedence_applied']
    assert targets[0]['supported_evidence_tiers'] == sorted(['P2', negative])
    assert targets[0]['model_1_target'] == targets[0]['model_2_target'] == 1


def test_p3_is_sensitivity_only_and_never_silently_overrides_negative():
    _, targets = build([evidence('P3'), evidence('N2')])
    assert targets[0]['model_1_target'] is None
    assert targets[0]['model_2_target'] == 0
    assert targets[0]['model_1_permissive_target'] == targets[0]['model_2_permissive_target'] == 1


@pytest.mark.parametrize('updates', [
    {'identity_status': 'connectivity_only'}, {'material_contradiction': True},
    {'primary_status': 'native_provider_confirmed_primary_unresolved'},
    {'original_review_disposition': 'Held'}, {'reviewer': None},
    {'source_snapshot': '/does/not/exist'}, {'full_key': 'wrong-key'},
])
def test_uncertain_evidence_cannot_create_positive(updates):
    ledger, targets = build([evidence('P2', **updates)])
    assert ledger[0]['policy_disposition'] == 'held'
    assert targets[0]['model_1_target'] is None
    assert targets[0]['model_2_target'] is None


def test_missing_activity_or_toxicity_is_not_negative():
    _, targets = build([evidence('U', toxicity_prediction=0)])
    assert targets[0]['model_1_target'] is targets[0]['model_2_target'] is None
    _, targets = build([evidence('N2', positive_search={})])
    assert targets[0]['supported_evidence_tiers'] == ['N2']
    assert targets[0]['model_2_target'] is None


def test_potency_is_not_a_low_percent_response():
    _, targets = build([evidence('N3', response_quantity='IC50')])
    assert targets[0]['model_2_target'] is None


def test_source_hash_native_values_and_non_overwriting_release(tmp_path):
    source = tmp_path / 'source.txt'
    source.write_text('source bytes')
    row = evidence('P2', source_snapshot=str(source), source_sha256=sha256(source),
                   native_value='0.0050', native_unit='mg/L', native_qualifier='<')
    input_path = tmp_path / 'evidence.json'
    input_path.write_text(json.dumps([row]))
    run(input_path, tmp_path / 'release', POLICY)
    with pytest.raises(FileExistsError):
        run(input_path, tmp_path / 'release', POLICY)
    ledger, _ = build([row])
    assert [ledger[0][k] for k in ('native_value', 'native_unit', 'native_qualifier')] == [
        '0.0050', 'mg/L', '<']
    source.write_text('changed')
    with pytest.raises(ValueError, match='hash mismatch'):
        build([row])


def test_mirrors_do_not_create_more_structures_or_lineages():
    row = evidence(source_lineage_id='study', lineage_verified=True)
    _, targets = build([row, {**row, 'evidence_id': 'mirror', 'source_id': 'mirror'}])
    assert len(targets) == 1
    assert targets[0]['source_lineage_ids'] == ['study']


def test_historical_label_interface_untouched():
    # Pin the starting interface without requiring full Git history in a clone.
    assert sha256(Path(__file__).parents[1] / 'labels.py') == (
        'de58a73de3beac73a2a3eb81f2f636706814fc63d4acd470e4e9d88acbc0e6c1')


def test_secondary_designation_preserves_source_dependence_without_inventing_original_lineage():
    _, targets = build([evidence(primary_status='reviewed_traceable_secondary',
                                protected_source_ids=['review-doi'])])
    assert targets[0]['model_1_target'] == 1
    assert targets[0]['source_lineage_ids'] == []
    assert targets[0]['protected_source_ids'] == ['review-doi']


def test_nonfinite_low_response_cannot_create_negative():
    _, targets = build([evidence('N3', normalized_inhibition=float('-inf'))])
    assert targets[0]['model_2_target'] is None
