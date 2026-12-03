# Plant response expansion

Navigation: [December research map](ensemble-results-2026-12-02.md) ·
[Release access and availability](../../docs/data/README.md).

## Tier A/B root-length addition, 3 December 2026

The [Parthenium review adapter](../plant_parthenium_review.py) reads Tables 5
and 9 of [the pinned source paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9414375/).
The resulting strict release contains 20 root-length measurements for vanillic
acid and p-anisic acid on *Digitaria sanguinalis* and *Eleusine indica*. Each
compound–species pair contributes all five nominal treatment doses and retains
its published water control, native means and standard errors. The methods
identify commercial single compounds, one week of exposure, filter paper and
four replicates. Cultivars are unreported. The two simple named acids have
unambiguous structures. Other endpoints and compounds are outside this review.

From the repository root, generate the review and strict release into a fresh
local directory. The source XML is read directly from the existing dossier.

```powershell
$bundle = 'automated_data/model_additions_tier_a_b'
$output = 'experiments/plant-tier-ab-2026-12-03'
New-Item -ItemType Directory -Path $output -Force | Out-Null
uv run --project analysis --locked python analysis/plant_parthenium_review.py $bundle "$output/parthenium-review-v1.json" --reviewed-at 2026-12-03
uv run --project analysis --locked python analysis/plant_evidence_release.py "$output/parthenium-review-v1.json" $bundle "$output/parthenium-evidence-v1" --strict
uv run --project analysis --locked python analysis/plant_task_inventory.py --release "$output/parthenium-evidence-v1" --output "$output/parthenium-inventory-v1" --strict
```

The release accepts five low, eight intermediate and seven high observations.
Both tasks are exploratory. For `root-benchmarks-v1`, pass the new release as
an additional `--release` to the molar growth benchmark below. The local run
replayed the three previous evidence inputs using each archived manifest's
review file and snapshot root. The replay matched every archived measurement
on its original columns and resolved historical publisher code hash drift.
The combined panel grew from 375 to 395 rows, from 29 to 31 structures, and
from five to six studies. It still has three joint chemistry–study groups, so
the five-fold joint holdout remains infeasible. The addition is available in
the development panel. The existing pooled `plant-v5` and qualification status
retain their frozen scope.

## Eugenol source reconstruction — 1 December 2026

The historical expansion directory described below is absent in this checkout.
A **new reconstruction**, rather than a replay of its reported 44-row release,
now resides under `experiments/data_acquisition/2026-12-01-evidence-expansion/`.
The bounded two-family profile `plant_literature_matched_recovery_v1.json`
screened eugenol and the Ailanthus PMID 12590453 lead. It recovered one open
full text (`PMC9738586.1`, CC BY); the Ailanthus record has no reconciled PMCID
and remains a full-text recovery lead. The eugenol archive ZIP has SHA-256
`7ff4e6c1590b8cb29d90328a5f910afda51554756569abcf945ab950d3e0f5e2`;
its seven-page PDF has SHA-256
`bf7cf5d51cdcdb3a0a115089352fcf1685c770b92adb246f1b440289a4515947`.
[Primary paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9738586/)

The tracked `analysis/resources/eugenol_paper_plate_cells_v1.csv` preserves
all 23 panel–dose rows of Tables S4–S5, including germination/root/shoot means,
reported SD and significance letters, and the two reported root/shoot-ratio
columns. Those ratio columns are auxiliary derived source assertions, not
additional independent measurements. Five control rows and 18 treatment rows
yield **69 native response cells** across five plant panels. Extract/mixed arms
and the separate in-gel series are outside this bounded reconstruction.

`plant_eugenol_review.py` validates the complete panel/dose grid, positive
published comparators, numeric cells, pinned publication/supplement and exact
named achiral eugenol identity (PubChem CID 3314, full key
`RRAFCDWBNXTKKO-UHFFFAOYSA-N`). It emits a review for the existing publisher.
The source registry uses IDs `PMC9738586.1`, `PMC9738586.1-supplement`,
`eugenol-cell-transcription-v1` and `pubchem-eugenol`; the CSV entry must be
an exact copy of the tracked transcription. Entries bind actual source bytes,
retrieval dates, access scope and hashes under the declared snapshot root.
The draft also records its adapter and transcription hashes.

