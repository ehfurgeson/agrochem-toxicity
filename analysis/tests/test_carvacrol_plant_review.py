import sys
from itertools import count
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from carvacrol_plant_review import DOSES, SNAPSHOT, TABLE, observations
from plant_evidence_release import curate
from plant_response_benchmarks import panel


def test_carvacrol_standard_does_not_use_oil_controls_or_convert_dose_units():
    locators = count()

    def row(group, *cells):
        return {'group': group, 'cells': [
            {'text': cell, 'locator': f'table/cell/{next(locators)}'} for cell in cells
        ]}

    rows = [
        row('thead', 'Seed Germination (%)'),
        row('thead', '', 'Concentration µL/mL', 'Portulaca oleracea', 'Conyza canadensis'),
        row('tbody', 'TC1', '0 (control)', '80 ± 1 a', '60 ± 1 a'),
        row('tbody', 'Carvacrol', '0 (control)', '90 ± 2 a', '95 ± 2 a'),
        *(row('tbody', dose, '0 ± 0 b', '0 ± 0 b') for dose in DOSES),
    ]
    paper = {'snapshot_sha256': SNAPSHOT, 'tables': [{'locator': TABLE, 'rows': rows}]}
    candidates = list(observations(paper))
    assert len(candidates) == 8
    assert {row['native_control_value'] for row in candidates} == {'90', '95'}
    source = {'status': 'retrieved', 'sha256': SNAPSHOT, 'source_database': 'fixture',
              'release': '1', 'path': 'article.xml'}
    accepted = curate(candidates, {SNAPSHOT: source}, high = 40, low = 20)
    assert {row['normalized_inhibition_percent'] for row in accepted} == {100}
    policy = {'endpoints': {'germination_fraction': 'germination_emergence'}}
    options = {'medium': 'filter paper', 'family': 'germination_emergence'}
    assert not panel(accepted, policy, **options, dose_axis = 'mass_per_volume')
    assert len(panel(accepted, policy, **options, dose_axis = 'volume_per_volume')) == 8
    with pytest.raises(ValueError, match = 'exact version'):
        list(observations({**paper, 'snapshot_sha256': 'different'}))
