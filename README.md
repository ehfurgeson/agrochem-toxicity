# Agrochemical toxicity and allelochemical evidence

Which natural compounds merit experimental investigation when allelochemical
membership, target-plant response, crop injury and endpoint-specific toxicity
are considered together? The project keeps these questions on three research
paths and brings their evidence together on compound cards. Natural origin alone
does not establish safety. Current models are development results; independent
qualification remains unrun.

| Start here | What you can do |
| --- | --- |
| **[Review the December 9 models](docs/repository-review-2026-12-10.md)** | Check classifier coverage, toxicity evidence issues, reproduced metrics and review progress. |
| **[See the results](analysis/docs/ensemble-results-2026-12-02.md)** | Read the dated classifier, oral/aquatic and quantitative plant results, with release-bound claims and held-card examples. |
| **[Explore the tables](docs/data/README.md)** | Open the tracked offline example, browse release/model registers and find authorized access routes for local real-data tables. |
| **[Reproduce a figure or count](docs/data/example/README.md)** | Recompute the real 18-slot pulegone table count and synthetic card accounting offline using standard Python. Follow the analysis guide for locked scientific workflows. |
| **[Get data and reproduce analyses](docs/reproducibility.md)** | Find source citations, the initial compound selection, pinned downloads and the remaining historical-bundle requirements. |

| Task | Start here |
| --- | --- |
| Understand the project and code | [Documentation index](docs/README.md), [architecture](docs/architecture.md) |
| Review goals, data, models and scientific readiness | [Comprehensive project review](docs/comprehensive-project-review-2026-12-01.md) |
| Use the latest adopted evidence decisions | [2 December human-reviewed confirmed views and holds](analysis/docs/independent-evidence-review.md) |
| Use retrieval/normalization APIs | [Pipeline quickstart](pipeline/README.md) |
| Rebuild cached analysis or open the notebook | [Analysis quickstart](analysis/README.md) |
| Read current research checkpoints | [Dated findings](analysis/FINDINGS.md), [result inventory](docs/results.md) |
| Review compound activity/origin | [Researcher label guide](analysis/docs/label_review_guide.md) |
| Obtain or prepare inputs | [Data and provenance guide](docs/data.md) |

Requires Python **3.12+** and **uv**. From the repository root, set up each locked
environment separately and run the offline suites:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv sync --project pipeline --locked
UV_CACHE_DIR=analysis/.uv-cache uv run --project pipeline --locked --offline pytest pipeline/tests -q
UV_CACHE_DIR=analysis/.uv-cache uv sync --project analysis --locked
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline pytest analysis/tests -q
```

Environment setup may download dependencies. Offline tests need neither research
caches nor credentials. Live PubChem/ChEMBL acquisition uses network access;
EPA CompTox acquisition needs `COMPTOX_API_KEY`. Cached analysis uses existing
bundles and makes no retrieval requests.

| Location | Role |
| --- | --- |
| `pipeline/` | Maintained `agrotox` package, examples, offline tests, locked environment |
| `analysis/` | Maintained research scripts, notebook, policies, tests, locked environment |
| `docs/` | Navigation, architecture, data and result catalogs |
| `herbicide_target_tables/` | Preserved [source spreadsheet exports](herbicide_target_tables/README.md) |
| `Allelopathy_Potential_for_Green_Agriculture.md` | Literature reference; see [catalog](docs/references.md) |
| `prototype/` | [Historical standalone retrieval prototype](prototype/README.md) |
| `experiments/`, `notes/` | Ignored local preparation, provenance and research history |

**A fresh clone includes the initial curated compound selection, a small attributed
real-data example and synthetic integration rows.** The full real-data inputs and
frozen results require authorized transfer; no public bundle location is recorded.
`experiments/`, `notes/`, `analysis/data/` and `analysis/outputs/` are intentionally
ignored. The local `notes/GOALS.md` is the unmodified research compass, not a
clean-clone prerequisite. Read the [data guide](docs/data.md) before running
real-data examples. Raw snapshots and reviewed research inputs are distinct from
disposable tooling caches.
