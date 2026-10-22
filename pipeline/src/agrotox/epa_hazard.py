"""EPA experimental hazard observations, mapped for the existing comparisons."""

import json
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import polars as pl

from .endpoints import ENDPOINT_UNITS
from .storage import epa_hazard_path, write_json
from .tables import (
    COMPARISON_INPUT_SCHEMA,
    EPA_HAZARD_COVERAGE_SCHEMA,
    EPA_HAZARD_SCHEMA,
    frame_from_rows,
)
from .units import duration_hours, normalize_unit

# The source's organism categories are mapped to the pipeline's vocabulary.
# An unmapped category stays null, and the original text is kept.
# The source names its organism categories in the plural, and a single value may
# arrive with either form, so both are accepted. An unmapped category stays
# null and the original text is kept in the hazard table.
ORGANISM_GROUPS = {
    "mammal": "mammal", "mammals": "mammal",
    "fish": "fish", "fishes": "fish",
    "aquatic invertebrate": "aquatic_invertebrate",
    "aquatic invertebrates": "aquatic_invertebrate",
    "algae": "algae", "algae ": "algae",
    "plant": "plant", "plants": "plant",
    "bird": "bird", "birds": "bird",
    "amphibian": "amphibian", "amphibians": "amphibian",
    "reptile": "reptile", "reptiles": "reptile",
    "invertebrate": "invertebrate", "invertebrates": "invertebrate",
}
# The source marks a record as experimental, as not experimental, or as
# undetermined. Only the first is a measured observation.
EXPERIMENTAL = "experimental"
# Retain the adapter's existing endpoint set, derived from the shared policy.
SUPPORTED_ENDPOINTS = set(ENDPOINT_UNITS)


def _duration_hours(value: float | None, unit: str | None) -> float | None:
    """Return the duration in hours, or unknown when the source has no duration.

    The source uses a negative sentinel and a placeholder unit for a missing
    duration, and it may report a unit the pipeline does not convert. None of
    those is an error: the duration is simply unknown.
    """
    if value is None or value <= 0:
        return None
    if unit is None or not unit.strip() or unit.strip() == "-":
        return None
    try:
        return duration_hours(value, unit)
    except (TypeError, ValueError):
        return None


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def parse_toxval(
    records: Iterable[Mapping[str, Any]], compound_id: str, retrieved_at: str,
) -> list[dict[str, Any]]:
    """Read the hazard observations of one substance into typed evidence.

    Every field comes from the record itself, including whether the record is
    experimental or predicted. A record whose value cannot be read is kept with
    a null value rather than being dropped or turned into zero.
    """
    rows: list[dict[str, Any]] = []
    for record in records:
        if not isinstance(record, Mapping):
            raise TypeError("A hazard record must be a mapping")
        rows.append({
            "compound_id": compound_id,
            "dtxsid": _text(record.get("dtxsid")),
            "toxval_type": _text(record.get("toxvalType")),
            "toxval_type_definition": _text(record.get("toxvalTypeDefinition")),
            "human_eco": _text(record.get("humanEco")),
            "source": _text(record.get("source")),
            "subsource": _text(record.get("subsource")),
            "qualifier": _text(record.get("qualifier")),
            "value_numeric": _number(record.get("toxvalNumeric")),
            "value_units": _text(record.get("toxvalUnits")),
            "value_numeric_original": _number(record.get("toxvalNumericOriginal")),
            "value_units_original": _text(record.get("toxvalUnitsOriginal")),
            "species_common": _text(record.get("speciesCommon")),
            "latin_name": _text(record.get("latinName")),
            "species_supercategory": _text(record.get("speciesSupercategory")),
            "exposure_route": _text(record.get("exposureRoute")),
            "exposure_method": _text(record.get("exposureMethod")),
            "exposure_form": _text(record.get("exposureForm")),
            "media": _text(record.get("media")),
            "strain": _text(record.get("strain")),
            "sex": _text(record.get("sex")),
            "lifestage": _text(record.get("lifestage")),
            "study_type": _text(record.get("studyType")),
            "study_duration_value": _number(record.get("studyDurationValue")),
            "study_duration_units": _text(record.get("studyDurationUnits")),
            "study_duration_class": _text(record.get("studyDurationClass")),
            "toxicological_effect": _text(record.get("toxicologicalEffect")),
            "experimental_record": _text(record.get("experimentalRecord")),
            "quality": _text(record.get("quality")),
            "qc_category": _text(record.get("qcCategory")),
            "guideline": _text(record.get("guideline")),
            "reference": _text(record.get("longRef")),
            "doi": _text(record.get("doi")),
            "title": _text(record.get("title")),
            "author": _text(record.get("author")),
            "year": _text(record.get("year")),
            "source_url": _text(record.get("sourceUrl")),
            "external_source_id": _text(record.get("externalSourceId")),
            "source_hash": _text(record.get("sourceHash")),
            "retrieved_at": retrieved_at,
        })
    return rows


