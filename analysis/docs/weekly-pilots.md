# Weekly research pilots

These workflows advance the two tracks in the local research goals. They produce
exploratory comparisons and review evidence, preserving the distinction between
source selection and independently reviewed biological groups.

## EPA-first acute rat oral LD50

From the repository root, use an empty output directory outside input directories:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked python analysis/weekly_toxicity.py \
  --hazards experiments/data/epa_hazard.parquet \
  --crosswalk experiments/data/epa_identity_crosswalk.parquet \
  --traits analysis/data/compound_traits.parquet \
  --output analysis/outputs/weekly-toxicity-<date>-<run>
```

Inputs use the existing EPA hazard/crosswalk and compound-trait contracts; the
hazard table is inventoried before selection metadata is attached. Only approved
compound/DTXSID pairs enter comparison. The existing cache is selection-conditioned;
its source-first traversal does not establish population-wide discovery. Inventory
rows outside the supplied selection are counted explicitly and retained unresolved.
Optional `--labels` accepts the existing seven-column reviewed-label file, requiring
one activity policy. Supplying labels asserts their independent approval; provisional
review exports must never be supplied. Source groups alone leave biological labels
unknown. No API key or live requests are used.

`evidence.csv` retains every hazard row with exclusion/duplicate/exact/censored
status, original context JSON and citation. Eligibility requires explicitly measured
experimental acute rat oral LD50 with compatible mg/kg units, positive finite value,
valid qualifier and no recognized formulation/mixture flag. Unknown study type is
excluded. Other mammalian species, daily doses and predictions are excluded.

Duplicates require the same compound, reference, exposure context, qualifier and
normalized value. DOI is preferred over reference text; unreferenced records collapse
only when identical within a source. Different-reference duplicates cannot be
resolved automatically. Distinct exact values are retained with a discordance flag;
compound medians, minima/maxima and record counts expose their spread. These medians
are descriptive across the retained acute contexts, not meta-analysis estimates.

`compounds.csv` assigns each exact-value compound one vote in pooled linear
interpolated tertiles: low <= q1, medium q1 < value <= q2, high > q2. Ties stay together,
so groups need not have equal sizes. Identical cutoffs are reported explicitly;
no exact results yields empty cutoffs. Low LD50 means greater acute toxicity, not
low hazard. Censored bounds remain in the evidence export and compound counts but
never estimate cutoffs or enter primary bin denominators. Cutoffs describe this
cohort only and are not regulatory categories.

`groups.csv` supplies exact-compound denominators/proportions; the manifest records
policies, input/code/lock/output hashes and source inventory counts. SVG figures and
an interactive HTML distribution show the preliminary comparison. Selection groups
remain explicitly named `selected_herbicide` and
`unreviewed_natural_product_selection` unless reviewed origin/activity support
`natural_active` or `natural_tested_low_response`.

## Completion boundaries

A literature lead is not an accepted activity label. Dietary benignity is not tested
plant inactivity. The existing five-fold class/scaffold checks gate any biological
model; unsupported cohorts produce a readiness gap rather than a favorable fallback.
The model diagnostics contract is in [diagnostics-review.md](diagnostics-review.md).
Research bundles remain ignored and existing frozen results are never overwritten.
