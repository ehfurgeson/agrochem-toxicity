"""Explicit schemas for nullable, native Polars tables."""

from collections.abc import Iterable

import polars as pl

from .contracts import Compound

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
    return pl.DataFrame(list(rows), schema = COMPOUND_SCHEMA, strict = True)
