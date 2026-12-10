import json
import pickle
import sys
from pathlib import Path

import pytest
from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_labels import evidence

from allelochemical_book_import import POLICY, parse_review, run, validate_identities
from allelochemical_labels import build
from allelochemical_release import dump, release, verify_products
from data_sprint import sha256


def fixture(tmp_path):
    source = tmp_path / 'review.md'
    source.write_text('''# Verified compounds
## Main table
| Compound | Source |
| --- | --- |
| Ethanol | plant A |
| Ethyl alcohol | plant B |
| Methanol | plant C |
| Unknown salt | counterion unspecified |

## Bibliography
| Compound | Study | Evidence |
| --- | --- | --- |
| Propanol | study | diatom inhibition |
''')
    rows = parse_review(source)
    structures = ['CCO', 'CCO', 'CO', None, 'CCCO']
    mappings = {r['row_id']: {
        'compound_name': r['compound_name'], 'canonical_smiles': smiles,
        'full_key': Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)) if smiles else None,
        'rationale': 'Synthetic identity fixture' if smiles else 'Counterion unspecified',
    } for r, smiles in zip(rows, structures, strict=True)}
    identity = tmp_path / 'identities.json'
    dump(identity, {'review_sha256': sha256(source), 'identities': mappings, 'snapshots': {}})
    prior = [evidence('P1', smiles='CC(=O)O'), evidence('N1', smiles='CCO'),
             evidence('N1', smiles='CCCC', evidence_id='commercial-butane'),
             evidence('N2', smiles='CCO')]
    base = tmp_path / 'base'
    with release(base, []) as dest:
        dump(dest / 'candidate_evidence.json', prior)
    return source, identity, base, prior


def test_complete_import_deduplicates_and_refits_with_positive_precedence(tmp_path):
    source, identity, base, prior = fixture(tmp_path)
    output = tmp_path / 'imported'
    result = run(source, base, identity, output, '2026-12-09')
    verify_products(output)
    assert result['table_rows'] == result['accepted_membership_rows'] == 5
    assert result['resolved_rows'] == 4
    assert result['unresolved_rows'] == 1
    assert result['review_unique_full_keys'] == result['new_model_1_positives'] == 3
    assert result['model_1_classes'] == {'0': 1, '1': 4}
    combined = json.loads((output / 'candidate_evidence.json').read_text())
    assert combined[:len(prior)] == prior
    ledger, targets = build(combined, json.loads(POLICY.read_text()))
    ethanol = next(r for r in targets if r['canonical_smiles'] == 'CCO')
    assert ethanol['model_1_target'] == 1
    assert ethanol['model_2_target'] == 0
    assert ethanol['positive_precedence_applied']
    assert any(r['policy_disposition'] == 'retained_scope' for r in ledger)
    with (output / 'model_1_raw_development_candidate.pkl').open('rb') as stream:
        artifact = pickle.load(stream)
    assert set(artifact['training_keys']) == {r['full_key'] for r in targets
                                             if r['model_1_target'] is not None}
    # Frozen source remains usable after the editable notes change.
    source.write_text('edited notes')
    assert build(combined, json.loads(POLICY.read_text()))[1] == targets


def test_reimport_is_idempotent_and_existing_outputs_cannot_be_overwritten(tmp_path):
    source, identity, base, _ = fixture(tmp_path)
    output = tmp_path / 'first'
    run(source, base, identity, output, '2026-12-09')
    second = tmp_path / 'second'
    result = run(source, output, identity, second, '2026-12-09')
    assert result['new_model_1_positives'] == 0
    assert result['actions'] == {'already_imported': 5}
    assert json.loads((output / 'candidate_evidence.json').read_text()) == json.loads(
        (second / 'candidate_evidence.json').read_text())
    with pytest.raises(FileExistsError):
        run(source, base, identity, output, '2026-12-09')


