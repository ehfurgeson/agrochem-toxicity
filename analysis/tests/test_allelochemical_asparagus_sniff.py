import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_asparagus import fixture as source_fixture
from test_allelochemical_labels import evidence

from allelochemical_asparagus import TABLE
from allelochemical_asparagus_sniff import prepare, run
from allelochemical_release import dump, release, verify_products
from data_sprint import sha256
from structure import structure_features


def fixture(tmp_path):
    source, _, trans = source_fixture(tmp_path)
    identities = {'source_sha256': sha256(source), 'review_date': '2026-12-09',
                  'license': 'synthetic fixture', 'snapshots': {}, 'identities': {
                      f'{TABLE}:row-1': {'compound_name': 'trans-Cinnamic acid',
                          'canonical_smiles': trans['canonical_smiles'],
                          'full_key': trans['full_key'], 'rationale': 'Explicit trans standard'},
                      f'{TABLE}:row-2': {'compound_name': 'Tryptophan', 'canonical_smiles': None,
                          'full_key': None, 'rationale': 'Unresolved representation fixture'},
                  }}
    return source, identities


def test_autotoxic_table_memberships_include_unresolved_forms_without_primary_review(tmp_path):
    source, identities = fixture(tmp_path)
    records, audit = prepare(source, identities)
    assert len(records) == len(audit) == 2
    assert all(r['evidence_tier'] == 'S1' and r['membership_assertion'] == 'explicit' for r in records)
    assert records[1]['full_key'] is None
    assert records[0]['source_mechanism_native'] == 'fixture'
    base, review = tmp_path / 'base', tmp_path / 'identity_review.json'
    with release(base, []) as dest:
        dump(dest / 'candidate_evidence.json', [evidence('P1', smiles='CC(=O)O'),
                                               evidence('N1', smiles='CCCC')])
    dump(review, identities)
    output = tmp_path / 'output'
    result = run(source, base, output, review)
    verify_products(output)
    assert result['accepted_membership_rows'] == 2 and result['unresolved_membership_rows'] == 1
    assert result['model_1_classes'] == {'1': 2, '0': 1}
    assert result['model_2_changed'] is False
    evidence_rows = json.loads((output / 'candidate_evidence.json').read_text())
    assert any(r['compound_name'] == 'Tryptophan' for r in evidence_rows)


def test_explicit_source_form_and_complete_row_accounting_are_preserved(tmp_path):
    source, identities = fixture(tmp_path)
    missing = copy.deepcopy(identities)
    missing['identities'].pop(f'{TABLE}:row-2')
    with pytest.raises(ValueError, match='every autotoxic'):
        prepare(source, missing)
    wrong = copy.deepcopy(identities)
    smiles = 'C1=CC=C(C=C1)/C=C\\C(=O)O'
    wrong['identities'][f'{TABLE}:row-1'].update(canonical_smiles=smiles,
        full_key=structure_features(smiles)['structure_inchikey'])
    with pytest.raises(ValueError, match='Explicit trans'):
        prepare(source, wrong)
    source.write_text(source.read_text().replace('Autotoxic Substance', 'All compounds'))
    with pytest.raises(ValueError, match='source snapshot'):
        prepare(source, identities)
