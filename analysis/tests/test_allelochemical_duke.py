import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_duke import REQUIRED, extract, read_tables, reviewed_records
from data_sprint import sha256
from structure import structure_features


def fixture():
    return {
        'ACTIVITIES': [{'ACTIVITY': a, 'DEFINITION': a} for a in
                       ('Allelopathic', 'Herbicide', 'Herbicide-Safener')],
        'AGGREGAC': [{'AGGNO': str(i), 'CHEM': 'CHEM-A', 'ACTIVITY': a,
                     'DOSAGE': '', 'REFERENCE': ref} for i, (a, ref) in enumerate([
                         ('Allelopathic', 'journal:123'), ('Herbicide', ''),
                         ('Herbicide-Safener', 'journal'), ('Antibacterial', 'journal')])],
        'CHEMICALS': [{'CHEM': 'CHEM-A', 'CHEMID': 'CHEMA', 'CASNUM': '58082'}],
        'REFERENCES': [{'REFERENCE': 'journal', 'LONGREF': 'a journal'},
                       {'REFERENCE': '', 'LONGREF': 'blank is not evidence'}],
        'FARMACY_NEW': [{'CHEM': 'CHEM-A', 'FNFNUM': '01', 'REFERENCE': 'journal'},
                        {'CHEM': 'chem-a', 'FNFNUM': '01', 'REFERENCE': 'journal'}],
        'FNFTAX': [{'FNFNUM': '01', 'TAXON': 'Source plant'}],
    }


def test_candidate_joins_preserve_unresolved_references_and_do_not_create_labels():
    candidates, occurrences, safeners = extract(fixture())
    assert len(candidates) == 2 and len(safeners) == 1
    assert candidates[0]['reference_code'] == 'journal:123'
    assert candidates[0]['reference_join_status'] == 'unresolved_code'
    assert candidates[1]['reference_join_status'] == 'missing'
    assert candidates[1]['reference_text'] is None
    assert all(r['review_status'] == 'CANDIDATE_NOT_TRAINING' for r in candidates)
    assert not any('model_1_target' in r or 'evidence_tier' in r for r in candidates)
    assert candidates[0]['source_cas_native'] == '58082'
    assert len(occurrences) == 1 and occurrences[0]['source_taxon'] == 'Source plant'
    assert occurrences[0]['evidence_role'] == 'unreviewed_occurrence_lead_not_test_organism'


def test_ambiguous_source_keys_fail_instead_of_overwriting():
    for name in ('CHEMICALS', 'REFERENCES', 'FNFTAX', 'AGGREGAC'):
        tables = fixture()
        tables[name].append(tables[name][0])
        with pytest.raises(ValueError, match='Ambiguous source join key'):
            extract(tables)


def test_actual_zip_schema_uses_source_columns_not_dictionary_row_ids(tmp_path):
    path = tmp_path / 'duke.zip'
    with zipfile.ZipFile(path, 'w') as archive:
        for name, fields in REQUIRED.items():
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=sorted(fields))
            writer.writeheader()
            writer.writerows(fixture()[name])
            archive.writestr(name + '.csv', buf.getvalue())
    tables = read_tables(path)
    assert tables['FNFTAX'][0]['FNFNUM'] == '01'
    assert tables['CHEMICALS'][0]['CASNUM'] == '58082'
    assert len(extract(tables)[0]) == 2


def test_p1_review_requires_literal_designation_and_verified_exact_form(tmp_path):
    archive = tmp_path / 'source.zip'
    archive.write_bytes(b'synthetic source snapshot')
    key = structure_features('CCO')['structure_inchikey']
    metadata = tmp_path / 'reference.json'
    metadata.write_text(json.dumps({'message': {'DOI': '10.1/fixture',
                                               'title': ['CHEM-A, an allelopathic compound']}}))
    identity = tmp_path / 'identity.json'
    identity.write_text(json.dumps({'PropertyTable': {'Properties': [{'InChIKey': key}]}}))
    candidates = extract(fixture())[0]
    row = {'duke_aggno': '0', 'compound_name': 'CHEM-A', 'evidence_tier': 'P1',
           'explicit_allelochemical_designation': True, 'primary_status': 'reviewed_traceable_secondary',
           'canonical_smiles': 'CCO', 'full_key': key, 'identity_rationale': 'synthetic fixture',
           'reference_resolution': {'native_code': 'journal:123', 'verified_doi': '10.1/fixture',
                                    'metadata_snapshot': str(metadata)},
           'identity_crosscheck_snapshot': str(identity), 'source_snapshot': str(archive),
           'source_sha256': sha256(archive)}
    review = {'source_sha256': sha256(archive), 'records': [row],
              'snapshots': {str(p): sha256(p) for p in (metadata, identity)}}
    assert reviewed_records(candidates, review, archive) == [row]
    for change in ({'evidence_tier': 'N1'}, {'duke_aggno': '1'},
                   {'explicit_allelochemical_designation': False}, {'full_key': 'OTHER'}):
        review['records'] = [{**row, **change}]
        with pytest.raises(ValueError):
            reviewed_records(candidates, review, archive)
    review['records'] = [row]
    metadata.write_text(json.dumps({'message': {'DOI': '10.1/fixture', 'title': ['CHEM-A metabolism']}}))
    with pytest.raises(ValueError, match='designation'):
        reviewed_records(candidates, review, archive)


def test_p1_generic_name_cannot_choose_a_stereoisomer(tmp_path):
    archive = tmp_path / 'source.zip'
    archive.write_bytes(b'synthetic')
    smiles = 'N[C@@H](C)C(=O)O'
    row = {'duke_aggno': '0', 'compound_name': 'CHEM-A', 'evidence_tier': 'P1',
           'explicit_allelochemical_designation': True, 'primary_status': 'reviewed_traceable_secondary',
           'canonical_smiles': smiles, 'full_key': structure_features(smiles)['structure_inchikey']}
    with pytest.raises(ValueError, match='exact form unresolved'):
        reviewed_records(extract(fixture())[0], {'source_sha256': sha256(archive), 'records': [row]}, archive)
