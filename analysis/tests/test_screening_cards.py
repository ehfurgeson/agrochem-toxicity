import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_screening_panel import release_fixture

from screening_cards import build_cards, run
from screening_panel import run as run_panel
from screening_protocol import load_protocol
from sprint_report import verify_bundle


def test_cards_preserve_adverse_axes_unknowns_study_lineage_and_reported_basis():
    protocol = load_protocol()
    pairs = [{'full_key': 'key', 'status': 'matched_descriptive',
              'weed_mean_inhibition_pp': 90, 'crop_mean_inhibition_pp': -5}]
    hazards = [{'full_key': 'key', 'organism': 'Daphnia magna', 'endpoint': 'immobilization',
                    'hours': '48', 'statistic': 'EC50', 'unit': 'mg/L', 'value': '19.18',
                    'basis': 'nominal', 'disposition': 'external_probe', 'publication': 'paper'},
               {'full_key': 'key', 'organism': 'Daphnia magna', 'endpoint': 'reproduction',
                    'hours': '504', 'statistic': 'EC10', 'unit': 'mg/L', 'value': '0.843',
                    'basis': 'nominal', 'disposition': 'context_only', 'publication': 'other-paper'}]
    [card] = build_cards(pairs, [], hazards, protocol)
    assert card['review_roles'] == ['plant_effect_followup']
    assert card['queue'] == 'held'
    assert card['occurrence']['status'] == 'unknown'
    oral, aquatic = card['hazard_axes']
    assert oral['status'] == 'unknown'
    assert aquatic['status'] == 'review_required'
    assert aquatic['records'] == hazards[:1]
    assert card['all_linked_hazard_records'] == hazards
    assert aquatic['agreement_status'] == 'not_evaluated'
    # A crop injury finding stays visible even alongside a good plant contrast.
    pairs.append({**pairs[0], 'crop_mean_inhibition_pp': 100})
    [card] = build_cards(pairs, [], hazards, protocol)
    assert card['review_roles'] == ['crop_injury_comparator', 'plant_effect_followup']
    assert len(card['plant_contrasts']) == 2


def test_context_mismatch_or_unrelated_structure_does_not_fill_required_endpoint():
    pairs = [{'full_key': 'key', 'status': 'matched_descriptive',
              'weed_mean_inhibition_pp': -30, 'crop_mean_inhibition_pp': 5}]
    records = [{'full_key': key, 'organism': 'Daphnia magna', 'endpoint': 'immobilization',
                    'hours': hours, 'statistic': 'EC50', 'unit': 'mg/L'}
               for key, hours in [('key', '24'), ('other', '48')]]
    [card] = build_cards(pairs, [], records, load_protocol())
    assert card['review_roles'] == ['weak_weed_response_comparator']
    assert all(axis['status'] == 'unknown' for axis in card['hazard_axes'])


def test_card_export_is_bound_to_verified_panel_and_refuses_overwrite(tmp_path):
    release, _, reviews = release_fixture(tmp_path)
    panel, output = tmp_path / 'panel', tmp_path / 'cards'
    run_panel([release], reviews, panel)
    result = run(panel, [], output)
    assert result['cards'] == 3
    assert result['nominations'] == 0
    assert verify_bundle(output)['status'] == 'held_research_queue'
    assert all(c['queue'] == 'held' for c in json.loads((output / 'candidate_cards.json').read_text()))
    with pytest.raises(FileExistsError):
        run(panel, [], output)
    (panel / 'contrasts.csv').write_text('changed')
    with pytest.raises(ValueError, match='Product hash mismatch'):
        run(panel, [], tmp_path / 'other-cards')
