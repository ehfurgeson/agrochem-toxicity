"""Explicit schemas for nullable, native Polars tables."""

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

import polars as pl

from .contracts import Compound

TableSchema = Mapping[str, pl.DataType | type[pl.DataType]]

COMPOUND_SCHEMA = {
    "compound_id": pl.String,
    "pubchem_cid": pl.Int64,
    "input_queries": pl.List(pl.String),
    "preferred_name": pl.String,
    "chemical_group": pl.String,
    "subgroup": pl.String,
    "hrac_group": pl.String,
    "source_notes": pl.List(pl.String),
    "inchi": pl.String,
    "inchikey": pl.String,
    "smiles": pl.String,
    "connectivity_smiles": pl.String,
    "molecular_formula": pl.String,
    "molecular_weight": pl.Float64,
    "iupac_name": pl.String,
    "resolution_status": pl.String,
    "toxicity_status": pl.String,
}


def compound_table(rows: Iterable[Compound]) -> pl.DataFrame:
    """Construct a typed compound table, including empty and all-null columns."""
    return frame_from_rows(rows, COMPOUND_SCHEMA)


def frame_from_rows(
    rows: Iterable[Mapping[str, Any]], schema: TableSchema
) -> pl.DataFrame:
    """Build rows against an explicit schema without permissive null-producing casts."""
    return pl.DataFrame(list(rows), schema = schema, strict = True)


def read_table(path: Path, schema: TableSchema | None = None) -> pl.DataFrame:
    """Read native Parquet; missing/corrupt files raise, typed empty files are valid.

    If a schema is supplied, require its exact columns, order, and dtypes.
    No casts, column selection, or missing-file substitutions are performed.
    """
    frame = pl.read_parquet(path)
    if schema is not None and list(frame.schema.items()) != list(pl.Schema(schema).items()):
        raise ValueError(f"Table schema mismatch in {path}: expected {schema}, got {frame.schema}")
    return frame
