import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_duke import fixture as source_tables
from test_allelochemical_labels import evidence

from allelochemical_duke_sniff import prepare, run
from allelochemical_labels import build
from allelochemical_release import dump, release, verify_products
from allelochemical_source_import import POLICY
from data_sprint import sha256
from structure import structure_features


def fixture(tmp_path):
    tables = source_tables()
    tables['ACTIVITIES'].append({'ACTIVITY': 'Phytotoxic', 'DEFINITION': 'Phytotoxic'})
    tables['AGGREGAC'].append({'AGGNO': '4', 'CHEM': 'CHEM-B', 'ACTIVITY': 'Phytotoxic',
                              'DOSAGE': '', 'REFERENCE': ''})
    tables['CHEMICALS'].append({'CHEM': 'CHEM-B', 'CHEMID': 'CHEMB', 'CASNUM': ''})
    archive = tmp_path / 'source.zip'
    with zipfile.ZipFile(archive, 'w') as stream:
        for name, rows in tables.items():
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
            stream.writestr(name + '.csv', buf.getvalue())
    identities = {'source_sha256': sha256(archive), 'review_date': '2026-12-09', 'snapshots': {},
                  'identities': {
                      'CHEM-A': {'compound_name': 'CHEM-A', 'canonical_smiles': 'CCO',
                                 'full_key': structure_features('CCO')['structure_inchikey'],
                                 'rationale': 'Synthetic standard-name mapping'},
                      'CHEM-B': {'compound_name': 'CHEM-B', 'canonical_smiles': None,
                                 'full_key': None, 'rationale': 'Unresolved chemical form'},
                  }}
    review = tmp_path / 'review.json'
    dump(review, identities)
    return archive, identities, review


def test_category_claims_are_accepted_without_primary_reference_or_structure(tmp_path):
    archive, identities, review = fixture(tmp_path)
    records, audit, safeners = prepare(archive, identities)
    assert len(records) == len(audit) == 3 and len(safeners) == 1
    assert [r['membership_assertion'] for r in records] == ['explicit', 'inferred', 'inferred']
    assert all(r['membership_group'] == 'allelochemical' and r['evidence_tier'] == 'S1'
               for r in records)
    assert records[1]['reference_join_status'] == 'missing'
    assert records[2]['full_key'] is None
    assert all('AGGNO ' in r['source_locator'] for r in records)
    prior = [evidence('P1', smiles='CC(=O)O'), evidence('N1', smiles='CCO'),
             evidence('N1', smiles='CCCC', evidence_id='commercial-butane')]
    base = tmp_path / 'base'
    with release(base, []) as dest:
        dump(dest / 'candidate_evidence.json', prior)
    output = tmp_path / 'result'
    result = run(archive, base, review, output)
    verify_products(output)
    assert result['accepted_membership_rows'] == 3 and result['unresolved_membership_rows'] == 1
    assert result['model_1_classes'] == {'1': 2, '0': 1}
    assert result['model_2_changed'] is False
    combined = json.loads((output / 'candidate_evidence.json').read_text())
    assert combined[:len(prior)] == prior
    _, targets = build(combined, json.loads(POLICY.read_text()))
    assert next(r for r in targets if r['canonical_smiles'] == 'CCO')['positive_precedence_applied']


def test_incomplete_name_accounting_and_changed_snapshots_fail(tmp_path):
    archive, identities, _ = fixture(tmp_path)
    identities['identities'].pop('CHEM-B')
    with pytest.raises(ValueError, match='every candidate name'):
        prepare(archive, identities)
    archive, identities, _ = fixture(tmp_path)
    snapshot = tmp_path / 'provider.json'
    snapshot.write_text('{}')
    identities['snapshots'][str(snapshot)] = sha256(snapshot)
    identities['identities']['CHEM-A']['snapshots'] = {str(snapshot): 'unrecorded hash'}
    with pytest.raises(ValueError, match='Unpinned'):
        prepare(archive, identities)
    snapshot.write_text('changed')
    with pytest.raises(ValueError, match='identity snapshot hash'):
        prepare(archive, identities)
    archive.write_bytes(b'changed source')
    with pytest.raises(ValueError, match='source snapshot mismatch'):
        prepare(archive, identities)
