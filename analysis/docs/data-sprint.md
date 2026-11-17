# Data-first evidence sprint

Run from the repository root in the locked analysis environment. Real inputs and
products belong in a **new ignored run directory**, never over an existing release.
This workflow adds source evidence; it does not adopt biological labels or fit models.

Freeze the original measured A, teacher-derived B and prepared selection memberships:

```bash
uv run --project analysis --locked python analysis/data_sprint.py \
  --release analysis/outputs/separate-evidence-2026-11-12-v2 \
  --selection analysis/outputs/structure-2026-10-27-verified/structural_features.parquet \
  --output experiments/data_acquisition/NEW_RUN/baseline
```

The freeze verifies A/B bytes against their original manifest and records upstream
paths, hashes, Git commit, full keys, original structures and unresolved selection
rows. The prepared selection includes 176 rows (116 selected natural products and
60 herbicides), rather than assuming the planning shorthand of about 120 is exact.
Selection membership alone does not establish natural occurrence or plant activity.

Acquire selected public exports explicitly (network required):

```bash
uv run --project analysis --locked python analysis/collect_data_sprint.py \
  --run experiments/data_acquisition/NEW_RUN \
  --only npass-structure npass-general npass-toxicity coconut-lite
```

Additional choices are `npass-occurrence`, `npass-species`, `npass-activity`,
`npass-target`, and the versioned `toxval-chemid`, `toxval-echa`, `toxval-test`,
`toxval-dictionary` workbooks. URLs were inspected on the provider pages and EPA
file index; NPASS is version 3.0,
COCONUT CSV-lite is November 2026. SQL dumps are not needed. `sources.json` records
URL, UTC acquisition time, version, license qualification, HTTP status, SHA256,
byte count and failures. A failed/partial download is retained and cannot be
silently retried over the same filename; choose a separate run for another attempt.
HTTP success alone does not qualify file format or scientific content.
NPASS text is stored losslessly as gzip, recording both stored and native hashes
and sizes. Acquisition refuses to start another source with less than 64 MiB free.

Inventory accepted plant policies and screen the existing ECOTOX snapshot:

```bash
uv run --project analysis --locked python analysis/sprint_plant_inventory.py \
  --adoption analysis/outputs/human-review-adopted-2026-11-11-final \
  --ecotox experiments/data/raw/ecotox/2026-09-15/source.zip \
  --output experiments/data_acquisition/NEW_RUN/plant-inventory
```

The accepted-policy inventory counts unique valid full structures and class-bearing
scaffolds within each policy; unresolved policies remain empty. Original accepted
source observations are copied separately. The compressed
`plant_activity_observations.csv.gz` retains native result/test/reference/species
JSON, concentration, qualifier, duration, control and locators for non-algal plant
growth (`GRO`), germination (`GERM`, `GMEN`) and biomass (`BMAS`, `DBMS`) candidates.
Non-algal vascular plants include aquatic species; habitat and medium still require
review. Chlorophyll, photosynthesis and protein effects are not automatically plant
growth observations. Registry strata are discovery groups, not harmonized assays.
All new labels stay unknown, including NOEC and nonsignificant effects. Numerical
effect values do not establish high/low response without a compatible within-assay
policy and primary source review. Existing identity holds remain in force.

Use exact full keys for admitted joins. Connectivity matches are review candidates.
Catalog membership, taxon/reference occurrence, measured toxicity and plant phenotype
remain separate axes. Missing evidence never means synthetic origin, low hazard or
plant inactivity. A/B independent-study counts remain unknown pending lineage review.
