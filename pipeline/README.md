# Data pipeline

The `agrotox` Python package retrieves and caches chemical data, resolves
identities, normalizes observations and builds evidence tables. PubChem and
ChEMBL requests need internet access; EPA CompTox requests also need
`COMPTOX_API_KEY`.

## Setup

From the repository root:

```sh
uv sync --project pipeline --locked
uv run --project pipeline --locked pytest pipeline/tests -q
uv run --project pipeline --locked ruff check pipeline
```

## Use the pipeline

- [Fetch PubChem snapshots](examples/fetch_snapshots.py): provide a CSV or query names.
- [Fetch a ChEMBL assay](examples/fetch_chembl_assay.py): provide an assay ID.
- [Inspect snapshots](examples/inspect_snapshots.py): work with existing cached data.
- [Source code](src/agrotox/): clients, identity matching, normalization and tables.
- [Endpoint settings](examples/endpoints.yaml): policies used by analysis scripts.

Run each example with `--help`. See the [data guide](../docs/data.md) for sources
and the [reproduction guide](../docs/reproducibility.md) for a complete example.
