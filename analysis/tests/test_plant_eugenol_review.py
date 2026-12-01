"""Synthetic full-family checks for source recovery and growth-timing holds."""

import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plant_eugenol_review import CELLS, PANELS, SUPPLEMENT, candidates
from plant_evidence_release import curate


@pytest.fixture
def source_family():
    rows = [
        {'panel': panel, 'dose_mg_ml': dose, 'germination_text': '100 ± 2 a',
         'root_text': '2.0 ± 0.1 a', 'shoot_text': '1.0 ± 0.2 a'}
        for panel, (_, doses) in PANELS.items() for dose in doses
    ]
    rows[1]['germination_text'] = '0 ± 0.0 c'
    identity = {'PropertyTable': {'Properties': [{
        'Title': 'Eugenol', 'SMILES': 'COc1cc(CC=C)ccc1O',
        'InChIKey': 'RRAFCDWBNXTKKO-UHFFFAOYSA-N', 'CID': 3314,
    }]}}
    return rows, identity


def test_source_family_preserves_zeros_native_means_and_conservative_growth_holds(source_family):
    rows, identity = source_family
    draft = candidates(rows, identity, reviewed_at='2026-12-01')
    assert len(draft) == len({r['raw_record_id'] for r in draft}) == 69
    source = {'status': 'retrieved', 'source_database': 'synthetic', 'path': 'source',
              'release': 'fixture', 'sha256': 'a' * 64}
    audit = curate(draft, {CELLS: source, SUPPLEMENT: source}, high=40, low=20)
    assert sum(r['disposition'] == 'accepted' for r in audit) == 18
    assert sum(r['disposition'] == 'quarantined' for r in audit) == 36
    assert sum(r['disposition'] == 'rejected' for r in audit) == 15
    zero = next(r for r in audit if r['endpoint'] == 'germination_fraction' and r['native_value'] == '0')
    assert zero['normalized_inhibition_percent'] == 100
    assert zero['reported_variance'] == '0.0' and zero['variance_kind'] == 'SD'
    assert all(r['duration'] == '' for r in draft if r['endpoint'] != 'germination_fraction')


@pytest.mark.parametrize('problem', ['missing_panel', 'duplicate_dose', 'zero_control', 'wrong_identity'])
def test_incomplete_or_invalid_family_cannot_silently_publish(source_family, problem):
    rows, identity = copy.deepcopy(source_family)
    if problem == 'missing_panel':
        rows = [r for r in rows if r['panel'] != 'Rice']
    elif problem == 'duplicate_dose':
        rows[1]['dose_mg_ml'] = '0'
    elif problem == 'zero_control':
        rows[0]['germination_text'] = '0 ± 0.0 a'
    else:
        identity['PropertyTable']['Properties'][0]['InChIKey'] = 'wrong'
    with pytest.raises(ValueError):
        candidates(rows, identity, reviewed_at='2026-12-01')
