import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_asparagus import DOI, TABLE, inspect_source, reviewed_records
from data_sprint import sha256
from structure import structure_features


def fixture(tmp_path):
    source = tmp_path / 'source.xml'
    source.write_text(f'''<article><front><article-meta><article-id pub-id-type="doi">{DOI}</article-id>
        </article-meta></front><body><table-wrap id="{TABLE}"><table><thead><tr>
        <th>Autotoxic Substance</th><th>Mechanism of Action</th><th>Reference</th></tr></thead><tbody>
        <tr><td><italic>trans</italic>-Cinnamic acid</td><td>fixture</td><td>---</td></tr>
        <tr><td>Tryptophan</td><td>fixture</td><td>---</td></tr></tbody></table></table-wrap>
        <sec id="section"><title>Autotoxic substance</title><p>trans-cinnamic acid
        isolated from soil <xref rid="reference">1</xref></p></sec></body><back><ref id="reference">
        <pub-id pub-id-type="doi">10.1/primary</pub-id></ref></back></article>''')
    smiles = 'C1=CC=C(C=C1)/C=C/C(=O)O'
    key = structure_features(smiles)['structure_inchikey']
    identity = tmp_path / 'identity.json'
    identity.write_text(json.dumps({'PropertyTable': {'Properties': [{'InChIKey': key}]}}))
    row = {'source_record_id': f'{TABLE}:row-1', 'source_compound_name': 'trans-Cinnamic acid',
           'compound_name': 'cinnamic acid', 'evidence_tier': 'P1',
           'explicit_allelochemical_designation': True, 'primary_status': 'reviewed_traceable_secondary',
           'canonical_smiles': smiles, 'full_key': key, 'designation_section_id': 'section',
           'primary_reference_id': 'reference', 'primary_reference_doi': '10.1/primary',
           'source_lineage_id': 'doi:10.1/primary', 'identity_crosscheck_snapshot': str(identity),
           'source_snapshot': str(source), 'source_sha256': sha256(source),
           'identity_rationale': 'explicit E', 'designation_rationale': 'synthetic fixture'}
    review = {'source_sha256': sha256(source), 'snapshots': {str(identity): sha256(identity)},
              'records': [row]}
    return source, review, row


def test_native_xml_markup_preserves_exact_names_and_candidates_stay_unlabeled(tmp_path):
    source, review, row = fixture(tmp_path)
    root, candidates = inspect_source(source)
    assert [r['source_compound_name'] for r in candidates] == ['trans-Cinnamic acid', 'Tryptophan']
    assert all(r['review_status'] == 'CANDIDATE_NOT_TRAINING' for r in candidates)
    assert reviewed_records(root, candidates, review, source) == [row]
    for changed in ({'source_compound_name': 'cis-Cinnamic acid'}, {'evidence_tier': 'P2'},
                    {'primary_reference_doi': '10.1/another'}, {'source_lineage_id': 'doi:another'}):
        review['records'] = [{**row, **changed}]
        with pytest.raises(ValueError):
            reviewed_records(root, candidates, review, source)


def test_exact_trans_designation_cannot_accept_cis_or_unspecified_form(tmp_path):
    source, review, row = fixture(tmp_path)
    root, candidates = inspect_source(source)
    for smiles in ('C1=CC=C(C=C1)/C=C\\C(=O)O', 'C1=CC=C(C=C1)C=CC(=O)O'):
        review['records'] = [{**row, 'canonical_smiles': smiles,
                              'full_key': structure_features(smiles)['structure_inchikey']}]
        with pytest.raises(ValueError, match='exact source identity'):
            reviewed_records(root, candidates, review, source)


def test_snapshot_and_schema_changes_fail_closed(tmp_path):
    source, review, _ = fixture(tmp_path)
    root, candidates = inspect_source(source)
    source.write_text(source.read_text().replace('Autotoxic Substance', 'All Compounds'))
    with pytest.raises(ValueError, match='hash mismatch'):
        reviewed_records(root, candidates, review, source)
    with pytest.raises(ValueError, match='headers'):
        inspect_source(source)
