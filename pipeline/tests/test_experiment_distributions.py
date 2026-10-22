"""Availability summaries retain sparse endpoints without implying potency."""

import runpy
from pathlib import Path

import polars as pl
import pytest

EXPERIMENTS = Path(__file__).resolve().parents[2] / "experiments"


@pytest.mark.parametrize("script_name", ["05_distributions.py", "06_compare.py"])
def test_sparse_endpoint_flags_are_reported_as_availability(tmp_path, monkeypatch, script_name):
    monkeypatch.syspath_prepend(str(EXPERIMENTS))
    frame = pl.DataFrame({
        "chemical_group": ["herbicide", "natural_product"],
        "molecular_weight": [100.0, 80.0],
        "has_epa_NOAEL": [1, None],
        "has_epa_BMD": [None, None],
        "has_epa_BMDL": [1, 0],
    }, schema_overrides = {"has_epa_BMD": pl.Int64})
    path = tmp_path / "traits.parquet"
    frame.write_parquet(path)
    output = tmp_path / "result.csv"
    module = runpy.run_path(str(EXPERIMENTS / script_name))
    module["main"].__globals__.update(COMPOUNDS = path, OUTPUT = output)
    module["main"]()
    result = pl.read_csv(output)
    assert "has_epa_BMD" in result["trait"].to_list()
    assert result.filter(pl.col("trait").str.starts_with("has_"))["kind"].unique().to_list() == [
        "endpoint_availability",
    ]
    empty = result.filter(pl.col("trait") == "has_epa_BMD")
    if script_name == "05_distributions.py":
        assert empty["n_present"].to_list() == [0, 0]
        assert empty["median"].null_count() == 2
    else:
        assert empty["permutation_p"].to_list() == [None]
        assert empty["n_herbicide"].to_list() == [0]
        sparse = result.filter(pl.col("trait") == "has_epa_NOAEL").row(0, named = True)
        assert sparse["n_natural"] == 0
        assert sparse["median_difference"] is None