def test_user_skips_are_accounted_for_without_becoming_evidence(tmp_path):
    source, identity, base, _ = fixture(tmp_path)
    mappings = json.loads(identity.read_text())
    skipped = next(k for k, r in mappings['identities'].items()
                   if r['compound_name'] == 'Unknown salt')
    mappings['identities'][skipped].update(skip=True, skip_reason='User requested skip')
    # A source spelling correction retains the original row and its corrected name.
    corrected = next(k for k, r in mappings['identities'].items()
                     if r['compound_name'] == 'Ethyl alcohol')
    mappings['identities'][corrected]['resolved_name'] = 'Ethanol'
    dump(identity, mappings)
    output = tmp_path / 'imported'
    result = run(source, base, identity, output, '2026-12-09')
    assert result['accepted_membership_rows'] == 4
    assert result['user_skipped_rows'] == 1
    assert result['unresolved_rows'] == 0
    records = json.loads((output / 'candidate_evidence.json').read_text())
    assert skipped not in {r['evidence_id'] for r in records}
    row = next(r for r in records if r['evidence_id'] == corrected)
    assert row['compound_name'] == 'Ethanol'
    assert row['source_compound_name'] == 'Ethyl alcohol'


@pytest.mark.parametrize('change', ['omitted_row', 'changed_name', 'wrong_key', 'no_rationale'])
def test_identity_review_fails_on_missing_or_conflicting_mapping(tmp_path, change):
    source, identity, _, _ = fixture(tmp_path)
    mappings = json.loads(identity.read_text())
    first = next(iter(mappings['identities']))
    if change == 'omitted_row':
        mappings['identities'].pop(first)
    else:
        field, value = {'changed_name': ('compound_name', 'changed'),
                        'wrong_key': ('full_key', 'wrong'),
                        'no_rationale': ('rationale', '')}[change]
        mappings['identities'][first][field] = value
    with pytest.raises(ValueError):
        validate_identities(parse_review(source), source, mappings)


def test_changed_source_or_identity_snapshot_cannot_be_silently_adopted(tmp_path):
    source, identity, base, _ = fixture(tmp_path)
    snapshot = tmp_path / 'provider.json'
    snapshot.write_text('identity bytes')
    mapping = json.loads(identity.read_text())
    mapping['snapshots'] = {str(snapshot): sha256(snapshot)}
    dump(identity, mapping)
    snapshot.write_text('changed bytes')
    with pytest.raises(ValueError, match='snapshot hash mismatch'):
        run(source, base, identity, tmp_path / 'invalid', '2026-12-09')
    source.write_text(source.read_text().replace('plant A', 'plant Z'))
    with pytest.raises(ValueError, match='source hash'):
        run(source, base, identity, tmp_path / 'invalid', '2026-12-09')


def test_membership_route_requires_attestation_and_stays_outside_old_policies(tmp_path):
    source, identity, base, _ = fixture(tmp_path)
    output = tmp_path / 'imported'
    run(source, base, identity, output, '2026-12-09')
    row = next(r for r in json.loads((output / 'candidate_evidence.json').read_text())
               if r['evidence_tier'] == 'S1')
    policy = json.loads(POLICY.read_text())
    assert build([row], policy)[1][0]['model_1_target'] == 1
    assert build([row], policy)[1][0]['model_2_target'] is None
    assert build([row])[1][0]['model_1_target'] is None
    for field in ('membership_verified', 'membership_rationale', 'source_quote',
                  'identity_resolution_rationale', 'source_snapshot'):
        ledger, targets = build([{**row, field: None}], policy)
        assert ledger[0]['policy_disposition'] == 'held'
        assert targets[0]['model_1_target'] is None


def test_newer_base_policy_keeps_previously_accepted_feature_abstentions(tmp_path):
    from test_allelochemical_source_import import member

    source, identity, _, prior = fixture(tmp_path)
    policy = json.loads((POLICY.parent / 'allelochemical_classification_policy_v5.json').read_text())
    chlorine = member(source, 'Chlorine fixture', 'ClCl')
    chlorine['positive_search'] = {
        'terms': ['Chlorine'], 'databases': ['fixture'], 'date': '2026-12-09',
        'identifiers': [chlorine['full_key']], 'review_outcome': 'no_qualifying_positive_found',
        'uncertainty': 'Synthetic fixture search',
    }
    base = tmp_path / 'newer-base'
    with release(base, []) as dest:
        dump(dest / 'candidate_evidence.json', prior + [chlorine])
        dump(dest / 'label_policy.json', policy)
    output = tmp_path / 'imported-newer'
    result = run(source, base, identity, output, '2026-12-09')
    assert result['policy_id'] == policy['policy_id']
    assert result['model_1_classes'] == {'0': 2, '1': 4}
    assert result['cohort_feature_abstentions'] == 1
    metadata = json.loads((output / 'model_1_raw_development_candidate.json').read_text())
    assert chlorine['full_key'] in metadata['feature_abstention_keys']
    assert result['model_2_changed'] is False