```text
uv run --project analysis --locked --offline python analysis/plant_eugenol_review.py REGISTRY SNAPSHOT_ROOT REVIEW --reviewed-at 2026-12-01
uv run --project analysis --locked --offline python analysis/plant_evidence_release.py REVIEW SNAPSHOT_ROOT RELEASE
uv run --project analysis --locked --offline python analysis/plant_task_inventory.py --release RELEASE --output INVENTORY
```

The local `eugenol-evidence-v3/` release accounts for all 69 cells:
**18 experimental germination ratios**, 36 held growth cells and 15 excluded
control references. Germination retains measured zeros and comprises 11 low,
two intermediate and five high responses. Its ratios explicitly assume the
single published comparator for each plant panel. The methods describe
dilution-specific ethanol/Tween controls, whose individual means are unavailable;
this view supplies no strict dose-matched-control claim. The reported table
triplicates and methods' “more than three” replication statement remain distinct.

All growth treatment cells are held because the `7DAG` table label does not
establish a common fixed exposure duration; ten zeros additionally occur with
absent or nearly absent germination. Native means and SD remain intact. This
scope is narrower than the historical report's 44 admitted measurements and
does not change that frozen report or silently reproduce its assumptions.
No strict matched contrast, prospective evaluation or canonical label is added.

The companion `eugenol-task-inventory-v3/` has four species–endpoint tasks and
five source assay contexts. Source context reports now retain declared assay
and context IDs, so cultivated and weedy rice panels remain separate even when
species and physical fields agree. This changes neither the study count nor
chemical group membership. Each task has one structure, one lineage and one
joint group; five-fold joint transfer is infeasible. No new model was fitted.

The same preflight rechecked all **449 product declarations in the handbook's
50-manifest register**: all hashes match. This verifies products, not complete
upstream availability, historical code replay or restored missing releases.

## Starting point and reuse

The expansion branch starts at `4e979d8` in the private checkout
`ehfurgeson/agrochem-toxicity`. That commit is 18 commits ahead of the
private remote's `main` at `dcbfc6f`, verified by a read-only remote
lookup. The public comparator
referenced in the plan is a separate checkout. The local
[checkout comparison](../../docs/PRIVATE_REPO_DELTA.md) explains the
absent joint-catalog scripts and the available screening helpers.

| Plan area | Already available at kickoff | Expansion boundary |
| --- | --- | --- |
| PR0 inputs | Hashed input inventory, frozen plant-v5 and documented checkout differences | Verify the new starting point and recent research releases |
| PR1 acquisition | Bounded PubMed and Europe PMC discovery, cached PMC Cloud JATS, source-cell extracts and selected supplement recovery | Reuse the clients to acquire compatible independent studies |
| PR2 measured evidence | Reviewed releases, source digests, exact-form checks, duplicate lineage checks, matched root-length normalization and descriptive bands | Extend only scientifically supported endpoint and context coverage |
| PR3 task inventory | Per-release and per-benchmark counts | Inventory comparable task and study support across releases |
| PR4 splits | Exact structure, scaffold/connectivity, study and joint frozen holdouts | Evaluate global cross-task assignments and a distinct leave-species-out diagnostic |
| PR5–6 models | Single-context continuous benchmark, earlier contextual classification and within-study regression | Compare pooled, specialist and shared quantitative models on matched protected rows |
| PR7 abstention | Frozen plant inactivity evaluator with FOR, FNR, domain holds and independent-sample checks | Apply only when a named task has out-of-sample predictions and validation support |
| PR8 selectivity | Accepted-screen hazard helpers and reviewed field/parasite source leads | Require source-adjudicated matched weed and crop contrasts |

The primary question is whether context-aware sharing improves
out-of-study quantitative predictions over task specialists and trivial
baselines without degrading individual tasks. The near-term anchor is
root length in cultivated radish and garden cress. The exploratory
comparison tracks each species and endpoint separately, uses signed
matched-control inhibition, and protects whole chemical and study
groups as appropriate. Independent model promotion requires both axes
and sufficient independent support. A leave-species-out diagnostic
tests a separate hypothesis and does not by itself establish transfer
to novel chemistry.

