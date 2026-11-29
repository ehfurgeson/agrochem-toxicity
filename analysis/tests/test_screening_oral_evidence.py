import json
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_sprint import sha256
from evidence_release import ice_observation, structure, write_csv
from screening_cards import build_cards
from screening_oral_evidence import load_ice_records
from screening_protocol import load_protocol


def oral_release(tmp_path, *, qualifier='=', **changes):
    release = tmp_path / 'release'
    release.mkdir()
    raw = {'Record_ID': 'a', 'Data_Type': 'In Vivo', 'Species': 'Rat',
           'Mixture': 'Chemical', 'Assay': 'Rat Acute Oral Toxicity', 'Endpoint': 'LD50',
           'Response_Unit': 'mg/kg', 'Response': '980', 'Reference': 'secondary database',
           'SMILES': 'CCO', 'Response_Modifier': qualifier, **changes}
    workbook = tmp_path / 'ice-acute-oral.xlsx'
    ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    with zipfile.ZipFile(workbook, 'w') as archive:
        archive.writestr('xl/workbook.xml', f'<workbook xmlns="{ns}" '
                         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                         '<sheets><sheet name="Data" r:id="r1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels',
                         '<Relationships><Relationship Id="r1" Target="worksheets/sheet1.xml"/>'
                         '</Relationships>')
        cells = []
        for line, values in enumerate((raw.keys(), raw.values()), 1):
            cells.append(f'<row r="{line}">' + ''.join(
                f'<c r="{chr(65+i)}{line}" t="inlineStr"><is><t>{escape(value)}</t></is></c>'
                for i, value in enumerate(values)) + '</row>')
        archive.writestr('xl/worksheets/sheet1.xml',
                         f'<worksheet xmlns="{ns}"><sheetData>{"".join(cells)}</sheetData></worksheet>')
    identity = structure(raw['SMILES'])
    record = ice_observation(raw, 2, identity)
    write_csv(release / 'A_observations.csv', [record])
    write_csv(release / 'sources.csv', [{'provider': 'NIH ICE', 'product_file': workbook.name,
                                       'raw_sha256': sha256(workbook),
                                       'official_url': 'https://example.org/acute_oral.xlsx'}])
    manifest = {'status': 'AI_experimental_frozen_separate_A_B',
                'inputs': {str(workbook): sha256(workbook)},
                'outputs': {name: sha256(release / name)
                            for name in ('A_observations.csv', 'sources.csv')}}
    (release / 'manifest.json').write_text(json.dumps(manifest))
    return release, workbook, identity['full_key']


@pytest.mark.parametrize('qualifier', ['=', '>', '<=', '>=', '<'])
def test_native_verified_oral_records_keep_bounds_and_unresolved_primary_lineage(tmp_path, qualifier):
    release, _, key = oral_release(tmp_path, qualifier=qualifier)
    [record], inputs = load_ice_records(release, {key})
    assert record['value'] == '980.0'
    assert record['qualifier'] == qualifier
    assert record['native_source_cells_verified'] is True
    assert record['original_study_lineage'] == 'unresolved'
    assert record['primary_study_review'] == 'required'
    assert all(sha256(path) == digest for path, digest in inputs.items())
    pairs = [{'full_key': key, 'status': 'matched_descriptive',
              'weed_mean_inhibition_pp': 90, 'crop_mean_inhibition_pp': -5}]
    [card] = build_cards(pairs, [], [], load_protocol(), oral_records=[record])
    assert card['queue'] == 'held'
    assert card['hazard_axes'][0]['status'] == 'review_required'
    assert card['hazard_axes'][0]['records'][0]['qualifier'] == qualifier
    assert card['hazard_axes'][0]['qualified_model_families'] == 0


@pytest.mark.parametrize('changes', [
    {'Data_Type': 'In Silico'}, {'Species': 'Mouse'}, {'Mixture': 'Mixture'},
    {'Response_Unit': 'mg/kg-day'}, {'Assay': 'Rat Acute Dermal Toxicity'},
])
def test_predictions_and_wrong_endpoint_contexts_never_fill_oral_axis(tmp_path, changes):
    release, _, key = oral_release(tmp_path, **changes)
    records, _ = load_ice_records(release, {key})
    assert records == []


def test_native_workbook_and_consumed_products_must_match_frozen_hashes(tmp_path):
    release, workbook, key = oral_release(tmp_path)
    workbook.write_bytes(workbook.read_bytes() + b'changed')
    with pytest.raises(ValueError, match='workbook hash mismatch'):
        load_ice_records(release, {key})
    (release / 'A_observations.csv').write_text('changed')
    with pytest.raises(ValueError, match='product hash mismatch'):
        load_ice_records(release, {key})


def test_source_cells_and_frozen_full_key_are_reconciled_not_just_hash_checked(tmp_path):
    release, _, key = oral_release(tmp_path)
    path = release / 'A_observations.csv'
    text = path.read_text().replace('980.0', '900.0')
    path.write_text(text)
    manifest_path = release / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    manifest['outputs'][path.name] = sha256(path)
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='current identity or endpoint'):
        load_ice_records(release, {key})