def hazard_table(rows: Iterable[Mapping[str, Any]]) -> pl.DataFrame:
    """Return the typed hazard evidence table."""
    return frame_from_rows(list(rows), EPA_HAZARD_SCHEMA)


def hazard_coverage(hazards: pl.DataFrame) -> pl.DataFrame:
    """Summarize the hazard evidence available for each compound."""
    if hazards.is_empty():
        return frame_from_rows([], EPA_HAZARD_COVERAGE_SCHEMA)
    return (
        hazards.group_by("compound_id", "dtxsid", maintain_order = True)
        .agg(
            pl.len().cast(pl.Int64).alias("records"),
            (pl.col("experimental_record") == EXPERIMENTAL).sum().cast(pl.Int64)
            .alias("experimental_records"),
            pl.col("toxval_type").drop_nulls().n_unique().cast(pl.Int64)
            .alias("distinct_endpoints"),
            pl.col("latin_name").drop_nulls().n_unique().cast(pl.Int64)
            .alias("distinct_species"),
            pl.col("reference").drop_nulls().n_unique().cast(pl.Int64)
            .alias("distinct_references"),
        )
        .select(*EPA_HAZARD_COVERAGE_SCHEMA)
        .sort("compound_id")
    )


def as_comparison_input(hazards: pl.DataFrame) -> pl.DataFrame:
    """Map the hazard records onto the pipeline's comparison input contract.

    Only explicitly experimental records with supported endpoints are mapped,
    and only when the unit converts cleanly. An unsupported endpoint or an
    incompatible unit stays outside the comparison, where it remains
    inspectable in the hazard table.
    """
    rows: list[dict[str, Any]] = []
    for record in hazards.iter_rows(named = True):
        if record["experimental_record"] != EXPERIMENTAL:
            continue
        endpoint = record["toxval_type"]
        if endpoint not in SUPPORTED_ENDPOINTS:
            continue
        value = record["value_numeric"]
        if value is None or value <= 0:
            continue
        unit, factor = normalize_unit(record["value_units"], endpoint, record["media"])
        if unit is None or factor is None:
            continue
        group = ORGANISM_GROUPS.get((record["species_supercategory"] or "").casefold())
        hours = _duration_hours(record["study_duration_value"], record["study_duration_units"])
        rows.append({
            "compound_id": record["compound_id"],
            "endpoint": endpoint,
            "species": (record["latin_name"] or record["species_common"] or "").casefold()
            or None,
            "organism_group": group,
            "exposure_route": (record["exposure_route"] or "").casefold() or None,
            "duration_hours": hours,
            "unit_standardized": unit,
            "parse_status": "complete",
            "formulation_flag": False,
            "qualifier": record["qualifier"] or "=",
            "value_standardized": value * factor,
            "value_lower_standardized": None,
            "value_upper_standardized": None,
        })
    return frame_from_rows(rows, COMPARISON_INPUT_SCHEMA)


def _read_cached(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding = "utf-8")).get("response")


def fetch_hazard(
    root: Path, crosswalk: pl.DataFrame, client: Any,
) -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    """Retrieve the hazard evidence of every approved compound, reusing the cache.

    Only an approved DTXSID is requested. The returned tables are the hazard
    evidence, its coverage, and the comparison input the existing rules can use.
    """
    rows: list[dict[str, Any]] = []
    approved = crosswalk.filter(pl.col("status") == "approved")
    for entry in approved.iter_rows(named = True):
        dtxsid = entry["dtxsid"]
        path = epa_hazard_path(root, dtxsid)
        cached = _read_cached(path)
        if cached is None:
            cached = client.hazard(dtxsid)
            write_json(path, {
                "dtxsid": dtxsid,
                "provider": "EPA CompTox",
                "retrieved_at": datetime.now(UTC).isoformat(),
                "url": f"/hazard/toxval/search/by-dtxsid/{dtxsid}",
                "status": 200,
                "response": cached,
            })
        retrieved_at = json.loads(path.read_text(encoding = "utf-8"))["retrieved_at"]
        rows.extend(parse_toxval(cached, entry["compound_id"], retrieved_at))
    hazards = hazard_table(rows)
    return hazards, hazard_coverage(hazards), as_comparison_input(hazards)
