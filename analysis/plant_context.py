"""One exact assay-context contract for version-2 inventory, splits and benchmarks."""

import hashlib
import json

CONTEXT_V2 = (
    'plant_species', 'cultivar', 'endpoint', 'tissue', 'medium', 'vehicle',
    'control_basis', 'duration', 'duration_unit', 'dose_basis', 'dose_unit',
    'response_basis', 'native_unit',
)


def signature(row):
    return tuple(row.get(field, '') for field in CONTEXT_V2)


def validate_context(context):
    if set(context) != set(CONTEXT_V2) or any(
        not isinstance(value, str) or not value.strip() for value in context.values()
    ):
        raise ValueError('Full plant context requires every CONTEXT_V2 field as nonblank text')
    return dict(context)


def select_context(rows, context):
    """Select identical native contexts. Dose varies; species, time and units cannot."""
    context = validate_context(context)
    expected = signature(context)
    return [row for row in rows if signature(row) == expected]


def context_sha256(context):
    return hashlib.sha256(json.dumps(validate_context(context), sort_keys=True).encode()).hexdigest()
