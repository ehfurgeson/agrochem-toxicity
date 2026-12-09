import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_ppis import crosswalks, product_rows, run
from data_sprint import read_csv


def archive(path, member, text):
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr(member, text)


def sources(tmp_path):
    formula, cas, names = [tmp_path / f'{s}.zip' for s in ('formula', 'cas', 'names')]
    archive(formula, 'formula.txt', '000001000010000010400000\n0000020000200000200095.3\n')
    archive(cas, 'chemcas.txt', '0000010000064175\n0000010000064197\n0000020000064175\n000002000064-17-5\n')
    archive(names, 'chemname.txt', ''.join(pc + 'Other Common'.ljust(20) + name.ljust(270) + 'Y\n'
            for pc, name in [('000001', 'ethanol'), ('000002', 'ethanol')]))
    return formula, cas, names


def product(registration, code='39', description='HERBICIDE TERRESTRIAL'):
    return (f'<PRODUCT><EPAREGISTRATIONNUMBER>{registration}</EPAREGISTRATIONNUMBER>'
            '<FORMULATIONLIST/><TYPESLIST><TYPES>'
            f'<TYPECODE>{code}</TYPECODE><TYPEDESCRIPTION>{description}</TYPEDESCRIPTION>'
            '</TYPES></TYPESLIST></PRODUCT>')


def test_dictionary_columns_keep_cas_ambiguity_and_mixed_percent_encoding(tmp_path):
    formula, cas, names = sources(tmp_path)
    forms, cross, vocabulary, holds = crosswalks(formula, cas, names)
    assert forms['00000100001'][0]['pc_code'] == '000001'
    assert forms['00000100001'][0]['percentage'] == '40'
    assert forms['00000200002'][0]['percentage'] is None
    assert forms['00000200002'][0]['percentage_native'] == '00095.3'
    assert cross['000001'] == {'64-17-5', '64-19-7'}
    assert holds[0]['pc_code'] == '000002'
    assert vocabulary['000001'][0]['name'] == 'ethanol'


def test_code_description_conflict_and_wrong_root_fail():
    for text in ('<OTHER/>', '<EPAPRODUCTIONINFORMATION>' + product('1-1', description='INSECTICIDE') +
                 '</EPAPRODUCTIONINFORMATION>'):
        with pytest.raises(ValueError):
            list(product_rows(io.BytesIO(text.encode())))


def test_ascii_fallback_retains_status_and_does_not_make_training_labels(tmp_path):
    formula, cas, names = sources(tmp_path)
    xml = tmp_path / 'xml.zip'
    with zipfile.ZipFile(xml, 'w') as z:
        for status, reg in [('ACTIVE', '1-1'), ('CANCELLED', '2-2')]:
            z.writestr(f'PPIS-SEC3-{status}-12-07-2026.xml',
                       '<EPAPRODUCTIONINFORMATION>' + product(reg) + '</EPAPRODUCTIONINFORMATION>')
    review = tmp_path / 'review.json'
    review.write_text(json.dumps({'compounds': [{'CAS RN': '64-17-5', 'Name': 'ethanol', 'full_key': 'fixture'}]}))
    output = tmp_path / 'out'
    run(xml, formula, cas, names, output, review)
    leads = read_csv(output / 'ingredient_registration_leads.csv')
    assert len(leads) == 2 and {r['registration_status'] for r in leads} == {'ACTIVE', 'CANCELLED'}
    assert {r['cas_mapping_status'] for r in leads} == {'MULTIPLE', 'SOURCE_ERRORS'}
    assert all(r['xml_ingredient_rows'] == '0' for r in leads)
    assert all(r['review_status'] == 'REGISTRATION_LEAD_NOT_TRAINING' for r in leads)
    assert not any('model_1_target' in r for r in leads)
    summary = json.loads((output / 'summary.json').read_text())
    assert summary['training_additions'] == 0 and summary['matched_reviewed_full_keys'] == 1


def test_nonnumeric_keys_fail_instead_of_shifted_fixed_width_join(tmp_path):
    formula, cas, names = sources(tmp_path)
    archive(formula, 'formula.txt', 'not-a-valid-24-byte-line!\n')
    with pytest.raises(ValueError, match='fixed-width'):
        crosswalks(formula, cas, names)
