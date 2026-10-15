"""Inspect selected cached compounds and source annotations entirely offline."""

import argparse
import json
from pathlib import Path

from agrotox.inputs import load_queries, merge_queries
from agrotox.workflow import parse_snapshots


def main() -> None:
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument("--data", type = Path, required = True, help = "Existing data root")
    parser.add_argument("--input", type = Path, help = "Curated CSV or TXT query file")
    parser.add_argument("queries", nargs = "*", help = "Additional selected names or CIDs")
    args = parser.parse_args()
    queries = load_queries(args.input) if args.input is not None else []
    queries = merge_queries([*queries, *({"query": query} for query in args.queries)])
    if not queries:
        parser.error("Supply at least one query or a nonempty --input file")
    annotations, compounds = parse_snapshots(args.data, queries)
    print(f"Compounds: {compounds.height}; annotations: {annotations.height}")
    print(compounds.select(
        "compound_id", "input_queries", "resolution_status", "toxicity_status",
    ))
    print("Source previews (one per compound, text limited to 200 characters):")
    samples = annotations.unique("compound_id", keep = "first", maintain_order = True).head(3)
    for row in samples.to_dicts():
        print(json.dumps({
            "annotation_id": row["annotation_id"], "compound_id": row["compound_id"],
            "value_raw": row["value_raw"][:200], "section_path": row["section_path"],
            "reference_numbers": row["reference_numbers"],
            "sources": [{key: source[key] for key in (
                "reference_number", "source_name", "source_url",
            )} for source in row["sources"]],
            "raw_file": row["raw_file"],
        }, ensure_ascii = False, indent = 2))


if __name__ == "__main__":
    main()
