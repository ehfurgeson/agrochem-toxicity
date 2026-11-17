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

Additional choices are `npass-occurrence`, `npass-species`, `npass-activity` and
`npass-target`. URLs were inspected on the provider pages; NPASS is version 3.0,
COCONUT CSV-lite is November 2026. SQL dumps are not needed. `sources.json` records
URL, UTC acquisition time, version, license qualification, HTTP status, SHA256,
byte count and failures. A failed/partial download is retained and cannot be
silently retried over the same filename; choose a separate run for another attempt.
HTTP success alone does not qualify file format or scientific content.

Use exact full keys for admitted joins. Connectivity matches are review candidates.
Catalog membership, taxon/reference occurrence, measured toxicity and plant phenotype
remain separate axes. Missing evidence never means synthetic origin, low hazard or
plant inactivity. A/B independent-study counts remain unknown pending lineage review.
