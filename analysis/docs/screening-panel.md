# Context-specific screening panel

Navigation: [December research map](ensemble-results-2026-12-02.md) ·
[Release access and availability](../../docs/data/README.md).

The first executable [roadmap](model-screening-status-2026-11-27.md#roadmap-to-a-multi-model-screening-panel)
boundary is a development protocol, loaded and validated by
`analysis/screening_protocol.py`. The versioned default is
[`screening_barnyardgrass_radish_v1.json`](../resources/screening_barnyardgrass_radish_v1.json).
It anchors barnyardgrass and radish normal-seedling germination at 15 days,
250 mg/L nominal single-compound exposure, and the reviewed Tween vehicle.
This laboratory context is supported by the existing
[Angelini source review](allelopathy-model-evidence-2026-11-25.md#plantaquatic-comparator-follow-up).
It does not establish a field formulation or useful application range.

The 40% minimum weed inhibition and 20% maximum crop inhibition reuse the existing
descriptive bands for development comparisons. They have not been selected by
optimizing nomination performance. The evidence was already inspected and cannot
serve as an untouched test. Future changes require a new protocol version,
development-only threshold selection, and an independently acquired test panel.
The review budget is 12 exact forms; numerical error-cost weights remain unresolved.

Rat acute oral LD50 and 48 h Daphnia immobilization EC50 are separate required
hazard axes for this initial planning screen. Their context and effect directions
are explicit, but exposure-based numerical thresholds remain unresolved. The
loader rejects attempts to activate those thresholds under this draft contract.
Other exposure routes and hazards need a field-use review. Missing hazards and
unverified natural occurrence remain unknown. This protocol cannot authorize
candidate advancement, physical assays or a claim of safety.

## Build a support-audited development panel

Run from the repository root in the locked analysis environment, using a fresh
output directory. Repeat `--release` for distinct reviewed releases. No network
access, refitting or threshold search occurs.

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/screening_panel.py \
  --release experiments/allelopathy-model-evidence-2026-11-25/angelini-release-v1 \
  --reviews analysis/resources/plant_angelini_selectivity_v1.json \
  --output experiments/screening-panel-2026-11-27/panel-v2
```

Use `--protocol PATH` for a separately versioned draft with the same schema.
Every supplied observation appears in `observation_audit.csv` with its original
context, response, qualifiers and provenance, plus eligibility and matching reasons.
Exact finite responses must match the protocol species/context, endpoint, medium,
vehicle, nominal dose axis/range and elapsed time. Source-adjudicated comparisons
use the existing selectivity review contract; an excluded or incompatible arm
cannot contribute to a matched pair. Bounds remain in the audit without being
converted to exact responses. Missing replication is counted, not imputed.

`contrasts.csv` keeps matched and held comparison records. `support.csv` reports
response bands, structure counts and study counts separately for weed and crop.
`split_membership.csv` and `split_audit.json` freeze existing exact, chemical,
study and joint study–chemistry splits. The joint split closes transitive bridges
across both plant arms before assignment and never falls back to a less protected
split. The default requires five folds, at least three development groups and two
outer groups, and low/high response support in each arm and partition. These are
minimum feasibility checks, not a power calculation or model qualification.
A missing independent split stops model comparison. All memberships are diagnostic:
already reviewed source data cannot become an untouched final test by relabeling it.

`protocol.json`, `support_summary.json` and `manifest.json` bind the configuration,
input bytes, code, lockfile and every product. All frozen source and product hashes
must match. Only drift in the historical `analysis/plant_evidence_release.py`
generator is allowed and explicitly recorded with frozen/current hashes; no frozen
manifest is rewritten. Missing sources, changed scientific inputs and changed
products fail verification. Inputs are rechecked before the completion manifest.
The output remains held under a draft protocol even if development support improves.

The 27 November run (`panel-v2`) reads 18 reviewed observations and retains six
matched observations, yielding three compound contrasts. All belong to one joint
study–chemistry group, so five-fold joint validation is infeasible. The other 12
observations concern species outside this pair. New same-protocol independent
studies and chemistry groups, including weak and intermediate responses, are
required before fitting or validating model agreement. Hazard and occurrence
review remain separate dependencies.

## Export held research cards

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/screening_cards.py \
  --panel experiments/screening-panel-2026-11-27/panel-v2 \
  --hazard-ledger analysis/resources/carvacrol_non_target_review_v1.csv \
  --output experiments/screening-panel-2026-11-27/cards-v1
```

`candidate_cards.json` exports every exact key with a matched descriptive contrast.
It preserves every dose/context contrast, source observation ID, primary locator
and source digest. Development response tags distinguish plant-effect follow-up,
crop-injury comparators and weak-weed-response comparators. Conflicting contrasts
retain all applicable tags; there is no score aggregation, nomination or ranking.
All matched forms are exported, so this held inventory is not a budget-selected
validation queue. The protocol's review budget applies to a future selection rule.

The optional repeatable `--hazard-ledger` accepts the explicit schema used by
[`carvacrol_non_target_review_v1.csv`](../resources/carvacrol_non_target_review_v1.csv).
Each record keeps its publication, snapshot digest, locator, native value, exposure
basis, evidence class, disposition and ledger line. The adapter identifies only
Daphnia 48 h immobilization EC50 in mg/L as the corresponding required axis;
other durations, species, statistics and endpoints remain contextual records.
Nominal, analytically verified nominal and measured concentrations remain separate
records. Matching keys do not resolve tested-form or source-review requirements.
No primary hazard snapshot is reopened by this export and no ledger entry becomes
an admitted training target. Unrepresented required axes remain `unknown`.

The local export has three held cards: thymol is a plant-effect follow-up,
carvacrol is a crop-injury comparator, and 1,8-cineole is a weak-response comparator.
The two phenols have linked aquatic records; all three lack admitted oral and
exact-form occurrence evidence in these inputs. Hazard thresholds remain
unresolved and qualified model agreement remains unevaluated. Candidate cards
show these limits even when the measured plant comparison meets the draft bands.
The manifest verifies the panel, ledger, dependencies and card product.

## Roadmap execution status

| Phase | Implemented boundary | Requirement to proceed |
| --- | --- | --- |
| 1 | Versioned laboratory development protocol | Field scenario, numerical error costs and hazard thresholds need review before a frozen nomination protocol |
| 2 | Verified plant panel, per-arm support and joint split audit | Acquire independent same-protocol studies and new joint chemical groups; the current one-study panel is insufficient |
| 3 | Plant benchmark families remain available; a fixed continuous oral fingerprint comparison is implemented | Do not fit new screening models until the matched tasks have protected support and applicable baseline comparisons |
| 4 | Fixed-budget oral agreement diagnostic implemented; no rule qualified | Need development predictions from qualified families, then a separately acquired untouched test |
| 5 | Three held, source-linked research cards | Complete exact-form occurrence, endpoint evidence and exposure review; budgeted diverse validation selection remains pending |

## Link frozen rat oral records

Add `--oral-release analysis/outputs/separate-evidence-2026-11-12-v2` to the
card command and choose a fresh output directory. The optional adapter reads
only the frozen release's `A_observations.csv`, `sources.csv` and named
`ice-acute-oral.xlsx` input. It verifies those consumed products and the workbook
against their recorded hashes; it does not claim to verify unrelated CATMoS/TEST
products or replay the historical generator. The workbook path is resolved from
the original manifest relative to the repository root.

For each exact-key candidate record, the adapter reopens the cited workbook row,
compares its native cells with the preserved JSON, recomputes the structure key,
and reapplies the explicit in-vivo rat acute oral LD50/mg/kg/single-chemical
checks. Exact values and inequalities survive separately; no bound becomes an
exact value or a median. Predicted records, mixtures, different species/routes
and daily-dose endpoints cannot fill this axis. Formula cells fail source review.

The adapter records the provider reference, sex, source record ID, worksheet
locator, workbook digest, native values and official source URL. A verified
provider cell does not verify the original experiment, test-material purity,
observation window or independent study lineage. All linked records therefore
remain `review_required`; absent records remain `unknown`. There is no new model
vote, threshold decision, primary-study admission or change to frozen labels.

The 28 November bundle `experiments/screening-panel-2026-11-28/cards-oral-v1/`
links thymol's **980 mg/kg** and carvacrol's **810 mg/kg** exact provider-reported
rat oral LD50 entries. These are lower than the historical 1,080 mg/kg low-LD50
bin boundary, which is a descriptive cohort cutoff rather than this protocol's
hazard threshold. Their aquatic records remain separate concerns. No qualifying
1,8-cineole oral record occurs in these consumed A inputs; that absence is not
a claim that the broader literature lacks oral data. All three cards stay held.

## Compare continuous oral representations

The oral endpoint has enough frozen measured-target structures for another
chemical-holdout diagnostic even though the matched plant panel lacks independent
support. The fixed experiment uses frozen-A training only and the unchanged
shared folds from `accepted_toxicity_models.py`; it does not refit the stored
median, descriptor ridge (alpha 1) or descriptor forest reference predictions.

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/oral_fingerprint_regression.py \
  --release experiments/data_acquisition/2026-11-17-accepted-experiments/toxicity-v2 \
  --reference experiments/data_acquisition/2026-11-17-accepted-experiments/toxicity-models-v2 \
  --output experiments/screening-panel-2026-11-28/oral-fingerprint-v2
```

Both newly fitted ridge profiles use fixed alpha 10 without tuning. Descriptor
scaling fits on training rows only. Fingerprints use binary chiral radius-2
Morgan bits (2,048); sparse ridge uses LSQR with tolerance 1e-6, without bit
scaling. The target is log10 rat oral LD50 in mg/kg. Only exact frozen-A targets
enter training; censored expansion rows cannot become numeric targets.
The full wider chemical universe is used solely to verify the original split's
transitive scaffold/connectivity protection. The loader checks unique/common
case membership, exact targets and saved folds for every reference model and
recomputes chemical groups to reject leakage through structures outside A.

The 28 November run has 4,234 held-out predictions per profile:

| Profile | MAE log10(mg/kg) | RMSE log10(mg/kg) | Spearman |
| --- | ---: | ---: | ---: |
| Stored training median | 0.6494 | 0.8782 | −0.093 |
| Stored descriptor ridge, alpha 1 | 0.6478 | 0.8593 | 0.208 |
| Stored descriptor forest | 0.6336 | 0.8312 | 0.267 |
| New descriptor ridge, alpha 10 | 0.6477 | 0.8583 | 0.207 |
| New Morgan ridge, alpha 10 | 0.5960 | 0.7878 | 0.422 |

Morgan minus forest MAE is −0.0376, with a paired conditional 95% chemical-group
interval of **−0.0606 to +0.0132**. The interval against the median also crosses
zero (−0.0933 to +0.0048). Against the new descriptor ridge, the interval is
−0.0758 to −0.0182. These intervals use 2,000 resamples of 1,096 chemical groups,
condition on the fitted predictions, and have no multiplicity adjustment.
Two folds each contain just one large chemical group (1,130 and 932 test
structures), so pooled structure counts overstate the breadth of independent
holdout support. The remaining folds contain 369, 361 and 364 groups. Morgan improves over the
forest in three folds and has higher MAE in two.

The bundle writes pooled and fold-level metrics, common-case predictions,
per-fold support, paired intervals and ridge weights. Every prediction carries
nearest-training Morgan similarity as a descriptive applicability diagnostic,
without a fitted domain gate. Descriptor weights use standardized features;
Morgan weights describe hashed bits, with collisions and correlated features.
Neither provides causal interpretation or feature-level significance.

This improves the observed pooled ranking/error diagnostic but does not establish
superiority to the forest under group uncertainty, independent publication
transfer, calibration or a screening threshold. The folds were evaluated before
this experiment and are not an untouched test. Descriptor and fingerprint ridge
fits share labels and model family; they do not supply independent safety votes.
No candidate scores, agreement gate or promoted model are produced.

## Diagnose oral agreement at a fixed review budget

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/oral_agreement.py \
  --models experiments/screening-panel-2026-11-28/oral-fingerprint-v2 \
  --output experiments/screening-panel-2026-11-28/oral-agreement-v2
```

The diagnostic uses the same 4,234 saved predictions and the protocol's fixed
12-form review budget, with no fitting or threshold optimization. It converts
continuous predictions to the historical LD50 bins: low ≤1,080, medium >1,080
to 3,400, high >3,400 mg/kg. These are derived regressor classes, distinct from
the dedicated classification forests' probabilities and published F1 scores.
A strict three-class rule scores only cases where both regressors assign the
same bin. Disagreements stay unscored and require review; they are never negatives.

| Rule | Scored coverage | Macro-F1 on scored cases | Low-LD50 recall over all actual low cases | Observed low cases in predicted high bin |
| --- | ---: | ---: | ---: | ---: |
| Descriptor forest regressor | 100% | 0.345 | 78.2% | 5 |
| Morgan ridge regressor | 100% | 0.431 | 69.2% | 116 |
| Strict bin agreement | 56.0% | 0.385 | 56.9% | 1 |

Strict agreement leaves 763 actual low-LD50 cases unscored. Its low-bin recall
among scored low cases is 87.7%, which must not replace the 56.9% all-case recall.
Flagging a low-bin call from either model instead captures 90.6% of actual low
cases but flags 3,529/4,234 compounds, with 55.6% precision. This is a broad review
signal, not an efficient 12-compound filter or an established hazard threshold.

For a separate high-bin review comparison, each single model ranks its high-bin
predictions by decreasing predicted LD50. The strict rule requires both predictions
above the high-bin boundary and ranks by their minimum. Exact keys resolve ties;
observed labels never enter ranking. All policies use the same budget:

| Rule | High-bin pool | Observed high bin among top 12 | Observed low bin among top 12 | Chemical groups among top 12 |
| --- | ---: | ---: | ---: | ---: |
| Forest | 51 | 8/12 | 1 | 8 |
| Morgan | 411 | 6/12 | 4 | 7 |
| Strict agreement | 23 | 10/12 | 0 | 6 |

The zero low-bin count in the strict top 12 is a small, retrospective observation,
not a reliability bound: its complete 23-compound pool still has one observed
low-LD50 case. Budget counts lack an independent uncertainty estimate. Signed
prediction-error Pearson correlation is 0.785 and absolute-error Spearman
correlation is 0.451; these are descriptive diagnostics with shared labels, not
independence tests. Improved regression MAE does not establish better hazard
screening at a class boundary.

The manifest binds the model bundle, consumed predictions, protocol and code.
Outputs preserve all common cases, confusion matrices, coverage denominators,
fixed-budget selections and unused-budget counts. There is no domain qualification,
new-study validation, matched plant test, natural-occurrence filter or evidence-first
comparison. This is an oral-only diagnostic; zero compounds are advanced.

## Audit original-study lineage before a study holdout

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/oral_lineage_audit.py \
  --cohort-release experiments/data_acquisition/2026-11-17-accepted-experiments/toxicity-v2 \
  --source-release analysis/outputs/separate-evidence-2026-11-12-v2 \
  --agreement experiments/screening-panel-2026-11-28/oral-agreement-v2 \
  --output experiments/screening-panel-2026-11-28/oral-lineage-v2
```

This reuses the oral adapter to verify every consumed native ICE source cell,
including its exact key, units, value, qualifier, reference and assay metadata.
The frozen cohort's source record IDs must occur among verified exact records;
the agreement cases must match the entire frozen cohort and its unchanged targets.
`source_cells.csv` keeps worksheet locators, source digests, provider references,
URLs and source-structure formal charge. `compound_lineage.csv` keeps exact and
censored counts separately and the minimum/maximum of exact provider values.
Those ranges are source summaries, not newly fitted or corrected targets.

The 28 November audit verifies **5,935 source cells**: **5,921 exact** and **14
censored**, covering all **4,234** frozen structures. There are **eight provider
reference labels**. The exact rows are dominated by undated ChemIDplus TEST
(3,216), HSDB (1,734), OECD eChemPortal (374) and ECHA ChemProp (347) labels.
These fields describe secondary sources rather than reviewed original study IDs.
**488 structures** have multiple provider labels, which cannot be counted as
independent confirmations. No verified primary-study linkage is supplied to this
audit, so verified primary studies are zero and the actual independent-study count
remains **unknown**. No study split is created from catalog labels or URL hosts.

`source_review.csv` retains five compounds flagged by the agreement diagnostic:
the observed low-LD50 case with two high predictions, and observed low cases in
the single-model top-12 review selections. This is an error-directed data-quality
queue, not a screening nomination. Each entry names the source records and asks
for original-report, test-form/counterion, sex, formulation and mirror reconciliation.
The dual-high/observed-low case is `GFBDYLUWSMRLAC-UHFFFAOYSA-O`, whose source cell
`acute_oral_11093` reports an exact **245 mg/kg**. Its supplied source structure
is charged. Nine cohort structures have charged source representations; this
flag neither establishes the tested salt nor excludes or relabels the compound.

Source-record verification is a prerequisite for review, not a substitute for
primary-study recovery. The output explicitly marks study holdout unsupported.
Recover original reports and adjudicate shared lineage before declaring a
new-publication test. Preserve old targets, benchmark memberships and manifests;
any source correction belongs in a separately versioned future release.
Error-directed review already uses known outcomes and cannot become an untouched
validation panel by assigning new fold names.
