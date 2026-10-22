"""Experiment consumers of the current seven-endpoint cached workflow."""

import runpy
from pathlib import Path

import polars as pl
import pytest
import yaml

from agrotox.storage import epa_hazard_path, write_json
from agrotox.tables import EPA_IDENTITY_CROSSWALK_SCHEMA, frame_from_rows

EXPERIMENTS = Path(__file__).resolve().parents[2] / "experiments"


@pytest.fixture
def experiment_cache(snapshot_cache):
    crosswalk = frame_from_rows([
        {"compound_id": "PUBCHEM:101", "dtxsid": "DTXSID1", "status": "approved"},
        {"compound_id": "PUBCHEM:102", "dtxsid": "DTXSID2", "status": "approved"},
        {"compound_id": "PUBCHEM:103", "dtxsid": None, "status": "needs_review"},
    ], EPA_IDENTITY_CROSSWALK_SCHEMA)
    crosswalk.write_parquet(snapshot_cache / "epa_identity_crosswalk.parquet")
    records = [{
        "dtxsid": "DTXSID1", "toxvalType": endpoint, "toxvalNumeric": 10.0,
        "toxvalUnits": "mg/L" if endpoint in {"LC50", "EC50"} else
        "mg/kg" if endpoint == "LD50" else "mg/kg-day",
        "experimentalRecord": "experimental", "speciesSupercategory": "Mammals",
        "speciesCommon": "Rat", "exposureRoute": "oral",
    } for endpoint in ["LD50", "LC50", "EC50", "NOAEL", "LOAEL", "BMD", "BMDL (10)"]]
    records.append({**records[3], "experimentalRecord": "not experimental"})
    for dtxsid, response in [("DTXSID1", records), ("DTXSID2", [])]:
        write_json(epa_hazard_path(snapshot_cache, dtxsid), {
            "dtxsid": dtxsid, "retrieved_at": "2026-01-01T00:00:00Z",
            "status": 200, "response": response,
        })
    rules = {endpoint: {"endpoint": endpoint,
                       **({"standard_unit": "mg/kg-day"} if endpoint in
                          {"NOAEL", "LOAEL", "BMD", "BMDL"} else {})}
             for endpoint in ["LD50", "LC50", "EC50", "NOAEL", "LOAEL", "BMD", "BMDL"]}
    definitions = snapshot_cache / "endpoints.yaml"
    definitions.write_text(yaml.safe_dump(rules))
    (snapshot_cache / "compounds.csv").write_text(
        "query,chemical_group\nalpha,herbicide\nbeta,natural_product\n"
        "gamma,natural_product\nunknown,natural_product\n"
    )
    return snapshot_cache, definitions


def script(name, monkeypatch, **settings):
    monkeypatch.syspath_prepend(str(EXPERIMENTS))
    namespace = runpy.run_path(str(EXPERIMENTS / name))
    namespace["main"].__globals__.update(settings)
    return namespace


def test_coverage_rebuilds_raw_evidence_with_equal_denominators(experiment_cache, monkeypatch):
    root, definitions = experiment_cache
    output = root / "coverage.csv"
    module = script("08_epa_coverage.py", monkeypatch, DATA = root,
                    DEFINITIONS = definitions, OUTPUT = output)
    module["main"]()
    coverage = pl.read_csv(output)
    assert coverage.height == 28
    assert set(coverage["source"]) == {"pubchem", "epa_hazard"}
    for row in coverage.to_dicts():
        assert row["total_compounds"] == (1 if row["chemical_group"] == "herbicide" else 3)
    epa = coverage.filter(pl.col("source") == "epa_hazard")
    assert epa.filter(pl.col("chemical_group") == "herbicide")["compounds_with_data"].to_list() == [1] * 7
    summaries = pl.read_parquet(root / "epa_analysis" / "compound_summary.parquet")
    chronic = summaries.filter(pl.col("comparison").is_in(["NOAEL", "LOAEL", "BMD", "BMDL"]))
    assert chronic["exact_median"].null_count() == 4
    measurements = pl.read_parquet(root / "epa_analysis" / "measurements.parquet")
    assert measurements.height == 8
    assert (root / "epa_analysis" / "coverage.metadata.json").exists()
