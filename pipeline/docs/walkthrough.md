# Walk through the pipeline

Run all commands from this project's root, where `pyproject.toml` lives. The
examples exercise retrieval, parsing, normalization, and compound coverage. They
do not yet consolidate equivalent evidence or calculate comparison statistics.

## 1. Check the environment and deterministic example

```sh
uv sync
uv run pytest tests/test_coverage.py -q
uv run pytest tests/test_parse.py -q
```

The synthetic selection contains four compounds: Alpha, Beta, Gamma, and
unresolved Unknown. Alpha has repeated oral results and a fish interval; Beta
has oral data; Gamma has a missing Toxicity section. Expected availability:

| Group | Policy | With data | Selected compounds |
| --- | --- | ---: | ---: |
| herbicide | rat oral LD50 | 1 | 1 |
| natural_product | rat oral LD50 | 1 | 3 |
| herbicide | fish LC50 | 1 | 1 |
| natural_product | fish LC50 | 0 | 3 |

Open `tests/test_coverage.py` while discussing this example. Ten copies of the
measurements leave these counts unchanged. An additional Alpha CID alias leaves
four selected compounds. Missing or unresolved members remain in the denominator.
The tests seed temporary snapshots and block all network calls.

## 2. Retrieve and inspect seven real candidates

Review `examples/candidates.csv` first. Names are queries, not a guarantee of the
intended stereoisomer or component. `chemical_group` supplies the denominator
group; `subgroup` records the selection category without changing endpoint rules.

```sh
uv run python examples/fetch_snapshots.py \
  --data .live-smoke/candidates-2026-10-15 \
  --input examples/candidates.csv

uv run python examples/inspect_snapshots.py \
  --data .live-smoke/candidates-2026-10-15 \
  --input examples/candidates.csv \
  --definitions examples/endpoints.yaml
```

Only the first command retrieves data. It prints a structured outcome per query
and exits with a nonzero status if any query fails. Successful queries remain
cached; rerunning resumes the selection. A cached missing Toxicity section is
also a successful retrieval. Reruns do not automatically refresh saved evidence.

The second command is offline. Read its output in this order:

1. Check selected CIDs, preferred names, and retrieval states. Inspect structures
   in `raw/pubchem/<CID>/properties.json` and confirm identity with your professor.
2. Check per-compound annotation and complete/partial/failed counts. These are
   extraction counts, not numbers of studies. `failed` means unsupported extraction,
   which can still preserve useful narrative toxicology.
3. Check binary policy availability and group counts. A complete dermal LD50 does
   not satisfy an oral rule. A fathead-minnow LC50 does not satisfy a trout rule.
4. Follow a matching evidence example's annotation ID, full source text, reference
   number, URL, and raw file. The later category previews are abbreviated to 200
   characters; they are a navigation aid.

The saved checkpoint has 197 annotations, 11 complete rows, five partial rows,
and 181 failed rows. Two of seven compounds have matching mammalian oral LD50
evidence; one of seven has fish LC50 evidence. None match the explicit trout
96-hour or Daphnia magna 48-hour rules. See [candidate review](candidate_review.md)
for the compound-by-compound findings and interpretation limits.

Snapshots and local outputs under `.live-smoke/` are ignored by Git. The commands
can create a fresh cache on another computer; PubChem content may differ later.

## 3. Compare rich evidence, censored evidence, and a missing section

```sh
uv run python examples/inspect_snapshots.py \
  --data .live-smoke/candidates-2026-10-15 \
  --definitions examples/endpoints.yaml \
  vanillin azadirachtin 'tricolorin A'
```

The denominator is now three. Vanillin supplies oral LD50 and broad fish LC50
availability. Azadirachtin supplies oral threshold evidence. Tricolorin A remains
selected with zeros because the saved PubChem Toxicity section is missing.
Azadirachtin's greater-than thresholds establish availability but cannot be used
as exact LD50 measurements. Vanillin's fish records have different species and
durations from the trout comparison; there is no automatic duration conversion
of a toxicity result to a different exposure period.

For an alias demonstration, retrieve an explicit CID after the named selection:

```sh
uv run python examples/fetch_snapshots.py \
  --data .live-smoke/candidates-2026-10-15 1183
uv run python examples/inspect_snapshots.py \
  --data .live-smoke/candidates-2026-10-15 \
  --definitions examples/endpoints.yaml vanillin 1183
```

The CID query reuses the validated vanillin bundle and registers its alias. The
inspection then has one compound with two input queries, counted once. A numeric
query must have a registered alias before offline selection can resolve it.

## 4. Follow the Python objects and review full evidence

Run this in a Python session started with `uv run python`, or a notebook using
the project's environment:

```python
from pathlib import Path
import polars as pl

from agrotox.coverage import coverage_tables, load_definitions, matching_expr
from agrotox.inputs import load_queries
from agrotox.normalize import normalize_rows
from agrotox.workflow import parse_snapshots

root = Path(".live-smoke/candidates-2026-10-15")
queries = load_queries(Path("examples/candidates.csv"))
annotations, compounds = parse_snapshots(root, queries)
measurements = normalize_rows(annotations, compounds)
rules = load_definitions(Path("examples/endpoints.yaml"))
matrix, groups = coverage_tables(compounds, measurements, rules)
print(matrix.to_dicts())
print(groups.to_dicts())

# Inspect all matching records, rather than a single preview per compound.
oral = measurements.filter(matching_expr(rules["mammal_oral_ld50"]))
for row in oral.to_dicts():
    print(row["annotation_id"], row["input_queries"], row["qualifier"],
          row["value_standardized"], row["unit_standardized"])
    print(row["value_raw"], row["sources"], row["raw_file"])

# Investigate exclusions: partial extract/formulation records remain reviewable.
review = measurements.filter(
    (pl.col("compound_id") == "PUBCHEM:5281303")
    & (pl.col("parse_status") == "partial")
)
for row in review.to_dicts():
    print(row["value_raw"], row["parse_note"], row["sources"])

# A narrower policy is an equality filter, never a source of missing context.
rat_oral = {**rules["mammal_oral_ld50"], "species": "rat"}
print(measurements.filter(matching_expr(rat_oral)).select(
    "compound_id", "qualifier", "value_standardized", "unit_standardized",
).to_dicts())
```

Discussion prompts: Is the chemical identity right? Is the record about the pure
compound, a formulation, or another substance? Which endpoint, organism, route,
and duration does the question require? Is a result exact, censored, or an
interval? Can its original study be checked? A binary coverage flag answers only
whether the saved evidence passes the declared extraction and matching policy.
