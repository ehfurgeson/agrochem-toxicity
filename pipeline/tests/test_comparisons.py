"""Consolidation of comparable measurements into comparison records."""

import polars as pl
import pytest

from agrotox.analysis import comparison_records
from agrotox.tables import MEASUREMENT_SCHEMA, frame_from_rows

RULES = {
    "rat_oral": {"endpoint": "LD50", "species": "rat", "preferred_route": "oral"},
    "fish_96h": {
        "endpoint": "LC50", "organism_group": "fish", "preferred_duration_hours": 96,
    },
}


def measurement(**overrides):
    row = {
        "annotation_id": "ann-1",
        "compound_id": "PUBCHEM:1",
        "record_title": "Toxicity",
        "section_path": ["Toxicity", "Acute Effects"],
        "information_name": "LD50",
        "description": "Rat oral LD50",
        "value_raw": "LD50 rat oral 1000 mg/kg",
        "value_kind": "String",
        "reference_numbers": [1],
        "sources": [{
            "reference_number": 1,
            "source_name": "Source A",
            "source_url": "https://example.org/a",
            "reference_json": "{\"n\":1}",
        }],
        "information_url": None,
        "information_json": "{}",
        "raw_file": "raw/pubchem/1/toxicity.json",
        "retrieved_at": "2026-01-01T00:00:00Z",
        "endpoint": "LD50",
        "species": "rat",
        "organism_group": "mammal",
        "exposure_route": "oral",
        "medium": None,
        "duration_value": None,
        "duration_unit": None,
        "duration_hours": None,
        "value_numeric": 1000.0,
        "value_lower": None,
        "value_upper": None,
        "qualifier": "=",
        "unit_raw": "mg/kg",
        "unit_standardized": "mg/kg",
        "value_standardized": 1000.0,
        "value_lower_standardized": None,
        "value_upper_standardized": None,
        "formulation_flag": False,
        "parse_status": "complete",
        "parse_note": "",
        "pubchem_cid": 1,
        "preferred_name": "Alpha",
        "chemical_group": "herbicide",
        "subgroup": None,
        "hrac_group": "1",
        "input_queries": ["alpha"],
        "source_notes": [],
    }
    row.update(overrides)
    return row


def frame(*rows):
    return frame_from_rows(rows, MEASUREMENT_SCHEMA)


def test_equal_values_from_different_sources_consolidate():
    rows = frame(
        measurement(),
        measurement(
            annotation_id = "ann-2",
            value_raw = "LD50 rat oral 1000 mg/kg (study B)",
            sources = [{
                "reference_number": 7,
                "source_name": "Source B",
                "source_url": "https://example.org/b",
                "reference_json": "{\"n\":7}",
            }],
        ),
    )
    records = comparison_records(rows, RULES)
    assert records.height == 1
    record = records.row(0, named = True)
    assert record["support_ids"] == ["ann-1", "ann-2"]
    assert record["support_count"] == 2
    assert [support["source_name"] for support in record["supports"]] == ["Source A", "Source B"]
    assert record["supports"][0]["value_raw"] == "LD50 rat oral 1000 mg/kg"


def test_different_contexts_remain_separate_records():
    rules = {"mammal": {"endpoint": "LD50", "organism_group": "mammal"}}
    rows = frame(
        measurement(),
        measurement(annotation_id = "ann-2", species = "mouse"),
        measurement(annotation_id = "ann-3", exposure_route = "dermal"),
        measurement(annotation_id = "ann-4", duration_hours = 24.0),
    )
    records = comparison_records(rows, rules)
    assert records.height == 4
    assert sorted(records["species"].to_list()) == ["mouse", "rat", "rat", "rat"]
    assert sorted(records["exposure_route"].to_list()) == ["dermal", "oral", "oral", "oral"]


def test_alias_and_row_order_do_not_change_records():
    rows = frame(
        measurement(annotation_id = "ann-1"),
        measurement(annotation_id = "ann-2", value_standardized = 3000.0),
    )
    reversed_rows = frame(
        measurement(annotation_id = "ann-2", value_standardized = 3000.0),
        measurement(annotation_id = "ann-1"),
    )
    aliased = frame(
        measurement(annotation_id = "ann-1", input_queries = ["alpha", "101"]),
        measurement(annotation_id = "ann-2", value_standardized = 3000.0, input_queries = ["alpha"]),
    )
    first = comparison_records(rows, RULES)
    assert comparison_records(reversed_rows, RULES).to_dicts() == first.to_dicts()
    assert comparison_records(aliased, RULES).to_dicts() == first.to_dicts()


def test_null_durations_consolidate_and_are_kept():
    rows = frame(
        measurement(annotation_id = "ann-1", duration_hours = None),
        measurement(annotation_id = "ann-2", duration_hours = None),
    )
    records = comparison_records(rows, RULES)
    assert records.height == 1
    assert records["duration_hours"].to_list() == [None]
    assert records["support_ids"].to_list() == [["ann-1", "ann-2"]]


def test_inequalities_ranges_and_exact_values_stay_distinct():
    rows = frame(
        measurement(annotation_id = "ann-1"),
        measurement(annotation_id = "ann-2", qualifier = ">", value_standardized = 8000.0),
        measurement(
            annotation_id = "ann-3", qualifier = "range", value_standardized = None,
            value_lower_standardized = 2000.0, value_upper_standardized = 4000.0,
        ),
    )
    records = comparison_records(rows, RULES)
    assert records.height == 3
    assert sorted(records["qualifier"].to_list()) == ["=", ">", "range"]
    bounds = records.filter(pl.col("qualifier") == "range").row(0, named = True)
    assert bounds["value_lower_standardized"] == 2000.0
    assert bounds["value_upper_standardized"] == 4000.0
    assert bounds["value_standardized"] is None


def test_ineligible_and_unmatched_measurements_are_excluded():
    rows = frame(
        measurement(),
        measurement(annotation_id = "ann-2", parse_status = "partial"),
        measurement(annotation_id = "ann-3", formulation_flag = True),
        measurement(annotation_id = "ann-4", species = "rabbit"),
        measurement(annotation_id = "ann-5", unit_standardized = "mg/L"),
    )
    records = comparison_records(rows, RULES)
    assert records.height == 1
    assert records["support_ids"].to_list() == [["ann-1"]]


def test_each_definition_produces_its_own_comparison():
    rows = frame(
        measurement(),
        measurement(
            annotation_id = "ann-2", endpoint = "LC50", species = "rainbow_trout",
            organism_group = "fish", unit_standardized = "mg/L", value_standardized = 2.0,
            duration_hours = 96.0,
        ),
    )
    records = comparison_records(rows, RULES)
    assert records["comparison"].to_list() == ["rat_oral", "fish_96h"]
    assert records["compound_id"].to_list() == ["PUBCHEM:1", "PUBCHEM:1"]


def test_empty_inputs_return_typed_empty_records():
    records = comparison_records(frame_from_rows([], MEASUREMENT_SCHEMA), RULES)
    assert records.is_empty()
    assert records.schema["support_ids"] == pl.List(pl.String)
    assert records.schema["compound_id"] == pl.String
    with pytest.raises(ValueError, match = "nonempty"):
        comparison_records(frame(measurement()), {})
