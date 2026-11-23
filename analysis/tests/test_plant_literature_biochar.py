import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plant_literature_biochar as biochar
from evidence_release import structure
from plant_evidence_release import curate
from plant_literature_review import prepare


def _table(experiment, rows):
    headers = ['dish', 'chem', 'sp', 'conc', 'concmM', 'germnum', 'radlen', 'rad1', 'rad2', 'rad3']
    if experiment == 1:
        headers.extend(['batch', 'rep'])
    filename = biochar.EXPERIMENTS[experiment]
    return {'locator': filename, 'snapshot_sha256': f'exp{experiment}',
            'rows': [{'group': 'table', 'cells': [
                {'kind': 'td', 'text': value, 'locator': f'{filename}/{i}/{j}'}
                for j, value in enumerate(row)
            ]} for i, row in enumerate([headers, *rows])]}


def _identities():
    return {'PropertyTable': {'Properties': [
        {'CID': cid, 'Title': title, 'ConnectivitySMILES': smiles, 'InChIKey': structure(smiles)['full_key']}
        for (cid, title), smiles in zip(biochar.STANDARDS.values(),
                                         ('c1ccccc1', 'Cc1ccccc1', 'COC(=O)c1ccccc1O', 'CCC(=O)C'),
                                         strict = True)
    ]}}


def test_biochar_audits_all_dishes_and_requires_unambiguous_controls_and_measured_roots(monkeypatch):
    base = ['test', 'Benzene', 'Radish', '0.00001', '0.01', '10', '8', '7', '8', '9', '8', '1']
    controls = [[f'control-{i}', 'Benzene', 'Radish', '0', '0', '15', '10', '9', '10', '11', '8', str(i)]
                for i in (1, 2, 3)]
    no_germination = [*base]
    no_germination[0] = 'missing'
    no_germination[5:10] = ['0', '0', '0', '0', '0']
    wrong_batch = ['wrong-batch', *base[1:-2], '9', '1']
    experiment1 = [*controls, base, no_germination, wrong_batch]
    experiment2 = [['second-experiment', *base[1:2], 'lettuce', *base[3:-2]]]
    monkeypatch.setattr(biochar, 'EXPECTED_ROWS', {1: len(experiment1), 2: len(experiment2)})
    article = {'publication_id': biochar.DOI, 'snapshot_sha256': 'primary',
               'methods': [{'locator': 'Sec2'}],
               'tables': [_table(1, experiment1), _table(2, experiment2)]}
    decisions = biochar.adjudicate(article, _identities())
    assert [r['decision'] for r in decisions] == [
        'reject', 'reject', 'reject', 'accept', 'quarantine', 'quarantine', 'quarantine',
    ]
    result = prepare([article], decisions, reviewer = 'fixture', reviewed_at = '2026-11-22')
    source = {'status': 'retrieved', 'path': 'snapshot', 'source_database': 'fixture', 'release': '1', 'sha256': 'digest'}
    outcomes = curate(result, dict.fromkeys(('primary', 'exp1', 'exp2'), source), high = 40, low = 20)
    accepted, = [row for row in outcomes if row['disposition'] == 'accepted']
    assert accepted['normalized_inhibition_percent'] == 20
    assert accepted['derived_band'] == 'low'
    assert accepted['plant_species'] == biochar.SPECIES['radish']
    assert accepted['duration'] == '3'
    assert len(accepted['control_locator'].split(' | ')) == 3
    absent, = [row for row in outcomes if row['result_slot'] == 'Benzene:missing']
    assert absent['native_value'] == '0'
    assert absent['normalized_inhibition_percent'] is None
    with pytest.raises(ValueError, match = 'grid size changed'):
        biochar.adjudicate({**article, 'tables': [_table(1, experiment1[:-1]), _table(2, experiment2)]}, _identities())
