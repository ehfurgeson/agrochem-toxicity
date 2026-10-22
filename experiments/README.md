# Seven-endpoint herbicide and natural-product exploration

These experiments use the public `agrotox` pipeline to explore molecular traits
and toxicity-evidence availability in a purposive compound selection. Reviewed
analysis scripts and their tests are committed; raw caches, generated tables,
logs, and local preparation material remain ignored.

## Cached analysis

Run from the repository root with the existing pipeline environment:

```bash
pipeline/.venv/bin/python experiments/08_epa_coverage.py
pipeline/.venv/bin/python experiments/04_traits.py
pipeline/.venv/bin/python experiments/05_distributions.py
pipeline/.venv/bin/python experiments/06_compare.py
pipeline/.venv/bin/python experiments/07_classifiers.py
```

Equivalently, prefix each script with `uv run --project pipeline python`.
Step 8 requires an EPA crosswalk and the raw hazard cache of every selected
approved identity. Step 4 supports a PubChem-only run when no EPA crosswalk
exists; steps 5–7 then report the unavailable EPA flags explicitly. A missing
approved hazard cache is an error, never a zero-data observation.

Required local inputs are `data/compounds.csv`, `data/compound_classes.csv`,
validated PubChem bundles, and (when available) `data/epa_identity_crosswalk.parquet`
and `data/raw/comptox/hazard/`. Step 4 reuses cached computed descriptors under
`data/raw/pubchem_computed/`; it fetches missing descriptors from PubChem.
Steps 5–8 make no network requests. Optional ToxCast and EPA property coverage
products are read separately by step 4.

The existing local preparation scripts `01_curate_compounds.py`,
`02_fetch_pubchem.py`, and `03_fetch_epa.py` supply those inputs. They remain
outside this integration's tracked analysis code. Step 3 needs
`COMPTOX_API_KEY` in the environment or repository `.env`; an API key is not
needed for cached analysis. Source provenance and name/CID decisions currently
live in the local `notes/CURATED_COMPOUNDS.md` and should accompany a future
promotion of the curated selection. Do not commit `.env`, caches, or logs.

## Endpoints and evidence classes

The experiments load `pipeline/examples/endpoints.yaml`, covering all seven
types through eight named policies:

| Policy | Endpoint | Context |
|---|---|---|
| `mammal_oral_ld50` | LD50 | Mammal, oral, mg/kg |
| `fish_lc50` | LC50 | Broad fish availability, mg/L |
| `trout_lc50_96h` | LC50 | Rainbow trout, 96 hours, mg/L |
| `daphnia_ec50_48h` | EC50 | Daphnia magna, 48 hours, mg/L |
| `mammal_oral_noael_daily` | NOAEL | Mammal, oral, mg/kg-day |
| `mammal_oral_loael_daily` | LOAEL | Mammal, oral, mg/kg-day |
| `mammal_oral_bmd_daily` | BMD | Mammal, oral, mg/kg-day |
| `mammal_oral_bmdl_daily` | BMDL | Mammal, oral, mg/kg-day |

EPA measurements are rebuilt from selected raw caches through
`agrotox.epa_workflow.build_epa_hazard_offline`; legacy processed experiment
hazard tables are never analysis inputs. Source eligibility requires an explicit
experimental mark. BMD/BMDL remain **model-derived points of departure from that
evidence**, distinct from stored TEST predictions. Normalized study-level values
retain units, qualifiers, study context, provenance, and review reasons.

Chronic example policies count availability only: no heterogeneous chronic doses
are pooled into potency medians. Their summary medians remain null unless a
custom potency policy supplies the context required by the pipeline.
PubChem prose extraction remains acute-only. Its chronic zeros describe parser
coverage, not absence of chronic evidence. PubChem annotations are not all
independently verified as experimental. TEST predictions remain in their own
table and do not enter these distributions or classifiers.

## Trait flags and denominators

