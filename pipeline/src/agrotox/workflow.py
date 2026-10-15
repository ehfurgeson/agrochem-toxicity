"""Offline composition of selected source evidence into typed stage tables."""

from pathlib import Path

import polars as pl

from .contracts import Annotation, Query, Snapshot
from .identity import reconcile_compounds
from .inputs import merge_queries
from .parsers.pubchem import flatten_sections
from .storage import compound_path, read_alias, read_snapshot
from .tables import annotation_table, compound_table


def parse_snapshots(root: Path, queries: list[Query]) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Return annotations and compounds from selected caches, without writes or HTTP.

    Validate the selection before reading. Load and flatten each selected CID
    once, retain unresolved queries, and propagate corrupt selected evidence.
    Pending/missing toxicity yields identity rows without annotation rows.
    """
    selected = merge_queries(queries)
    snapshots: dict[str, Snapshot] = {}
    by_cid: dict[int, Snapshot] = {}
    for query in selected:
        spelling = query["query"]
        alias = read_alias(root, spelling)
        if alias is None:
            continue
        cid = alias["cid"]
        if cid not in by_cid:
            snapshot = read_snapshot(root, spelling)
            if snapshot is None:
                raise ValueError(f"Selected alias disappeared while reading {spelling!r}")
            by_cid[cid] = snapshot
        snapshots[spelling] = by_cid[cid]
    compounds = reconcile_compounds(selected, snapshots)
    annotations: list[Annotation] = []
    for cid, snapshot in by_cid.items():
        if snapshot["metadata"]["toxicity_status"] != "found":
            continue
        annotations.extend(flatten_sections(
            snapshot["toxicity"], cid = cid,
            raw_file = str(compound_path(root, cid, "toxicity")),
            retrieved_at = snapshot["metadata"]["retrieved_at"],
        ))
    return annotation_table(annotations), compound_table(compounds)
