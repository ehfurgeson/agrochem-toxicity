import copy
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_commercial import HEADERS, SOURCE, cas_valid, dataset_one, inspect, integrate
from allelochemical_labels import build
from data_sprint import sha256
from structure import structure_features


def workbook(path, formula_column=None):
    from xml.etree.ElementTree import Element, SubElement, tostring
    ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    root = Element('worksheet', xmlns=ns)
    sheet = SubElement(root, 'sheetData')
    for number, cells in [(2, HEADERS), (6, {'A': 'synthetic fixture', 'B': 'fixture',
                          'E': '64-17-5', 'H': 'CCO', 'I': 'ethanol', 'J': 'C2H6O', 'Z': '1'})]:
        row = SubElement(sheet, 'row', r=str(number))
        for column, text in cells.items():
            cell = SubElement(row, 'c', r=f'{column}{number}', t='inlineStr')
            SubElement(SubElement(cell, 'is'), 't').text = text
            if number == 6 and column == formula_column:
                SubElement(cell, 'f').text = '1+1'
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('xl/sharedStrings.xml', f'<sst xmlns="{ns}"/>')
        archive.writestr('xl/workbook.xml', f'<workbook xmlns="{ns}" '
                         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                         '<sheets><sheet name="Data" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships><Relationship '
                         'Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', tostring(root))


def review_fixture(tmp_path):
    source = tmp_path / 'source.xlsx'
    workbook(source)
    rows = inspect(dataset_one(source), [])
    row = rows[0]
    check = tmp_path / 'identity.json'
    check.write_text(json.dumps({'PropertyTable': {'Properties': [{
        'CID': 702, 'InChIKey': row['full_key'], 'MolecularFormula': 'C2H6O'}]}}))
    decision = {k: row[k] for k in ('source_row', 'Name', 'CAS RN', 'SMILES', 'full_key')}
    decision.update(identity_rationale='synthetic fixture', commercial_rationale='synthetic fixture',
                    identity_crosscheck={'snapshot': str(check), 'sha256': sha256(check), 'pubchem_cid': 702})
    review = {'source_id': SOURCE, 'source_sha256': sha256(source), 'compounds': [decision]}
    return source, rows, review


def test_source_parser_ignores_descriptor_formulas_but_rejects_identity_formulas(tmp_path):
    source = tmp_path / 'fixture.xlsx'
    workbook(source, formula_column='Z')
    rows = dataset_one(source)
    assert len(rows) == 1 and rows[0]['source_row'] == 6
    assert rows[0]['SMILES'] == 'CCO' and rows[0]['CAS RN'] == '64-17-5'
    workbook(source, formula_column='H')
    with pytest.raises(ValueError, match='literal'):
        dataset_one(source)


def test_inventory_holds_unassigned_stereo_and_preserves_salt_form():
    rows = [{'source_row': 6, 'Name': 'stereo', 'CAS RN': '64-17-5', 'SMILES': 'CC=CC',
             'Mode of action': '', 'IUPAC Name': '', 'Chemical Formula': 'C4H8'},
            {'source_row': 7, 'Name': 'salt', 'CAS RN': '64-17-5', 'SMILES': 'CC(=O)[O-].[Na+]',
             'Mode of action': '', 'IUPAC Name': '', 'Chemical Formula': 'C2H3NaO2'}]
    candidates = inspect(rows, [])
    assert candidates[0]['unassigned_stereo'] is True
    assert candidates[1]['feature_status'] == 'multicomponent'
    assert candidates[1]['full_key'] != structure_features('CC(=O)O')['structure_inchikey']
    assert cas_valid('64-17-5') and not cas_valid('64-17-6') and not cas_valid('1258836-72')


def test_integration_keeps_prior_reviews_and_positive_precedence(tmp_path):
    source, rows, review = review_fixture(tmp_path)
    row = rows[0]
    baseline = [{'evidence_id': 'old-positive', 'full_key': row['full_key'], 'canonical_smiles': 'CCO',
                 'compound_name': 'fixture', 'evidence_tier': 'P1', 'evidence_route': 'fixture',
                 'identity_status': 'exact_form_verified', 'source_id': 'old', 'source_locator': 'old',
                 'primary_status': 'reviewed_primary', 'explicit_allelochemical_designation': True,
                 'reviewer': 'fixture', 'review_date': '2026-12-01', 'positive_search': {'old': 'retained'}}]
    original = copy.deepcopy(baseline)
    accepted, _ = integrate(rows, baseline, review, source, '2026-12-09', [source])
    assert accepted[:len(baseline)] == original == baseline
    _, targets = build(accepted)
    assert targets[0]['model_1_target'] == 1 and targets[0]['positive_precedence_applied']
    assert accepted[-1]['positive_search']['review_outcome'] == 'qualifying_positive_found'


def test_reviewed_forms_and_crosschecks_cannot_be_substituted(tmp_path):
    source, rows, review = review_fixture(tmp_path)
    for field, value in [('SMILES', 'CC'), ('full_key', 'OTHER'), ('CAS RN', '64-17-6')]:
        changed = copy.deepcopy(review)
        changed['compounds'][0][field] = value
        with pytest.raises(ValueError, match='differs'):
            integrate(rows, [], changed, source, '2026-12-09', [source])
    changed = copy.deepcopy(review)
    changed['source_sha256'] = 'wrong'
    with pytest.raises(ValueError, match='snapshot mismatch'):
        integrate(rows, [], changed, source, '2026-12-09', [source])
    changed = copy.deepcopy(review)
    changed['compounds'][0]['identity_crosscheck']['pubchem_cid'] = 999
    with pytest.raises(ValueError, match='crosscheck disagrees'):
        integrate(rows, [], changed, source, '2026-12-09', [source])
    changed = copy.deepcopy(review)
    changed['compounds'][0]['identity_crosscheck']['sha256'] = 'wrong'
    with pytest.raises(ValueError, match='hash mismatch'):
        integrate(rows, [], changed, source, '2026-12-09', [source])
