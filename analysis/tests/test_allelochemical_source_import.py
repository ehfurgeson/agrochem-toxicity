import copy
import json
import pickle
import sys
from pathlib import Path

import pytest
from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_commercial import workbook
from test_allelochemical_labels import evidence

from allelochemical_commercial_sniff import prepare as commercial_records
from allelochemical_labels import build
from allelochemical_release import dump, release, verify_products
from allelochemical_source_import import POLICY, prepare, publish
from data_sprint import read_csv, sha256


def member(source, name, smiles, tier='C1'):
    return {
        'evidence_id': name, 'compound_name': name, 'canonical_smiles': smiles,
        'full_key': Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)) if smiles else None,
        'identity_status': 'source_form_mapped' if smiles else 'unresolved',
        'evidence_tier': tier, 'evidence_route': 'source_membership',
        'source_id': 'synthetic-source', 'source_locator': 'table 1, row ' + name,
        'source_snapshot': str(source), 'source_sha256': sha256(source),
        'source_quote': 'Synthetic membership context', 'membership_verified': True,
        'membership_group': 'allelochemical' if tier == 'S1' else 'commercial_herbicide',
        'membership_assertion': 'explicit', 'membership_rationale': 'Synthetic membership fixture',
        'identity_resolution_rationale': 'Literal source form' if smiles else 'Counterion unknown',
        'reviewer': 'fixture', 'review_date': '2026-12-09',
        'primary_status': 'reviewed_traceable_secondary',
    }


def fixture(tmp_path):
    source = tmp_path / 'source.txt'
    source.write_text('synthetic membership context')
    prior = [evidence('P1', smiles='CC(=O)O'), evidence('N1', smiles='CCCC'),
             evidence('N2', smiles='CCO')]
    records = [member(source, 'commercial alcohol', 'CCO'),
               member(source, 'natural alcohol', 'CCO', 'S1'),
               member(source, 'unspecified stereo', 'CC=CC'),
               member(source, 'salt', 'CC(=O)[O-].[Na+]'),
               member(source, 'unresolved', None)]
    base = tmp_path / 'base'
    with release(base, [source]) as dest:
        dump(dest / 'candidate_evidence.json', prior)
    return source, base, prior, records


def test_complete_refit_keeps_claims_abstentions_and_model2(tmp_path):
    source, base, prior, records = fixture(tmp_path)
    unchanged = copy.deepcopy(prior)
    output = tmp_path / 'release'
    result = publish(base, records, [{'evidence_id': r['evidence_id']} for r in records], output,
                     '2026-12-09', [source], {})
    verify_products(output)
    assert result['accepted_membership_rows'] == 5
    assert result['unresolved_membership_rows'] == result['feature_abstentions'] == 1
    assert result['model_1_classes'] == {'1': 2, '0': 3}
    assert result['model_scores_used_to_filter_data'] is False
    combined = json.loads((output / 'candidate_evidence.json').read_text())
    assert combined[:len(prior)] == prior == unchanged
    ledger, targets = build(combined, json.loads(POLICY.read_text()))
    ethanol = next(r for r in targets if r['canonical_smiles'] == 'CCO')
    assert ethanol['model_1_target'] == 1 and ethanol['model_2_target'] == 0
    assert ethanol['positive_precedence_applied']
    assert next(r for r in ledger if r['evidence_id'] == 'commercial alcohol')[
        'positive_search']['review_outcome'] == 'qualifying_positive_found'
    assert next(r for r in ledger if r['evidence_id'] == 'unresolved')[
        'policy_disposition'] == 'retained_membership'
    with (output / 'model_1_raw_development_candidate.pkl').open('rb') as stream:
        model = pickle.load(stream)
    assert set(model['training_keys']) == {r['full_key'] for r in targets
        if r['model_1_target'] is not None and r['feature_status'] == 'valid'}
    assert len(read_csv(output / 'unresolved_memberships.csv')) == 1
    second = tmp_path / 'second'
    repeat = publish(output, records, [{'evidence_id': r['evidence_id']} for r in records], second,
                     '2026-12-09', [source], {})
    assert repeat['new_evidence_records'] == repeat['new_model_1_identities'] == 0
    assert json.loads((second / 'candidate_evidence.json').read_text()) == combined
    assert sha256(second / 'model_1_raw_development_candidate.pkl') == sha256(
        output / 'model_1_raw_development_candidate.pkl')
    with pytest.raises(FileExistsError):
        publish(base, records, [], output, '2026-12-09', [source], {})


def test_missing_context_and_wrong_graph_cannot_create_targets(tmp_path):
    source, _, prior, records = fixture(tmp_path)
    policy = json.loads(POLICY.read_text())
    wrong = copy.deepcopy(records[:1])
    wrong[0]['full_key'] = Chem.MolToInchiKey(Chem.MolFromSmiles('CC'))
    with pytest.raises(ValueError, match='disagree'):
        prepare(prior, wrong, policy, '2026-12-09', [source])
    for field in ('source_quote', 'membership_rationale', 'source_locator'):
        incomplete = copy.deepcopy(records[:1])
        incomplete[0].pop(field)
        ledger, targets = build(incomplete, policy)
        assert ledger[0]['policy_disposition'] == 'held'
        assert targets[0]['model_1_target'] is None
    changed = copy.deepcopy(records)
    changed[0]['membership_rationale'] = 'revised'
    with pytest.raises(ValueError, match='changed'):
        prepare(prior + records, changed, policy, '2026-12-09', [source])
    source.write_text('altered snapshot')
    with pytest.raises(ValueError, match='hash mismatch'):
        build(records, policy)


def test_commercial_source_context_and_conflict_claims(tmp_path):
    source, publication = tmp_path / 'source.xlsx', tmp_path / 'article.xml'
    workbook(source)
    publication.write_text('<article><license>https://creativecommons.org/licenses/by/3.0/</license>'
                           '<p>corresponding parameters of 360 commercial herbicides</p></article>')
    review = {'workbook_sha256': sha256(source), 'publication_sha256': sha256(publication),
              'commercial_context_excerpt': 'corresponding parameters of 360 commercial herbicides',
              'license_url': 'https://creativecommons.org/licenses/by/3.0/', 'expected_rows': 1,
              'review_date': '2026-12-09', 'unresolved_representations': []}
    records, audit = commercial_records(source, publication, review)
    assert records[0]['evidence_tier'] == 'C1'
    assert audit[0]['representation_status'] == 'source_mapped'
    review['unresolved_representations'] = [{'source_row': 6, 'source_name': 'synthetic fixture',
                                            'reason': 'Concrete source representation conflict'}]
    records, audit = commercial_records(source, publication, review)
    assert records[0]['full_key'] is records[0]['canonical_smiles'] is None
    assert records[0]['membership_verified'] and records[0]['source_smiles'] == 'CCO'
    assert audit[0]['representation_status'] == 'unresolved'
    publication.write_text('<article/>')
    with pytest.raises(ValueError, match='hash mismatch'):
        commercial_records(source, publication, review)


def test_successor_policy_does_not_admit_c1_in_old_policies(tmp_path):
    _, _, _, records = fixture(tmp_path)
    for version in (1, 2):
        policy = json.loads((POLICY.parent / f'allelochemical_classification_policy_v{version}.json').read_text())
        _, targets = build(records[:1], policy)
        assert targets[0]['model_1_target'] is None
