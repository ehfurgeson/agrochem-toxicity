# Components and workflow ownership

The repository supports toxicity-profile comparisons and differentiating chemical
properties toward safer bioherbicides. Known natural-product–protein interactions
remain a broader research objective. Target references and assay evidence provide
context; selection classifiers and screening scores do not demonstrate binding.

```mermaid
flowchart LR
    S[Source snapshots and exact structure identity] --> R[Reviewed evidence ledger]
    R --> A[Two allelochemical membership tasks]
    R --> B[Endpoint-specific hazard models]
    R --> C[Context-specific plant response]
    A --> Q[Compound cards and exploratory review queue]
    B --> Q
    C --> Q
    Q --> E[Independent experimental evidence]
```

Within-task model combinations are development comparisons. Across tasks, cards
retain a vector of quantities, uncertainty, missingness and disagreements. They
never multiply the two classifier probabilities or replace observations with
predictions. Independent qualification is separately unrun.

The December 2 [module/workflow index](data/workflows.csv) classifies tracked
non-test Python modules by acquisition, identity/curation, model training,
evaluation, screening, reporting and historical reproduction. Paths, flat imports,
snapshot-bound script names and cross-component tests remain stable.

| Workflow | Owners under `analysis/` | Current boundary |
| --- | --- | --- |
| Source/review | `independent_review`, `allelochemical_reconcile`, `allelochemical_additions`, source-specific plant adapters | Original decisions and later scoped eligibility are distinct. |
| Membership | `allelochemical_labels`, `allelochemical_validation`, `allelochemical_models` | The December 2 tasks share positives. The December 9 Model 1 successor uses policy v5 and a larger commercial comparison cohort. |
| Oral / aquatic hazards | `oral_fingerprint_regression`, `oral_agreement`, `oral_lineage_audit`, `daphnia_transfer` | Endpoint/context-specific development estimates and lineage limits. |
| Plant response | `plant_evidence_release`, `plant_context`, `plant_task_inventory`, `plant_splits`, `plant_benchmark`, `plant_abstention` | Optional strict-v2 acceptance and common full-context selector; protected no-fit records. |
| Access / reporting | `bundle_access`, `release_registry`, `ensemble_report`, `cleanup_example` | Portable digest verification, release/model/claim indices, worked source trace. |
| Within-task comparisons | `within_task_ensemble` | Prespecified equal mean on paired saved OOF cases; no promotion. |
| Integration | `ensemble_review`, existing `screening_panel` / `screening_cards` | Explicit long-table contracts, held reasons, Pareto review strata and native-ID accounting. |
| Catalog inventory | `sprint_natural`, `sprint_catalog_cross` | Catalog joins, not execution of the requested full ensemble. |

`classifiers.py` models selection/coverage; `structure_models.py` owns historical
structural selection and shared feature utilities; `allelochemical_models.py`
owns current allelochemical membership tasks. They have different targets.
Sibling branch `feat/import-coverage` contains historical catalog generators;
[the audit](../analysis/docs/ensemble-implementation-2026-12-02.md) records their
path comparison. No module was moved or ported speculatively.



`pipeline/src/agrotox/` owns reusable inputs, identity, storage, source adapters,
parsing, normalization, endpoint matching and provenance. `sources/` owns
transport; `parsers/` owns source parsing. Examples expose individual operations,
not a unified CLI. See [pipeline guides](../pipeline/README.md).

`analysis/` owns research implementations and depends on sibling `pipeline/`
through its own locked environment. It is currently a flat script collection:

| Family | Modules (all under `analysis/`) |
| --- | --- |
| Evidence and presentation | `rebuild`, `build_traits`, `endpoint_analysis`, `endpoint_coverage`, `distributions`, `compare`, `classifiers`, `stats`, `presentation`, `professor_notebook` |
| Chemistry and labels | `formula`, `structure`, `labels`, `structure_models`, `screen` |
| Review and diagnostics | `review_assays`, `stress`, `ablations` |

`analysis/rebuild.py` reads prepared local source caches and writes separate
products. It is not a complete acquisition/bootstrap process. Bare sibling imports,
`runpy` invocation and `analysis/*.py` code hashing depend on this layout.
`pipeline/examples/endpoints.yaml` is shared research configuration. Preserve these
paths until a separately tested packaging or portability change is justified.

## Local preparation and earlier analysis

`experiments/01_curate_compounds.py`, `02_fetch_pubchem.py`, `03_fetch_epa.py`
and descriptor retrieval in `04_traits.py` are local preparation tools, absent
from a clone. The [data guide](data.md) records their inputs and manual gaps.
Earlier analysis has maintained replacements:

| Local script | Maintained replacement |
| --- | --- |
| `04_traits.py` | `analysis/build_traits.py` through `rebuild.py`; cached descriptors only |
| `05_distributions.py` | `analysis/distributions.py` |
| `06_compare.py` | `analysis/compare.py` |
| `07_classifiers.py` | `analysis/classifiers.py` |
| `08_epa_coverage.py` | `analysis/endpoint_coverage.py` |
| `endpoint_analysis.py`, `stats.py` | Same-named analysis helpers |

`experiments/stats.py` and `analysis/stats.py` were byte-identical at the cleanup
baseline. Other counterparts differ; this mapping assigns maintenance ownership,
not an assertion of output equivalence. Do not reintroduce descriptor network
retrieval into the offline rebuild.

## Test ownership

Run from the repository root:

```bash
uv run --project pipeline pytest pipeline/tests -q
uv run --project analysis pytest analysis/tests -q
uv run --project pipeline ruff check pipeline
uv run --project analysis ruff check analysis
```

Pipeline tests include cross-component regressions in `test_analysis_rebuild.py`,
`test_analysis_presentation.py` and the three `test_experiment_*.py` modules;
the historical names now cover maintained analysis behavior. Their pipeline
environment and autouse Requests block in `pipeline/tests/conftest.py` are
intentional. Analysis tests cover chemistry, labels, scaffold models and diagnostics
with RDKit/scikit-learn. Synthetic fixture documentation stays beside
[pipeline fixtures](../pipeline/tests/fixtures/README.md).

Do not consolidate environments or relocate tests just to match directory names.
Frozen manifests contain absolute paths and code/lock hashes; retain historical
files unchanged. A source move would require updating consumers and compatibility
checks together.
