import sys
from itertools import count
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from momilactone_plant_review import DOSES, SNAPSHOT, TABLE, observations
from plant_evidence_release import curate
from plant_response_benchmarks import panel


def test_nominal_disc_mass_and_stimulation_survive_merged_cells():
    locators = count()

    def row(*texts):
        return {'cells': [{'text': text, 'locator': f'table/cell/{next(locators)}'} for text in texts]}

    rows = [
        row('Sample', 'Concentration (µg/mL)', 'L. sativa', 'E. crus-galli', 'S. altissima'),
        row('GR', 'RL', 'SL', 'GR', 'RL', 'SL', 'GR'),
        row('Methanol', '', *(['control'] * 7)),
    ]
    for label, concentration in DOSES.items():
        dose = [str(concentration)] if label in {'MA', 'ME'} else []
        means = ['0.0', '+60.93', '13.65', *(['nd'] * 4)] if label == '7KS' else ['32.0'] * 7
        rows.append(row(label, *dose, *means))
    extracted = {'snapshot_sha256': SNAPSHOT, 'tables': [{'locator': TABLE, 'rows': rows}]}
    candidates = list(observations(extracted))
    source = {'status': 'retrieved', 'sha256': SNAPSHOT, 'source_database': 'fixture',
              'release': '1', 'path': 'article.xml'}
    audited = curate(candidates, {SNAPSHOT: source}, high=40, low=20)
    b = [result for result in audited if result['native_substance'] == 'Momilactone B']
    assert len(b) == 7 and {r['dose'] for r in b} == {'80'}
    sterol = [result for result in audited if result['native_substance'] == '7-Ketostigmasterol']
    assert len(sterol) == 3 and {r['medium'] for r in sterol} == {'filter paper'}
    root, = [result for result in sterol if result['endpoint'] == 'root_length']
    assert (root['disposition'], root['dose'], root['normalized_inhibition_percent']) == ('accepted', '200', -60.93)
    assert root['native_result_text'] == '+60.93'
    assert sum(r['disposition'] == 'quarantined' for r in audited) == 7
    policy = {'endpoints': {'germination_fraction': 'germination_emergence'}}
    options = {'medium': 'filter paper on agar', 'family': 'germination_emergence'}
    assert not panel(audited, policy, **options, dose_axis='mass_per_volume')
    assert len(panel(audited, policy, **options, dose_axis='mass_per_disc')) == 6
