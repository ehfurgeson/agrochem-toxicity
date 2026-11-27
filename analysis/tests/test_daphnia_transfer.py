import json
import math
import sys
from pathlib import Path

import pytest
from agrotox.ecotox_inventory import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from daphnia_transfer import (
    _identity,
    _identity_catalog,
    external_rows,
    external_split,
    link_citations,
    study_points,
)


def test_identity_join_requires_cas_and_dtxsid_match_without_form_conflict():
    def record(smiles):
        return {'source': 'OPERA_CATMoS_bulk', 'dtxsid': 'DTXSID-test', 'original_smiles': smiles,
                'source_record_json': json.dumps({'CASRN': '65-85-0'})}

    assert not _identity_catalog([record('O=C(O)c1ccccc1')], {('DTXSID-test', '0000')})
    expected = {('DTXSID-test', '65850')}
    accepted = _identity_catalog([record('O=C(O)c1ccccc1')], expected)
    assert set(accepted) == expected
    assert not _identity_catalog([record('O=C(O)c1ccccc1'), record('CC(=O)O')], expected)
    assert _identity('OC(C)C(=O)O') is None
    assert _identity('CC(=O)[O-].[Na+]') is None


def test_heldout_study_and_scaffold_are_kept_out_of_training():
    phenol = {**_identity('Oc1ccccc1'), 'source_lineage_id': 'test'}
    eugenol = {**_identity('C=CCc1ccc(O)c(OC)c1'), 'source_lineage_id': 'train1'}
    other = {**_identity('OC1CCCCC1'), 'source_lineage_id': 'train2'}
    assert external_split([eugenol, other], [phenol]) == [other]
    with pytest.raises(ValueError, match = 'lineage'):
        external_split([eugenol], [{**phenol, 'source_lineage_id': 'train1'}])


def test_study_aggregation_keeps_bases_and_lineages_separate():
    point = {'source_lineage_id': 'source1', 'basis': 'nominal', 'value_mg_l': 1.0,
             'full_key': 'compound', 'observation_id': 'first'}
    points = study_points([point, {**point, 'observation_id': 'duplicate'},
                           {**point, 'observation_id': 'third', 'value_mg_l': 100},
                           {**point, 'observation_id': 'measured', 'basis': 'measured'},
                           {**point, 'observation_id': 'different', 'source_lineage_id': 'source2'}])
    nominal = next(row for row in points if row['observation_id'] == 'first:series')
    assert nominal['target'] == 1
    assert nominal['source_observation_ids'] == 'duplicate|first|third'
    assert len(points) == 3
    with pytest.raises(ValueError, match='verified study lineage'):
        study_points([{**point, 'source_lineage_id': ''}])


def test_kuster_reads_conventional_not_miniature_or_secondary_results(tmp_path):
    path = tmp_path / 'article.xml'
    path.write_text('''
        <article><table-wrap id="tb002"><table><thead><tr>
        <th>Name</th><th>CAS</th><th>Solubility</th><th>Modeled</th><th>ECOTOX</th>
        <th>OECD202 standard (this study)</th><th>Miniature</th>
        </tr></thead><tbody><tr>
        <td>Metolcarb</td><td>1129-41-5 (165.079)</td><td>1234</td><td>4</td><td>3</td>
        <td>0.06<br />0.363</td><td>0.0343<br />0.208</td>
        </tr></tbody></table></table-wrap></article>
    ''', encoding = 'utf8')
    review = {'sha256': digest(path), 'doi': 'test', 'publication_year': 2025,
              'structures': [{'cas': '1129-41-5', 'smiles': 'CNC(=O)Oc1cccc(C)c1'}]}
    row, = external_rows(path, review)
    assert math.isclose(row['value_mg_l'], 0.06)
    path.write_text('wrong version', encoding = 'utf8')
    with pytest.raises(ValueError, match = 'snapshot'):
        external_rows(path, review)


def test_citation_link_is_bound_to_exact_archive_result_and_basis():
    fields = {'observation_id': 'ecotox:1', 'reference_number': '2', 'basis': 'nominal', 'value_mg_l': 0.43}
    candidate = {**fields, 'source_lineage_id': ''}
    review = {'archive_sha256': 'archive', 'links': [{**fields, 'doi': '10.1234/Abc', 'locator': 'table 1'}]}
    assert link_citations([candidate], review, 'archive') == [{**fields, 'source_lineage_id': '10.1234/abc'}]
    with pytest.raises(ValueError, match='different archive'):
        link_citations([candidate], review, 'other')
    with pytest.raises(ValueError, match='reviewed archive result'):
        link_citations([{**candidate, 'basis': 'measured'}], review, 'archive')
