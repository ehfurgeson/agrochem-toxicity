import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence_release import structure
from plant_evidence_release import run as publish
from plant_primary_tables import DOI, DOSE_HEADERS, EXACT_NAMES, IDENTITY, PAPER, TABLES
from plant_primary_tables import run as review


@pytest.fixture
def study(tmp_path):
    article = ET.Element('article')
    for label, value in [('doi', DOI), ('pmcid-ver', PAPER)]:
        ET.SubElement(article, 'article-id', {'pub-id-type': label}).text = value
    for table_id in TABLES:
        table = ET.SubElement(article, 'table-wrap', id = table_id)
        head = ET.SubElement(table, 'thead')
        species = ET.SubElement(head, 'tr')
        for label, span in [('', '1'), ('Raphanus sativus', '4'), ('Lepidium sativum', '4')]:
            ET.SubElement(species, 'th', colspan = span).text = label
        dose = ET.SubElement(head, 'tr')
        for label in DOSE_HEADERS * 2:
            ET.SubElement(dose, 'th').text = label
        body = ET.SubElement(table, 'tbody')
        names = ['Control', *EXACT_NAMES, *(f'Unmapped {i}' for i in range(19))]
        for name in names:
            row = ET.SubElement(body, 'tr')
            values = ['2.0 ± 0.1'] * 8 if name == 'Control' else ['1.8 ± 0.3**'] * 8
            if name == 'Unmapped 0':
                values[0] = ''
            for cell in [name, *values]:
                ET.SubElement(row, 'td').text = cell
    properties = []
    for i, (cid, title) in enumerate(EXACT_NAMES.values()):
        smiles = 'C' * (2 + i) + 'O'
        properties.append({'CID': cid, 'Title': title, 'ConnectivitySMILES': smiles,
                           'InChIKey': structure(smiles)['full_key']})
    payloads = {PAPER: ET.tostring(article),
                IDENTITY: json.dumps({'PropertyTable': {'Properties': properties}}).encode()}
    registry = tmp_path / 'sources.json'

    def save():
        (tmp_path / PAPER).write_bytes(ET.tostring(article))
        (tmp_path / IDENTITY).write_bytes(payloads[IDENTITY])
        registry.write_text(json.dumps([
            {'snapshot_id': name, 'source_database': 'synthetic', 'release': 'fixture',
             'status': 'retrieved', 'retrieved_at': '2026-11-22T00:00:00Z',
             'path': name, 'sha256': sha256((tmp_path / name).read_bytes()).hexdigest(),
             'access_status': 'synthetic'}
            for name in payloads
        ]), encoding = 'utf-8')

    save()
    return registry, article, save


def test_primary_tables_preserve_controls_and_every_treatment_cell(tmp_path, study):
    registry, _, _ = study
    draft = tmp_path / 'review.json'
    assert review(registry, tmp_path, draft, reviewed_at = '2026-11-22') == 448
    with pytest.raises(FileExistsError):
        review(registry, tmp_path, draft, reviewed_at = '2026-11-22')
    candidates = json.loads(draft.read_text(encoding = 'utf-8'))['candidates']
    assert Counter(r['response_availability'] for r in candidates) == {
        'observed': 430, 'control_reference': 16, 'not_reported': 2,
    }
    assert len({r['source_locator'] for r in candidates}) == 448
    unit_row = next(r for r in candidates if r['native_substance'] == 'Thymol' and r['endpoint'] == 'root_length')
    assert unit_row['native_result_text'] == '1.8 ± 0.3**'
    assert unit_row['control_locator'].endswith('row 1 column 2')
    assert unit_row['origin_status'] == 'unknown'
    result = publish(draft, tmp_path, tmp_path / 'release')
    assert result['dispositions'] == {'accepted': 64, 'rejected': 16, 'quarantined': 368}
    assert result['reasons']['unresolved_exact_tested_form'] == 302
    assert result['accepted_bands'] == {'low': 64}
    assert result['accepted_structure_count'] == 8
    assert result['accepted_lineage_count'] == 1


@pytest.mark.parametrize('problem,message', [
    ('missing_row', 'Incomplete treatment and control grid'),
    ('dose_order', 'Unexpected dose columns'),
    ('unexpected_cell', 'Unrecognized native result'),
])
def test_primary_tables_fail_closed_on_source_grid_changes(tmp_path, study, problem, message):
    registry, article, save = study
    if problem == 'missing_row':
        body = article.find('.//tbody')
        body.remove(body[-1])
    elif problem == 'dose_order':
        article.find('.//thead/tr[2]/th').text = '[10−2] M'
    else:
        article.find('.//tbody/tr[2]/td[2]').text = 'ambiguous'
    save()
    output = tmp_path / 'review.json'
    with pytest.raises(ValueError, match = message):
        review(registry, tmp_path, output, reviewed_at = '2026-11-22')
    assert not output.exists()
