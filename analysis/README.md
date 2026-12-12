# Analysis

The scripts in this directory prepare datasets, calculate chemical features,
evaluate models and create presentations. Most analyses need input bundles that
are not included in a clone. See [data](../docs/data.md) and
[reproduction](../docs/reproducibility.md).

## Setup

From the repository root:

```sh
uv sync --project analysis --locked
uv run --project analysis --locked pytest analysis/tests -q
uv run --project analysis --locked ruff check analysis
```

## Common entry points

| Task | Script |
| --- | --- |
| Rebuild tables from existing snapshots | [rebuild.py](rebuild.py) |
| Open the presentation notebook | [professor_notebook.py](professor_notebook.py) |
| Prepare chemical features | [structure.py](structure.py) and [formula.py](formula.py) |
| Evaluate compound models | [allelochemical_models.py](allelochemical_models.py) |
| Evaluate plant responses | [plant_benchmark.py](plant_benchmark.py) |
| Prepare toxicity data | [toxicity_expansion.py](toxicity_expansion.py) |
| Check bundle hashes | [bundle_access.py](bundle_access.py) |

Run a script with `--help` for its arguments. The
[experimental and predicted evidence guide](docs/modeled-evidence.md) describes
how those data are kept separate. Model results are exploratory and do not
establish safety or field effectiveness.
