# Setup and reproduction

Run commands from the repository root. Install [uv](https://docs.astral.sh/uv/)
and Python 3.12 or later for the pipeline and analysis environments:

```sh
uv sync --project pipeline --locked
uv sync --project analysis --locked
```

The optional PyCaret benchmark uses a separate Python 3.11 environment:

```sh
uv sync --project analysis/pycaret_benchmark --python 3.11 --locked
```

## Run the included example

```sh
python3 analysis/bundle_access.py docs/data/example/manifest.json
python3 analysis/cleanup_example.py docs/data/example
```

This needs only Python and does not fetch data. See the
[example guide](data/example/README.md) for what the outputs mean.

## Collect PubChem data

This creates a new collection from the included compound list. It needs internet
access and may differ from previously saved data.

```sh
PROJECT_WORK="$(mktemp -d "${TMPDIR:-/tmp}/agrotox.XXXXXX")"
mkdir -p "$PROJECT_WORK/inputs"
cp docs/data/initial-selection/compounds.csv docs/data/initial-selection/compound_classes.csv "$PROJECT_WORK/inputs/"
uv run --project pipeline --locked python pipeline/examples/fetch_snapshots.py \
  --data "$PROJECT_WORK/inputs" --input "$PROJECT_WORK/inputs/compounds.csv"
```

Resolve any failed requests before rebuilding. To use the collected snapshots:

```sh
uv run --project analysis --locked python analysis/rebuild.py \
  --source "$PROJECT_WORK/inputs" --output "$PROJECT_WORK/outputs"
```

This is a PubChem-only run. It does not include optional EPA data or cached
computed descriptors. Missing data stays missing. See [data](data.md) for other
sources and the download helper.

## Reproduce a saved result

Obtain the exact inputs, outputs, manifests and matching code from the maintainer.
The included [manifest index](../data/provenance/manifests/index.csv) identifies saved hashes;
`python3 analysis/bundle_access.py --help` explains how to verify transferred
files. The full research bundles are not available from a fresh clone.
