"""Consolidation of comparable measurements into reviewable comparison records."""

from collections.abc import Mapping

import polars as pl

from .coverage import matching_expr, validate_definitions
from .tables import COMPARISON_RECORD_SCHEMA, frame_from_rows

# The consolidation key separates records that differ in comparison context or
# in the result itself. ``organism_group`` is deliberately absent: a definition
# that constrains it already fixes that value, and species, route, and duration
# carry the remaining context.
_CONSOLIDATION_FIELDS = (
    "endpoint", "species", "exposure_route", "duration_hours", "unit_standardized",
    "qualifier", "value_standardized", "value_lower_standardized", "value_upper_standardized",
)
_REQUIRED_COLUMNS = {
    "annotation_id", "compound_id", "preferred_name", "chemical_group", "sources",
    "value_raw", *_CONSOLIDATION_FIELDS,
}


def comparison_records(
    measurements: pl.DataFrame, definitions: Mapping[str, Mapping[str, str | float | int]],
) -> pl.DataFrame:
    """Return one record per comparable value and context, with every supporter.

    Eligibility is shared with :func:`agrotox.coverage.matching_expr`, so a
    record exists only where a configured comparison applies. Equal values from
    different sources consolidate into one record that keeps the unique support
    identifiers, the original value text, and the nested source provenance of
    every supporter. Consolidation is equal-value consolidation, not evidence of
    independent studies.
    """
    rules = validate_definitions(definitions)
    missing = _REQUIRED_COLUMNS - set(measurements.columns)
    if missing:
        raise ValueError(f"Measurements are missing required columns: {sorted(missing)}")
    if measurements["compound_id"].null_count():
        raise ValueError("Measurement identities must be nonnull")
    records: dict[tuple, dict] = {}
    order: list[tuple] = []
    for name, rule in rules.items():
        matched = measurements.filter(matching_expr(rule))
        for row in matched.iter_rows(named = True):
            key = (name, *(row[field] for field in _CONSOLIDATION_FIELDS))
            record = records.get(key)
            if record is None:
                record = {
                    "comparison": name,
                    "compound_id": row["compound_id"],
                    "preferred_name": row["preferred_name"],
                    "chemical_group": row["chemical_group"],
                    **{field: row[field] for field in _CONSOLIDATION_FIELDS},
                    "support_ids": [],
                    "supports": [],
                }
                records[key] = record
                order.append(key)
            annotation_id = row["annotation_id"]
            if annotation_id not in record["support_ids"]:
                record["support_ids"].append(annotation_id)
            for source in row["sources"] or []:
                support = {
                    "annotation_id": annotation_id,
                    "value_raw": row["value_raw"],
                    "reference_number": source["reference_number"],
                    "source_name": source["source_name"],
                    "source_url": source["source_url"],
                    "reference_json": source["reference_json"],
                }
                if support not in record["supports"]:
                    record["supports"].append(support)
    rows = []
    for key in order:
        record = records[key]
        record["support_ids"] = sorted(record["support_ids"])
        record["supports"] = sorted(
            record["supports"], key = lambda support: (
                support["annotation_id"], support["reference_number"] or 0,
            ),
        )
        record["support_count"] = len(record["support_ids"])
        rows.append(record)
    # A deterministic order keeps the same inputs mapped to the same rows:
    # definition order first, then the consolidation fields.
    order_of = {name: position for position, name in enumerate(rules)}
    rows.sort(key = lambda record: (
        order_of[record["comparison"]], record["compound_id"],
        *[(record[field] is None, record[field]) for field in _CONSOLIDATION_FIELDS],
    ))
    return frame_from_rows(rows, COMPARISON_RECORD_SCHEMA)
