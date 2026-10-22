# Experiments: herbicide and natural-product trait exploration

This directory holds exploratory work and the data it produces. **Raw data and generated outputs
remain gitignored; reviewed integration scripts are tracked explicitly.** The scripts are small and each one does a single job, so
a result can be re-derived one step at a time.

The pipeline itself lives in `pipeline/` and is unchanged by these scripts
except where they call its public functions. The scripts use the pipeline's
own retrieval, identity, normalization, coverage, comparison, and audit stages,
so the numbers here are the numbers the pipeline produces.

## Run order

```bash
cd /Users/ehfurgeson/Documents/GitHub/agrochem-toxicity
export UV_CACHE_DIR=pipeline/.uv-cache

uv run --project pipeline python experiments/01_curate_compounds.py   # the selection
uv run --project pipeline python experiments/02_fetch_pubchem.py       # PubChem evidence
uv run --project pipeline python experiments/03_fetch_epa.py           # EPA, needs a key
uv run --project pipeline python experiments/04_traits.py              # the trait table
uv run --project pipeline python experiments/05_distributions.py        # per group
uv run --project pipeline python experiments/06_compare.py             # group comparison
uv run --project pipeline python experiments/07_classifiers.py         # simple models
uv run --project pipeline python experiments/08_epa_coverage.py         # source comparison
```

Step 3 needs an EPA CompTox API key. It reads `COMPTOX_API_KEY` from the
environment, or from the repository's `.env` file when that variable is not
set. The key is only ever sent as a request header: it is never printed, never
written to a file, and never included in an error message. The step is
optional; every later step works without it and says which parts of the
analysis are missing.

Step 8 compares the endpoint coverage that PubChem and EPA hazard each
provide, using the pipeline's own matching rules for both.

## What is in the selection

`01_curate_compounds.py` builds the selection from the repository itself:

- **Herbicides** come from the "Representative Herbicide(s)" column of
  `herbicide_target_tables/Herbicide target table - HRACdb.csv`, one row per
  compound, with its HRAC group.
- **Natural products** come from the allelochemicals the Allelopathy book names
  explicitly plus the four compounds the professor asked for. Each carries its
  chemical class, and the full provenance table with the source line for every
  name is in `notes/CURATED_COMPOUNDS.md`. Plant extracts, mixtures, and
  chemical classes are not included.

Twelve names were changed to a form PubChem resolves, four of them to an
explicit CID because the name is ambiguous. Eleven named allelochemicals have
no PubChem record at all and are left out of the selection; they are listed in
`notes/EXPERIMENT_FINDINGS.md`.

The selection is written to `data/compounds.csv` in the pipeline's curated
input format, and the compound class is kept beside it in
`data/compound_classes.csv`.

## What the scripts produce

| File | Contents |
| --- | --- |
| `data/compounds.csv` | the curated selection |
| `data/compound_classes.csv` | the chemical class of each compound |
| `data/raw/pubchem/` | the validated PubChem snapshots the pipeline reads |
| `data/raw/pubchem_computed/` | the cached computed PubChem descriptors |
| `data/traits.parquet` | the wide trait table, one row per compound |
| `data/traits_long.parquet` | the same traits in long form, one row per value |
| `data/distributions.csv` | the per-group distribution of every numeric trait |
| `data/comparison.csv` | the group comparison with intervals and p-values |
| `data/classifiers.csv` | the classifier results and their weights |
| `data/epa_identity_candidates.parquet` | every EPA candidate with its structure and match strength |
| `data/epa_identity_crosswalk.csv` | approved, needs-review, and unresolved identities |
| `data/toxcast_assays.parquet` | the ToxCast assay evidence |
| `data/toxcast_coverage.csv` | assay counts per compound |
| `data/epa_hazard.parquet` | the EPA hazard observations |
| `data/epa_hazard_comparison.parquet` | the hazard records that map to the comparison rules |
| `data/epa_properties.parquet` | the long-form EPA properties |
| `data/epa_test_predictions.parquet` | the stored TEST predictions |
| `data/epa_endpoint_coverage.csv` | endpoint coverage from PubChem and from EPA hazard |

## Reading the results

Three things are easy to confuse, and the scripts keep them apart.

1. **A difference in the chemistry** is a difference in a molecular property:
   size, lipophilicity, polarity, complexity.
2. **A difference in study coverage** is a difference in how much was studied:
   annotation counts, distinct species, distinct endpoints. A herbicide having
   more PubChem annotations says something about the literature, not about the
   chemical.
3. **A difference in extracted measurements** is a difference in what the
   pipeline could turn into a comparable value. It depends on both the
   chemistry and the evidence available.

A missing value is never treated as zero, and a compound with no data is never
treated as a compound with no effect.

## Caveats

- The selection is purposive, not a sample of either group. It is the set of
  compounds the repository documents, so every number here describes this set.