## Input and access status

The imported plant-v5 manifest and training CSV still have SHA-256
`c5217e6a2f05cf6cbf84a0eb75c1b25a92bf8ce2859c6c9010438154101a194a`
and `2573d0cbf99154c83c6b4edb32b5912ab2a81cbf449eab15ecb8f1aa5b7b8e70`.
The [input readiness inventory](../../docs/DATA_READINESS.md) records
the broader import coverage and historical counts. The structural
features parquet, NICE and NPASS are present. Historical complete
ChEMBL/ECOTOX and compatible-assay reconstruction inputs are absent at
the documented locations. The exact legacy rebuild remains blocked.

The available pilot and biochar reviewed release manifests have
SHA-256 `152c4924439a29581b5ce9cd8d535b247ef9a44127500e5c4de8b32e3f11b547`
and `3bee35d0e9604652bde16a4980282062ce7bfa5269a58bdf790883a99d77b38c`.
They provide 163 and 212 local accepted measurements, respectively.
The pilot release already includes the 64 monoterpene observations.
Treat publisher snapshots and data-import bytes as local inputs, with
licence and provenance recorded by each acquisition. PubMed and
Europe PMC provide discovery; permitted primary PDFs and JATS provide
reviewable evidence. Catalog and legacy evidence remain available for
exact-identity joins and historical comparison.

## Acquisition and review results

