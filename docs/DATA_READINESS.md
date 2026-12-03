# Plant evidence input readiness

**Dated checkout audit, preserved below.** Its absence statements apply to the
checkout then inspected. For 2 December availability use the
[current release register](data/releases.csv), [file/dependency findings](data/README.md)
and [implementation audit](../analysis/docs/ensemble-implementation-2026-12-02.md).

Base `dcbfc6f` was inventoried with Python 3.11.6. The locked projects use
CPython 3.13.12 and uv 0.12.15. Both environments synced from the local cache
using `uv sync --project <pipeline|analysis> --locked --offline`.

The private local inventory at `experiments/plant-evidence-readiness/inputs.json`
records path, byte size and SHA-256 for all 33 files under `data_imports/`
(729,175,512 bytes). All four products named in the imported plant manifest
match its hashes. The checkout contains zero tracked files under
`data_imports/`, `experiments/`, `analysis/data/` or `analysis/outputs/`.

| Input | Status |
| --- | --- |
| `data_imports/plant-v5/` | Verified release products, including the training CSV, compressed audit, source-yield table and reproduction source. This can support inspection of the frozen cohort. |
| `data_imports/structural_features.parquet` | Present and fingerprinted. The structural checkpoint's original run manifest is absent. |
| `data_imports/NICE/` | Present and fingerprinted. All eight files in the comparator's catalog command are present. |
| `data_imports/NPASS/` | Present and fingerprinted. Structure and toxicity tables for the comparator's catalog command are present. |
| Accepted-release upstreams | All eight manifest inputs are absent. They include plant-inventory and ChEMBL sprint tables, adoption features, flavonoid observations and structures, separated identities, and A/B evidence. |
| Primary evidence and old experiment outputs | Prior complete-publication snapshots, extra-source snapshots, assay-regression, plant-models-v5, and binding-pilot bundles are absent at documented locations. No pinned OPERA, COCONUT or LOTUS cache was present under the supplied imports or at the old experiment paths. |

Provider redistribution terms were not independently reviewed. Imported
source files are treated as local-use inputs. The checked-in document records
metadata only.

Historical reference points are 733 plant-v5 observations, 211 full
structures, 76 references, and 207 high and 526 low outcomes. The imported
training CSV was counted independently and agrees with the manifest.
The documented pooled chemical-group macro-F1 values are approximately
0.486 for the quantitative-only cohort and
0.535 with adopted categories. Those are historical model results.
Plant-v1, plant-models-v2, integrated-screen-v2 and results-v2 are retracted
after response-scale correction. Plant-v4's broader increase interpretation
was superseded by plant-v5.

**BLOCKED_INPUTS** applies to exact upstream reconstruction and prior
complete-study experiments. **NOT_RUN** applies to fresh model fitting and
catalog screening. Two source papers were subsequently recovered from the
versioned PMC Open Access archive. The primary table review records their
role in the new curation work. See [checkout delta](PRIVATE_REPO_DELTA.md)
and [primary table review](../analysis/docs/plant-primary-table-review.md).

## Offline verification

The initial run exposed platform-dependent path and fixture-newline
assertions in the pipeline tests, a working-directory dependency in the
analysis reproduction archive, and two existing analysis lint findings.
The branch includes separate commits for these corrections. The archived
test logs are in `experiments/plant-evidence-readiness/`.

```text
uv run --directory pipeline --locked --offline python -m pytest tests -q --tb=short
uv run --directory analysis --locked --offline python -X utf8 -m pytest tests -q --tb=short
uv run --project pipeline --locked --offline ruff check pipeline
uv run --project analysis --locked --offline ruff check analysis
```

The full locked suites passed 1,078 pipeline tests and 423 analysis tests.
Both Ruff checks passed. The focused acquisition check passed 80 pipeline
tests. The focused plant check passed 52 analysis tests, covering legacy
normalization, publication
page integrity, the reviewed release, primary tables, splits, benchmarks
and inactivity validation. The comparator's
`tests/test_catalog_hazard_review.py` is absent in this checkout.
All 33 imported files still match the kickoff fingerprint. Both recovered
PMC XML snapshots also match the archive metadata checksums.
