import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_labels import evidence

from allelochemical_chembl_sniff import prepare, run
from allelochemical_release import dump, release, verify_products
from data_sprint import read_csv, sha256


def fixture(tmp_path):
    review = {'version': 'ChEMBL_fixture', 'review_date': '2026-12-09',
              'activity_count': 6, 'license': 'Synthetic fixture', 'attribution': 'Fixture',
              'assays': [], 'documents': {'DOC': {
                  'doi': 'fixture/doi', 'accepted_molecules': ['MEMBER', 'UNRESOLVED'],
                  'assertion': 'explicit', 'supporting_paraphrase': 'Synthetic group claim',
                  'membership_rationale': 'Fixture includes natural and synthetic allelochemicals',
                  'source_qualifiers': 'Mixed collection; not all natural',
                  'context_rationale': 'CONTROL does not inherit the group designation'}}}
    for n in (1, 2):
        aid = f'ASSAY{n}'
        rows = [{'activity_id': n * 10 + i, 'assay_chembl_id': aid,
                 'document_chembl_id': 'DOC', 'molecule_chembl_id': mid,
                 'molecule_pref_name': None, 'canonical_smiles': smiles,
                 'type': 'GI', 'value': value, 'units': '%', 'record_id': i}
                for i, (mid, smiles, value) in enumerate([
                    ('MEMBER', 'CCO', '-20.7' if n == 1 else None),
                    ('CONTROL', 'CCCC', '99'), ('UNRESOLVED', None, None)])]
        data = {'status': {'chembl_db_version': review['version']},
                'assay': {'assay_chembl_id': aid, 'document_chembl_id': 'DOC'},
                'document': {'document_chembl_id': 'DOC', 'doi': 'fixture/doi'},
                'activity_count': len(rows), 'activity_pages': [{
                    'activities': rows, 'page_meta': {'next': None, 'offset': 0, 'total_count': 3}}]}
        path = tmp_path / f'{aid}.json'
        dump(path, data)
        review['assays'].append({'path': str(path), 'sha256': sha256(path), 'assay_id': aid})
    return review


def test_publication_dedup_values_unresolved_and_complete_refit(tmp_path):
    review = fixture(tmp_path)
    records, audit, _, summary = prepare(review)
    assert len(records) == len(audit) == 2
    assert summary['activities_reviewed'] == 6
    assert sum(r['membership_selected'] for r in summary['source_activity_review']) == 4
    mapped = next(r for r in records if r['source_molecule_id'] == 'MEMBER')
    assert mapped['compound_name'] == 'MEMBER'
    assert mapped['source_assay_ids'] == ['ASSAY1', 'ASSAY2']
    assert [r['value'] for r in mapped['source_activities']] == ['-20.7', None]
    assert mapped['source_lineage_id'] == 'doi:fixture/doi'
    assert mapped['lineage_verified'] and mapped['primary_status'] != 'reviewed_primary'
    assert mapped['source_qualifiers'] == 'Mixed collection; not all natural'
    assert next(r for r in records if r['source_molecule_id'] == 'UNRESOLVED')['full_key'] is None
    prior = [evidence('P1', smiles='CC(=O)O'), evidence('N1', smiles='CCCC'),
             evidence('N1', smiles='CCO', evidence_id='ethanol-commercial'),
             evidence('N2', smiles='CCO')]
    base, review_path, out = tmp_path / 'base', tmp_path / 'review.json', tmp_path / 'out'
    with release(base, []) as dest:
        dump(dest / 'candidate_evidence.json', prior)
    dump(review_path, review)
    result = run(base, review_path, out)
    verify_products(out)
    assert result['model_1_classes'] == {'1': 2, '0': 1}
    assert result['training_structures'] == 3 and result['unresolved_membership_rows'] == 1
    assert result['new_model_1_identities'] == 0  # Existing comparator changes through precedence.
    assert result['model_2_changed'] is False and result['model_scores_used_to_filter_data'] is False
    labels = read_csv(out / 'compound_labels.csv')
    ethanol = next(r for r in labels if r['canonical_smiles'] == 'CCO')
    assert ethanol['model_1_target'] == '1' and ethanol['model_2_target'] == '0'
    assert ethanol['positive_precedence_applied'] == 'True'
    assert json.loads((out / 'candidate_evidence.json').read_text())[:len(prior)] == prior


@pytest.mark.parametrize('mutation, message', [
    ('hash', 'hash mismatch'), ('pagination', 'pagination'), ('foreign_key', 'foreign key'),
    ('duplicate', 'Duplicate activity'), ('missing_member', 'membership missing'),
    ('version', 'version mismatch'), ('support', 'group support'),
])
def test_source_integrity_and_membership_scope(tmp_path, mutation, message):
    review = fixture(tmp_path)
    path = Path(review['assays'][1]['path'])
    data = json.loads(path.read_text())
    if mutation == 'hash':
        path.write_text('altered source')
    elif mutation == 'missing_member':
        review['documents']['DOC']['accepted_molecules'].append('ABSENT')
    elif mutation == 'support':
        review['documents']['DOC'].pop('membership_rationale')
    else:
        if mutation == 'pagination':
            data['activity_pages'][0]['page_meta']['next'] = '/more'
        elif mutation == 'foreign_key':
            data['activity_pages'][0]['activities'][0]['document_chembl_id'] = 'OTHER'
        elif mutation == 'duplicate':
            data['activity_pages'][0]['activities'][0]['activity_id'] = 10
        elif mutation == 'version':
            data['status']['chembl_db_version'] = 'other'
        dump(path, data)
        review['assays'][1]['sha256'] = sha256(path)
    with pytest.raises(ValueError, match=message):
        prepare(review)


def test_conflicting_native_graphs_retain_unresolved_claim(tmp_path):
    review = fixture(tmp_path)
    original = copy.deepcopy(review)
    path = Path(review['assays'][1]['path'])
    data = json.loads(path.read_text())
    data['activity_pages'][0]['activities'][0]['canonical_smiles'] = 'CCCO'
    dump(path, data)
    review['assays'][1]['sha256'] = sha256(path)
    records, _, _, _ = prepare(review)
    member = next(r for r in records if r['source_molecule_id'] == 'MEMBER')
    assert member['full_key'] is member['canonical_smiles'] is None
    assert member['membership_verified'] and len(member['source_activities']) == 2
    assert original['documents'] == review['documents']
