"""Validate a development protocol for a context-specific screening panel."""

import json
import math
from pathlib import Path

DEFAULT_PROTOCOL = Path(__file__).with_name('resources') / 'screening_barnyardgrass_radish_v1.json'
PLANT_CONTEXT = ('endpoint', 'tissue', 'medium', 'dose_basis', 'dose_unit', 'vehicle',
                 'control_basis')


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def validate_protocol(protocol):
    """Fail closed on incomplete context, thresholds, or independence requirements."""
    if protocol.get('schema_version') != 1 or protocol.get('status') != 'development_draft':
        raise ValueError('Only schema 1 development_draft protocols are supported')
    for key in ('protocol_id', 'application_scenario', 'life_stage', 'formulation',
                'threshold_rationale', 'loss_priority'):
        if not nonempty(protocol.get(key)):
            raise ValueError(f'Missing protocol field: {key}')
    plant = protocol.get('plant', {})
    for key in PLANT_CONTEXT:
        if not nonempty(plant.get(key)):
            raise ValueError(f'Missing plant context: {key}')
    for role in ('weed', 'crop'):
        if not all(nonempty(plant.get(role, {}).get(k)) for k in ('species', 'context')):
            raise ValueError(f'Missing plant role: {role}')
    if plant['weed'] == plant['crop']:
        raise ValueError('Weed and crop must identify distinct contexts')
    for key in ('duration_h', 'dose_min', 'dose_max'):
        if not finite(plant.get(key)) or plant[key] <= 0:
            raise ValueError(f'Invalid plant value: {key}')
    if plant['dose_min'] > plant['dose_max']:
        raise ValueError('Reversed application range')
    low, high = plant.get('crop_max_inhibition_pp'), plant.get('weed_min_inhibition_pp')
    if not (finite(low) and finite(high) and 0 <= low < high <= 100):
        raise ValueError('Plant thresholds must satisfy 0 <= crop < weed <= 100')
    support = protocol.get('support', {})
    for key, minimum in [('folds', 2), ('minimum_development_groups', 2),
                         ('minimum_outer_groups', 2)]:
        if type(support.get(key)) is not int or support[key] < minimum:
            raise ValueError(f'Invalid support requirement: {key}')
    if type(protocol.get('review_budget')) is not int or protocol['review_budget'] < 1:
        raise ValueError('Review budget must be a positive integer')
    hazards = protocol.get('required_hazards', [])
    if not hazards or len({h['endpoint_id'] for h in hazards}) != len(hazards):
        raise ValueError('Declare distinct required hazard endpoints')
    for hazard in hazards:
        for key in ('endpoint_id', 'species', 'route_or_medium', 'duration', 'unit',
                    'exposure_basis', 'effect_direction', 'threshold_status'):
            if not nonempty(hazard.get(key)):
                raise ValueError(f'Missing hazard context: {key}')
        if hazard['effect_direction'] != 'higher_is_lower_potency':
            raise ValueError('Unsupported hazard effect direction')
        if hazard['threshold_status'] != 'unresolved' or hazard.get('threshold') is not None:
            raise ValueError('Hazard thresholds require a later reviewed protocol version')
    return protocol


def load_protocol(path=DEFAULT_PROTOCOL):
    return validate_protocol(json.loads(Path(path).read_text(encoding='utf-8')))
