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

## Literature-led structural pilot

The curated discovery resource `analysis/resources/weekly_literature.json` records
15 names from four primary publications, with source locators and assay-specific
caveats. It is an AI-assisted screen, not an approved label file. The 2024 field
study provides context-dependent low-response leads; absence of an accepted
plant-negative group is reported explicitly. Citral mixtures are excluded from
this single-structure pilot. Natural occurrence mentioned by an efficacy paper
still requires independent isolation/structure review.

Acquire new PubChem name resolutions/validated properties and primary-source pages
explicitly, preserving per-request status (including publisher 403 responses):

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked python analysis/weekly_literature.py \
  fetch --snapshots analysis/outputs/weekly-literature-sources-<date>-<run>
```

Then build offline into a new directory:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked python analysis/weekly_literature.py \
  build --snapshots analysis/outputs/weekly-literature-sources-<date>-<run> \
  --selection analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet \
  --output analysis/outputs/weekly-literature-<date>-<run>
```

Database SMILES/InChIKey agreement permits provisional descriptor calculations,
not source-identity or origin/activity approval. Unresolved identities remain in
`literature_evidence.csv` and are excluded from descriptors. All activity/origin
labels remain unknown. `source_packets.json` records publication-level context;
join using `source_id`. Preserve downloaded paper/SI files separately with URL,
retrieval time and hashes when automated HTML access fails.

Descriptor points and group medians/IQRs compare provisional literature identities
with supported unique selected herbicide structures. Exact full-key selection
overlaps are removed and listed in the manifest. Molecular weight is g/mol, logP
is RDKit calculated, TPSA is square angstroms, HBD/HBA are counts, and halogen
presence is binary (its mean is prevalence). Each descriptor supplies its own n.
The chart shows individual compounds with independent panel scales; the summary
CSV supplies medians and IQRs. This purposive comparison supports description,
not population inference or an accepted three-group biological claim. No biological
classifier is fitted by this workflow.

## Verified cross-track walkthrough

`weekly_report.py` verifies each upstream bundle's recorded research input/output
hashes before building a standalone HTML walkthrough, coefficient fold summaries,
model F1 figure and literature/LD50 and ECOTOX/literature overlap tables:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked python analysis/weekly_report.py \
  --toxicity analysis/outputs/weekly-toxicity-<date>-<run> \
  --literature analysis/outputs/weekly-literature-<date>-<run> \
  --models analysis/outputs/weekly-models-<date>-<run> \
  --ecotox analysis/outputs/weekly-ecotox-<date>-<run> \
  --evidence analysis/outputs/weekly-literature-sources-<date>-<run> \
  --output analysis/outputs/weekly-research-<date>-<run>
```

Repeat `--evidence` for preserved PDF/source bundles and archived input-version
bundles. The latter may satisfy a historical **input** hash only when their
recorded output file reproduces the exact expected SHA256; such resolutions are
listed in the new report manifest. Output tampering is always rejected. Historical
code hashes remain separate from research-byte verification. New literature
acquisitions freeze `acquisition_resource.json` in their own snapshots directory,
so later source annotations cannot invalidate acquisition provenance.

The 10 November checkpoint includes a separately preserved acquisition resource
whose hash matches the earlier immutable manifest; later PDF annotations have a
new resource hash. The final walkthrough uses the `-final` synthesis and
`-reviewed` literature bundle; earlier pilot runs remain preserved. The report
summarizes selection diagnostics and pending biological review, not a completed
three-group activity model.

## Expansion: study reconciliation and LD50 sensitivity

`expansion_toxicity.py --baseline <weekly-toxicity> --ecotox <selected-ecotox>
--crosswalk <source-decisions.csv> --output <new-directory>` verifies both bundle
manifests and freezes the historical 1,080/3,400 mg/kg boundaries. It exports
individual censored-observation compatible bins, exact-value compound medians,
within-compound study ranges, context missingness and aquatic context admission
by measured/unmeasured and concentration-basis strata. No censored threshold
becomes a point estimate or a compound-median label. Scenario-specific tertiles
are separately named; no historical boundary is overwritten.

The documented-context sensitivity requires a reference, sex, strain and explicit
positive elapsed study duration. An empty subset is a supported insufficiency
result, not a reason to relax criteria. The historical exact, reviewed-duplicate,
unresolved-overlap-excluded and documented-context scenarios have independent
counts and denominators. No new canonical ECOTOX records enter rat oral estimates
until the source identity and rat oral study context are approved/eligible.

`study_overlap_review.csv` supplies DOI/exact-normalized-title plus chemical-hint
candidate pairs with separate species, route, endpoint, duration and result checks.
Equal values and shared papers do not prove study identity. No rows are collapsed
by default. Optional `--decisions <csv>` can exclude a duplicate only for an
explicit pair, retained member, `same_observation` decision, reviewer/date and
source reference; cross-source collapse additionally requires source identity
approval. Contradictory retention decisions fail. Review decisions are recorded
assertions rather than automatic verification of scientific approval.
