import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence_release import structure
from formula import FORMULA_FEATURES, formula_features
from toxicity_formula_export import composition, legacy_smiles, task


def test_exact_classifier_formula_features_and_charged_missingness():
    chem = structure('CCO')
    formula, features, _ = composition(chem['smiles'], chem['full_key'])
    assert len(FORMULA_FEATURES) == 27
    assert features == formula_features(formula)
    assert features['formula_C_count'] == 2
    ion = structure('C[NH3+]')
    _, unsupported, _ = composition(ion['smiles'], ion['full_key'])
    assert unsupported['formula_status'] == 'unsupported'
    assert all(unsupported[f] is None for f in FORMULA_FEATURES)
    with pytest.raises(ValueError, match='identity'):
        composition('CCO', 'different-key')


def test_export_keeps_cases_with_unsupported_formulas_and_guards_chemistry():
    rows = [{**structure(s), 'target': i} for i, s in enumerate(['C[NH3+]', 'c1ccccc1'])]
    result = task('test', 'endpoint', rows,
                  [{'fold': 0, 'protocol': 'test', 'train': [0], 'test': [1]}])
    assert len(result['rows']) == 2
    assert result['formula_missing_rows'] == 1
    assert result['formula_columns'] == FORMULA_FEATURES
    with pytest.raises(ValueError, match='overlap'):
        task('test', 'endpoint', rows,
             [{'fold': 0, 'protocol': 'test', 'train': [0, 1], 'test': [1]}])


def test_legacy_identity_reader_ignores_descriptive_cells_and_rejects_formula_identity(tmp_path):
    path = tmp_path / 'identities.xlsx'
    ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    for formula in [False, True]:
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('xl/workbook.xml', f'<workbook xmlns="{ns}" '
                             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                             '<sheets><sheet name="Data" r:id="r1"/></sheets></workbook>')
            archive.writestr('xl/_rels/workbook.xml.rels',
                             '<Relationships><Relationship Id="r1" Target="worksheets/sheet1.xml"/>'
                             '</Relationships>')
            marker = '<f>B2</f>' if formula else ''
            archive.writestr('xl/worksheets/sheet1.xml', f'<worksheet xmlns="{ns}"><sheetData>'
                             '<row r="1"><c r="A1" t="inlineStr"><is><t>SMILES</t></is></c></row>'
                             f'<row r="2"><c r="A2" t="inlineStr">{marker}<is><t>CCO</t></is></c>'
                             '<c r="B2"><f>1+1</f><v>2</v></c></row></sheetData></worksheet>')
        if formula:
            with pytest.raises(ValueError, match='Literal SMILES'):
                list(legacy_smiles(path, 'Data'))
        else:
            assert list(legacy_smiles(path, 'Data')) == ['CCO']
