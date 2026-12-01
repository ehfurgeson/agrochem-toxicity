"""Synthetic grids exercise potency semantics, never scientific measurements."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plant_pulegone import DOI, PAPER, SPECIES, TABLE, enantiomer_identity, potency_rows, run


@pytest.fixture
def article():
    root = ET.fromstring(f'''<article><front><article-meta>
      <article-id pub-id-type="doi">{DOI}</article-id>
      <article-id pub-id-type="pmcid-ver">{PAPER}</article-id>
      </article-meta></front><body>
      <sec id="sec3dot1-plants-11-01296"><p>purity &gt; 98%; prepared in water</p></sec>
      <sec id="sec3dot4-plants-11-01296"><p>triplicate Petri dishes; hermetically sealed;
      After 5 days; percent of the values obtained for the control</p></sec>
      <sec id="sec3dot6-plants-11-01296"><p>three-parameter log-logistic;
      Standard errors</p></sec></body></article>''')
    wrapper = ET.SubElement(root.find('body'), 'table-wrap', id=TABLE)
    table = ET.SubElement(wrapper, 'table')
    head = ET.SubElement(table, 'thead')
    first = ET.SubElement(head, 'tr')
    for text in ('', 'IC50 Germination (mg/L)', 'IC50 Root Length (mg/L)',
                 'IC50 Shoot Biomass (mg/L)'):
        ET.SubElement(first, 'th', colspan='2' if text else '1').text = text
    second = ET.SubElement(head, 'tr')
    for text in ('', *(['R-Pulegone', 'S-Pulegone'] * 3)):
        ET.SubElement(second, 'th').text = text
    body = ET.SubElement(table, 'tbody')
    for species in SPECIES:
        row = ET.SubElement(body, 'tr')
        ET.SubElement(row, 'td').text = species
        for column in range(6):
            ET.SubElement(row, 'td').text = (
                '-' if species == SPECIES[2] and column in (2, 3) else '123 ± 4')
    return root


def test_complete_family_keeps_errors_missingness_and_endpoint_lanes(article):
    rows = potency_rows(ET.tostring(article), reviewed_at='2026-12-01')
    assert len(rows) == len({r['observation_id'] for r in rows}) == 18
    reported = [r for r in rows if r['status'] == 'source_reported_fitted_potency']
    missing = [r for r in rows if r['status'] == 'not_reported']
    assert len(reported) == 16 and len(missing) == 2
    assert {r['reported_error'] for r in reported} == {'4'}
    assert all(r['value'] == r['relation'] == r['reported_error'] == '' for r in missing)
    assert {r['endpoint'] for r in missing} == {'root_length'}
    assert {r['native_substance'] for r in missing} == {'R-pulegone', 'S-pulegone'}
    assert all(r['response_percent_eligible'] == 'false' and r['full_key'] == '' for r in rows)


@pytest.mark.parametrize('change', ['enantiomer', 'unit', 'species', 'context', 'value', 'version'])
def test_changed_source_contract_fails_closed(article, change):
    if change == 'enantiomer':
        article.find('.//thead/tr[2]/th[2]').text = 'S-Pulegone'
    elif change == 'unit':
        article.find('.//thead/tr/th[2]').text = 'IC50 Germination (uM)'
    elif change == 'species':
        article.find('.//tbody/tr/td').text = 'Other species'
    elif change == 'context':
        article.find(".//sec[@id='sec3dot4-plants-11-01296']/p").text = '7-day soil'
    elif change == 'value':
        article.find('.//tbody/tr/td[2]').text = '<123'
    else:
        article.find(".//article-id[@pub-id-type='pmcid-ver']").text = 'PMC9143748.2'
    with pytest.raises(ValueError):
        potency_rows(ET.tostring(article), reviewed_at='2026-12-01')


def test_identity_checks_absolute_stereochemistry_and_source_name():
    payload = {'PropertyTable': {'Properties': [{
        'CID': 442495, 'SMILES': 'C[C@@H]1CCC(=C(C)C)C(=O)C1',
        'InChIKey': 'NZGWDASTMWDZIW-MRVPVSSYSA-N',
        'IUPACName': '(5R)-5-methyl-2-propan-2-ylidenecyclohexan-1-one',
    }]}}
    result = enantiomer_identity(payload, 'R')
    assert result['full_key'] == 'NZGWDASTMWDZIW-MRVPVSSYSA-N'
    with pytest.raises(ValueError, match='name does not match'):
        enantiomer_identity(payload, 'S')
    record = payload['PropertyTable']['Properties'][0]
    record['SMILES'] = 'C[C@H]1CCC(=C(C)C)C(=O)C1'
    record['InChIKey'] = 'NZGWDASTMWDZIW-QMMMGPOBSA-N'
    # A valid S key/structure does not establish the source's R form.
    with pytest.raises(ValueError, match='stereochemistry'):
        enantiomer_identity(payload, 'R')
    record['SMILES'] = 'CC1CCC(=C(C)C)C(=O)C1'
    record['InChIKey'] = 'NZGWDASTMWDZIW-UHFFFAOYSA-N'
    with pytest.raises(ValueError, match='stereochemistry'):
        enantiomer_identity(payload, 'R')


def test_release_checks_hashes_and_preserves_existing_destination(tmp_path, article):
    source = tmp_path / 'source.xml'
    source.write_bytes(ET.tostring(article))
    registry = tmp_path / 'source_registry.jsonl'
    registry.write_text(json.dumps({
        'snapshot_id': 'synthetic', 'source_database': 'synthetic', 'release': PAPER,
        'retrieved_at': '2026-12-01T00:00:00Z', 'status': 'retrieved',
        'access_status': 'synthetic', 'path': source.name,
        'sha256': sha256(source.read_bytes()).hexdigest(),
    }) + '\n')
    (tmp_path / 'manifest.json').write_text(json.dumps({
        'products': {registry.name: sha256(registry.read_bytes()).hexdigest()},
    }))
    output = tmp_path / 'release'
    result = run(tmp_path, tmp_path, output, reviewed_at='2026-12-01')
    assert result['reported_potencies'] == 16
    assert result['accepted_response_training_rows_added'] == 0
    assert result['products']['potency_audit.csv'] == sha256(
        (output / 'potency_audit.csv').read_bytes()).hexdigest()
    with pytest.raises(FileExistsError):
        run(tmp_path, tmp_path, output, reviewed_at='2026-12-01')
    source.write_text('corrupt')
    with pytest.raises(ValueError, match='hash mismatch'):
        run(tmp_path, tmp_path, tmp_path / 'failed', reviewed_at='2026-12-01')
    assert not (tmp_path / 'failed/manifest.json').exists()