- The EPA evidence covers the 136 compounds whose identity is approved. The 24
  that need a review decision and the 16 that are unresolved have no EPA
  evidence here, and a missing EPA trait is never a zero.
- The natural products are named in one book about allelopathy and are mostly
  small phenolic acids, terpenes, and coumarins. They are not a representative
  sample of plant-derived bioactive compounds.
- PubChem property values are computed by PubChem. They are descriptors, not
  measurements of this project's chemicals in this project's contexts.
- A classifier here describes this sample. It is not a safety score, it is not
  evidence that a compound is safe, and it does not generalize to compounds
  outside the selection.
- The permutation p-values are unadjusted and many traits were examined. A
  single small p-value is not a finding on its own.
- Name-to-PubChem resolution is a review task. Twelve names were changed to
  explicit CIDs or unambiguous names, and eleven compounds named in the source
  could not be retrieved at all. The InChIKey of every retrieved compound is in
  the trait table so the identity can be checked.

## Seven-endpoint cached coverage

`08_epa_coverage.py` rebuilds EPA evidence from selected raw caches through
`agrotox.epa_workflow.build_epa_hazard_offline`. It never reads the older
`epa_hazard_comparison.parquet` product. Both sources retain the full selected
compound universe, including compounds without approved EPA identities.

The shared pipeline definitions cover LD50, LC50, EC50, NOAEL, LOAEL, BMD, and
BMDL (eight policies because fish LC50 has broad and trout-specific contexts).
PubChem prose extraction remains acute-only. Its chronic zeros describe parser
coverage, not an absence of chronic evidence. EPA observations require an
explicit experimental source mark; BMD/BMDL remain model-derived points of
departure from that evidence, distinct from TEST predictions.

The eleven tables under `data/epa_analysis/` retain normalized values, study
context, provenance, review reasons, coverage, and summaries with dependency
sidecars. Chronic example policies are availability-only: heterogeneous studies
never become pooled potency medians. Missing approved caches raise an error.

Run `pipeline/.venv/bin/python -m pytest pipeline/tests/test_experiment_endpoints.py -q`
from the repository root for offline synthetic integration checks.

## Source-specific endpoint traits

`04_traits.py` rebuilds EPA endpoint analysis from raw caches before assembling
traits. `has_pubchem_<policy>` and `has_epa_<policy>` describe each source;
`has_<policy>` is their union. A source flag is null when its identity or
retrieval is unavailable, zero for assessed evidence with no eligible match,
and one for a match. The union is one if either source matches, zero only if
both sources were assessed without a match, and otherwise null. These flags
measure extracted evidence availability, not toxicity or safety. PubChem chronic
zeros reflect its acute-only parser. Unresolved selections remain in the table.
The source-specific flags replace the old PubChem-only meaning of `has_<policy>`.
EPA comparison counts also come from current normalized evidence, not old files.

No pooled chronic potency columns are added to the trait table. Study-level
normalized values remain in `data/epa_analysis/measurements.parquet`, with
context and review reasons. Optional EPA property and ToxCast traits retain
their existing separate source tables; TEST predictions are not merged.

## Endpoint distributions and comparisons

Steps 5 and 6 include every source-specific and combined endpoint flag, even
when all values are null or zero. Output kinds distinguish endpoint availability,
molecular properties, study coverage, and assay activity. Availability distributions
are binary evidence indicators, not distributions of doses or concentrations.
A missing group produces null estimates and `NA` in console output rather than a
zero or an exception. Per-group sample counts exclude missing/nonfinite values.
Unadjusted permutation p-values remain exploratory; the actual trait count is
reported dynamically. Sparse BMD/BMDL targets do not establish group differences.

Run `pipeline/.venv/bin/python -m pytest pipeline/tests/test_experiment_distributions.py -q`.

## Classifier preprocessing

Cross-validation learns median imputation and scaling on training folds only,
then applies those parameters to held-out compounds. A target requires at least
five examples of each class for five-fold validation; otherwise accuracy is null.
Old classifier accuracy products must be regenerated after this correction.

Run `pipeline/.venv/bin/python -m pytest pipeline/tests/test_experiment_models.py -q`.

## Seven-endpoint availability models

`07_classifiers.py` builds a target for every `has_<policy>`,
`has_pubchem_<policy>`, and `has_epa_<policy>` flag present in the trait table.
Missing target labels are excluded, never imputed to zero. Descriptors remain
the predictors; endpoint flags never enter the feature vector. Group membership
and the two original PubChem study-coverage models remain separate targets.
Outputs include assessed sample counts, positives, baseline, accuracy, and an
explicit status. Targets with insufficient class support retain a result row
with null accuracy and no fitted weights. These are availability models, not
models predicting endpoint doses or safety; TEST predictions remain separate.
