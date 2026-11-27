import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from screening_protocol import load_protocol, validate_protocol


def test_development_protocol_keeps_hazard_thresholds_unresolved():
    protocol = load_protocol()
    assert protocol['plant']['weed']['species'] == 'Echinochloa crus-galli'
    assert all(h['threshold'] is None for h in protocol['required_hazards'])


@pytest.mark.parametrize('section,key,value', [
    ('plant', 'dose_min', 251), ('plant', 'duration_h', float('nan')),
    ('plant', 'crop_max_inhibition_pp', 40), ('plant', 'medium', ''),
    ('support', 'folds', True), ('support', 'minimum_outer_groups', 1),
])
def test_incomplete_or_incompatible_protocols_fail(section, key, value):
    protocol = deepcopy(load_protocol())
    protocol[section][key] = value
    with pytest.raises(ValueError):
        validate_protocol(protocol)


def test_an_unreviewed_hazard_cutoff_cannot_be_activated():
    protocol = load_protocol()
    protocol['required_hazards'][0].update(threshold=3400, threshold_status='approved')
    with pytest.raises(ValueError, match='later reviewed'):
        validate_protocol(protocol)