Both sources' coverage reports retain the full selected compound universe,
including unresolved identities and those awaiting EPA review. Audits explain
why a compound has no extracted match; coverage zero never implies no hazard.

The trait table preserves every selected compound and provides:

- `has_pubchem_<policy>`: evidence extracted from the PubChem cache.
- `has_epa_<policy>`: eligible evidence extracted from the EPA hazard cache.
- `has_<policy>`: the union of those source flags, replacing the earlier
  PubChem-only meaning of this prefix.

A source flag is one for a match, zero for an assessed source with no match,
and null when the identity/retrieval is unavailable. A union is one if either
source matches, zero only if both sources were assessed without a match, and
otherwise null. Empty retrieved EPA responses are assessed; unapproved identities
are not. Source-specific flags and audits must accompany interpretation.

Other traits retain computed PubChem descriptors (mass, XLogP, TPSA, hydrogen-bond
counts, complexity, etc.), PubChem extraction counts, ToxCast assay activity,
and EPA hazard/property counts. Missing optional traits remain missing.

## Distributions and comparisons

Steps 5–6 retain numeric traits and every endpoint flag, including all-null and
all-zero flags. Output kinds separate `molecular_property`,
`endpoint_availability`, `study_coverage`, and `assay_activity`.

Availability distributions describe binary evidence indicators, not toxicity
doses or concentrations. Each group has explicit present/missing counts. Missing
groups yield null estimates and console `NA`, not zero or exceptions. Group
comparisons report median differences, percentile bootstrap intervals,
unadjusted permutation p-values, and the probability that a value from the
herbicide group exceeds one from the natural-product group (AUC).

The selection is purposive, not representative. Multiple unadjusted tests and
sparse endpoints cannot establish general population differences, causation,
or safety. ToxCast fractions also depend on which assays tested each compound;
a shared-assay analysis is needed to investigate that confounding.

## Classifiers

Descriptors predict group membership, PubChem study coverage, or each
source-specific/combined endpoint availability flag. Endpoint flags are labels,
never predictor features. Missing labels are excluded rather than imputed to
zero. Training-fold median imputation and scaling are applied to held-out
compounds using the training parameters.

Five-fold validation requires at least five examples of each class. Other
targets retain a row with `insufficient_class_support`, null accuracy, and no
fitted weights. This includes absent BMD and sparse BMDL in the current caches.
Reported coefficients are full-sample descriptive fits for evaluated targets;
the models predict evidence availability, not endpoint doses or safety.

## Outputs and checks

| Output under `data/` | Contents |
|---|---|
| `epa_analysis/*.parquet` | Eleven current EPA evidence, coverage, audit, review, and summary tables, each with a dependency sidecar |
| `epa_endpoint_coverage.csv` | Source-specific counts with equal full-selection denominators |
| `compound_traits.parquet`, `.csv` | Wide traits with source-specific and combined endpoint flags |
| `traits.parquet`, `traits_long.parquet` | Existing compatibility exports; the long-form value column is text |
| `distributions.csv` | Per-group numeric summaries and availability distributions |
| `comparison.csv` | Group differences with sample counts, intervals, p-values, and AUC |
| `classifiers.csv` | Target counts, class balance, status, accuracy, and fitted weights |

Older `epa_hazard_comparison.*` and raw-ingestion products may still exist;
current endpoint consumers rebuild from raw caches instead of using them.
`PROJECT_STATUS_FOR_PROFESSOR.md` records a dated cached-run checkpoint.
Generated outputs stay local and must be refreshed after pipeline changes.

From the repository root:

```bash
pipeline/.venv/bin/python -m pytest pipeline/tests/test_experiment_endpoints.py pipeline/tests/test_experiment_distributions.py pipeline/tests/test_experiment_models.py -q
pipeline/.venv/bin/python -m pytest pipeline/tests -q
```

Tests use synthetic data and injected descriptor values. They verify raw-cache
rebuilding, all-seven-endpoint availability, null/zero distinctions, sparse
summaries, and valid classifier preprocessing without live API calls.