The new bounded PubMed run screened 17 publications and recovered five
versioned open full texts with four candidate numeric tables. The
offline replay used zero network requests and reproduced the extracted
evidence byte for byte. Cache status changed in the publication ledger.
The eugenol paper was independently recovered from the PMC Open Access
archive with its checksum-verified CC BY supplement. Tables S4 and S5
cover the complete published paper-plate concentration series for five
plant panels and three endpoints. The crop and weedy rice panels
retain separate assay contexts under one species for holdouts.
[Eugenol study and supplement](https://www.mdpi.com/2223-7747/11/23/3384#supplementary)

The published evidence release accounts for 69 cells, including
15 control references, 10 held root or shoot zeros and 44 admitted
measurements. The held zeros were from failed or nearly failed
germination cohorts. Germination itself retains the measured zeros.
The admitted evidence adds one exact structure absent from plant-v5
and the two previously reviewed releases. It includes four crop and
weed species, 18 germination fractions and 13 means each for root
and shoot length. Twenty-two admitted observations are low response.
The release records the original values and source spread. For
shoot and germination, the companion cell transcription records
native units and the publisher consumes a reviewed percent-of-control
scalar. The paper reports dilution-specific ethanol/Tween-80 controls
in Methods and publishes one comparator per species and endpoint.
The individual dilution-control means remain unavailable.

Across all three reviewed releases, 419 admitted observations describe
17 species–endpoint tasks and 23 source-specific assay contexts.
All tasks are exploratory under the inventory's joint-holdout gate.
Other acquisition leads illustrate the remaining gap. The rice
metabolite study provides comparable weed and crop assay designs but
restricts access to the underlying observations. The lettuce
eugenol-derived coumarins remain a source identity and matrix review
lead. Their synthetic provenance does not support natural occurrence.
[Rice metabolite data availability](https://pmc.ncbi.nlm.nih.gov/articles/PMC13205853/)
[Lettuce coumarin study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7238165/)

## Protected quantitative model comparison

The model comparison uses fixed ridge profiles and a median baseline.
The chemistry-only model sees descriptors but no assay context.
Specialists see chemistry, dose and duration within species and
endpoint. Shared models also see the species, cultivar, tissue,
endpoint and controlled vehicle categories. Encoders and scalers fit
inside each training fold. The benchmark excludes publication IDs,
source locators and observed-control values from predictor features.
It keeps molar and mass-per-volume dose axes separate.

The molar growth benchmark used 375 root-length observations, 29
exact structures, five studies and five reported plant names. The
species holdout has four taxonomic groups. It holds cultivated and
wild radish out together at species rank while retaining their
separate assay tasks. [Kew cultivated radish treatment](https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A77159305-1)

Scaffold, study, and leave-species diagnostics provided 1,125 out-of-fold
observations across the three protocols. Study holdouts can share
chemistry. Leave-species holdouts can share chemistry and studies.
The combined study-and-scaffold split had only three components, so
the five-fold joint run was infeasible.

| Held-out study task | Median MAE | Dose-only MAE | Pooled chemistry MAE | Specialist MAE | Shared MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cultivated radish root length | 21.69 | 21.89 | 26.67 | 42.25 | 21.90 |
| Garden cress root length | 24.14 | 22.60 | 31.32 | 44.16 | 28.29 |

All errors are in percentage points. Shared models improved on
specialists in these study diagnostics but failed to beat the best
trivial baseline. Each anchor task has only three contributing
study lineages, so the matched study differences lack a cluster
interval. Scaffold holdouts have conditional intervals over fixed
predictions and do not quantify retraining uncertainty. The
leave-species-out shared errors were 23.50 points in radish and
23.30 in cress, above the best simple baselines of 21.99 and 22.71.

The separate mass-per-volume runs evaluated 26 eugenol growth
responses and 18 germination responses by holding out species.
This source supplies one chemical and one study, so every
chemical or study holdout is infeasible. For held-out rice, the
shared model equaled the context-only model across both lengths
and germination. In the two-endpoint growth comparison it yielded
30.66 points of root-length MAE and 24.10 points of shoot-length
MAE. Dose-only was better for root length at 25.52. These are
one-study species-transfer diagnostics. The result gives no basis
for a hierarchical fit, new model promotion, or an inactivity
threshold. Coverage and FOR remain `insufficient_validation`.
The frozen legacy model and its binary policy retain their scope.

## Weed and crop contrast

Of four reviewed eugenol comparisons, the cultivated versus weedy
rice panel produced ten matched descriptive contrasts. The
comparisons with barnyardgrass, swollen fingergrass and false
daisy preserve 39 endpoint-dose records as unmatched because the
seeds received different dormancy pretreatments. At 0.16 mg/mL,
weedy rice root inhibition exceeded cultivated rice by 21.87
percentage points, while shoot inhibition was 28.73 points lower.
At 0.32 mg/mL the root contrast reversed to 31.79 points lower
in weedy rice. Separate matched controls support these point
differences. Joint replicate uncertainty and an exact-form hazard
review were unavailable, so the evidence supplies no ranked
candidate or field efficacy conclusion.
[Primary comparisons and methods](https://www.mdpi.com/2223-7747/11/23/3384#sec4-plants-11-03384)

## Reproducing the phase

The ignored `experiments/plant-response-2026-11-23-expansion/` directory
holds the query, verified supplement, checked source-cell
transcription, review draft, and versioned evidence, inventory,
benchmark and selectivity bundles. Each manifest binds the local
inputs and products. The first locked verification passed 1,078
pipeline tests and 436 analysis tests. Both Ruff checks passed.
The final focused analysis check passed 26 tests. A separate audit
verified eight bundle manifests, independently recalculated all
admitted eugenol responses and checked assigned split disjointness.

Use a fresh output directory for each command. Repeat `--release`
once per distinct reviewed release.

```text
uv run --project analysis --locked python analysis/plant_task_inventory.py --release RELEASE --output INVENTORY
uv run --project analysis --locked python analysis/plant_response_benchmarks.py --release RELEASE --medium "filter paper" --family growth --output BENCHMARK
uv run --project analysis --locked python analysis/plant_response_benchmarks.py --release EUGENOL_RELEASE --medium "filter paper" --family germination_emergence --dose-axis mass_per_volume --output GERMINATION_BENCHMARK
uv run --project analysis --locked python analysis/plant_selectivity.py --release EUGENOL_RELEASE --reviews analysis/resources/plant_selectivity_reviews_v1.json --output SELECTIVITY
```

The acquisition priority is to add studies that contribute new joint
study–chemistry components, measured low responses and repeatable
crop/weed protocols. A new paper can still attach to an existing
component through one shared scaffold. Check its prospective
split contribution before recovering all doses. Taxonomy-based
predictor validation, ordinal calibration, quantitative selectivity
intervals and toxicity-linked dossiers remain open.
