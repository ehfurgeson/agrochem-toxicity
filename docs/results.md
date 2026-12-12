# Frozen result and export inventory

The [2 December presentation view](../analysis/docs/ensemble-results-2026-12-02.md)
leads with both Tier A/B classifier tasks, endpoint-specific hazards and the
quantitative plant path. Its [claim index](data/claims.csv), [model register](data/models.csv)
and [access register](data/README.md) link each result to a release.
Historical reports below retain their original cohorts and decisions.

The [formula-only follow-up](../analysis/docs/pycaret-model1.md#why-formula-features-suit-this-linear-svm)
adds ten fixed-formula models and an updated three-series chart, retaining all
earlier predictions. Formula linear SVM nearly ties combined XGBoost on macro F1
(0.954227 versus 0.954453), both with six errors on the same 135 cases. SVM has
one false negative / five false positives, but lower AUROC than XGBoost. The
`formula-models-v1`, `report-formula-v1` and `linear-svm-diagnostics-v1` bundles
under `model1-pycaret-2026-12-09/` retain the added fits, all 30 chart conditions,
coefficients and calibration/overfitting/source-composition diagnostics.

The initial [PyCaret Model 1 benchmark](../analysis/docs/pycaret-model1.md) adds research
comparisons without changing the accepted cohort or candidate: six feature sets,
then ten model families under two feature strategies, on the same 135 scored
original cases. Combined XGBoost has the highest observed macro F1 (0.954453),
with AUROC 0.960815 and recall 0.974026. Its descriptive FOR upper bound is 10.82%,
above the 5% target; uncertainty and source shortcuts remain material. Local
`model1-pycaret-2026-12-09/` bundles (export/features/models/interpret v1, report v2)
retain partitions, predictions, metrics, coefficients, OOB diagnostics and figures.
The separate locked PyCaret environment leaves main dependencies and Model 2 unchanged.

The [ChEMBL source-membership successor](../analysis/docs/model1-data-expansion-progress.md#chembl-source-membership-successor--current-model-1)
is the current Model 1 refit: **262 positives / 634 commercial comparators**, 734
fitted structures and 162 feature abstentions. It accepts 23 mapped S1 claims
from five publications after reassessing 22 complete assays / 201 activities.
Local releases `chembl-sniff-v1`, `chembl-sniff-comparison-v1` and
`chembl-sniff-diagnostics-v1` retain complete evidence, original-fold comparisons,
fixed-rule risks, intervals and source stress. Matched AUROC rises slightly while
recall falls and Brier worsens. The original fixed rule has 20/74 false omissions
and a 36.80% descriptive upper bound. All eligible additions remain included;
Model 2 stays frozen and qualification is unrun. Source qualifiers and ChEMBL
CC BY-SA attribution remain explicit.

The [PPIS sole-listed-ingredient successor](../analysis/docs/model1-data-expansion-progress.md#ppis-sole-listed-ingredient-successor--preceding-model-1)
is the preceding Model 1 refit: **239 positives / 634 commercial comparators**, 711
fitted structures and 162 feature abstentions. It accepts 487 inferred compound
claims, including 17 unresolved representations, and retains 39 preparations as
context without constituent labels. Local expansion releases `ppis-sniff-v3`,
`ppis-sniff-comparison-v1` and `ppis-sniff-diagnostics-v1` retain complete evidence,
labels, original-fold comparisons, fixed-rule risks and source/chemistry stress.
AUROC and recall deteriorate; the fixed-rule FOR is 25.35% with a 35.24%
descriptive upper bound. No valid data are filtered by performance and Model 2
stays frozen. Regulatory-category noise remains explicit; qualification is unrun.

The [asparagus source-table successor](../analysis/docs/model1-data-expansion-progress.md#asparagus-source-table-successor--preceding-model-1)
is the preceding Model 1 refit: **239 positives / 364 commercial comparators**, 589
fitted structures and 14 feature abstentions. All seven autotoxic-table entries
are accepted and mapped; four gain positive eligibility after Duke. Under the
local expansion root, `asparagus-sniff-v2`, `asparagus-sniff-comparison-v2` and
`asparagus-sniff-diagnostics-v2` retain the complete cohort, fixed original-fold
comparison, original-rule risks and source/chemistry stress. The fixed rule still
has 9/60 false omissions and a 24.72% descriptive upper bound; no qualified rule
is promoted. Model 2 stays frozen and data acceptance is independent of scores.

The [Duke source-category successor](../analysis/docs/model1-data-expansion-progress.md#duke-source-category-import--preceding-model-1)
is the preceding Model 1 refit: **235 positives / 364 commercial comparators**, 585
feature-supported training structures and 14 feature abstentions. It accepts all
139 plant-activity membership claims; 22 retain unresolved representations.
Local expansion releases `duke-sniff-v1`, `duke-sniff-comparison-v1` and
`duke-sniff-diagnostics-v2` retain the cumulative cohort, original protected cases,
fixed original screening-rule diagnostics and source-transfer stress. Observed
FOR remains 15% with a 24.72% descriptive upper bound. Model 2 stays frozen;
valid data remain accepted and independent qualification is unrun.

The [complete Sukhoverkov source import](../analysis/docs/model1-data-expansion-progress.md#complete-sukhoverkov-sniff-test-import--preceding-model-1)
supplies the preceding Model 1 refit: 144 positives / 364 commercial comparators,
495 feature-supported training structures and 13 feature abstentions. All 360
source memberships are accepted; seven retain unresolved representations. Under
`experiments/data_acquisition/model1-expansion-2026-12-09/`, releases
`sukhoverkov-sniff-v1`, `sukhoverkov-sniff-comparison-v1` and
`sukhoverkov-sniff-diagnostics-v1` preserve cumulative evidence, labels, refit,
original-fold comparisons and source/chemistry stress. Worse validation results
remain reported without filtering data. Model 2 stays frozen; qualification is
unrun and source acquisition is active.

The [verified book-table import](../analysis/docs/model1-data-expansion-progress.md#verified-book-review-import--preceding-model-1)
is the preceding Model 1 refit. The local
`experiments/data_acquisition/book-review-2026-12-09/model1-v2/` release contains
the complete table audit, 115 accepted membership records, policy-v3 labels and
the fixed-profile raw candidate. All 115 in-scope entries enter its 144-positive /
89-comparator cohort; three rows were skipped at the user's request. Full-key
deduplication yields 114 reviewed identities. Source/identity snapshots and
transcriptions are pinned. Model 2 stays frozen; no new qualification or
comparative performance estimate is asserted.

The [current expansion progress tracker](../analysis/docs/model1-data-expansion-progress.md)
records the user's eligibility-only data acceptance instruction. All 29 verified
commercial additions and both new positives are included (79/89). Under the local
expansion root, `eligible-reviewed-v1`, `eligible-labels-v1`,
`eligible-cumulative-comparison-v1` and `eligible-development-v1` retain the complete
pre-book cohort, fixed original evaluation and raw refit. Lower AUROC is reported without
filtering valid data; qualification remains separate. Earlier decisions below
are historical. Model 2 stays frozen; these pre-book artifacts are historical.

The [9 December exact trans-cinnamic designation](../analysis/docs/compound_sources.md#exact-trans-cinnamic-p1-literature-designation--2026-12-09)
adds a second positive to Model 1's development cohort (79/60), preserving older
generic-form holds. The local expansion root contains `asparagus-reviewed-v1`,
`asparagus-labels-v1`, `asparagus-comparison-v1`, `asparagus-cumulative-comparison-v1`,
`asparagus-acceptance-v1` and `asparagus-source-stress-v1`. Original evaluation
cases/folds stay fixed; qualification remains unrun and Model 2 stays frozen.

The [9 December Duke P1 review](../analysis/docs/compound_sources.md#duke-discovery-and-first-reviewed-p1-addition--2026-12-09)
adds one positive to Model 1's development training cohort. Under the local
`experiments/data_acquisition/model1-expansion-2026-12-09/` root,
`duke-reviewed-v2`, `duke-labels-v2`, `duke-comparison-v2` and `duke-acceptance-v1`
retain the source claim, 78/60 cohort, fixed original-fold comparison and raw
development candidate. `duke-source-stress-v1` retains its source/chemistry holdout.
Model 2 and all dated historical releases remain unchanged.

The [9 December Model 1 commercial-reference review](../analysis/docs/compound_sources.md#sukhoverkov-commercial-reference-batch--2026-12-09)
retains 29 exact commercial forms as evidence only. Local source, provisional
labels, matched original-fold comparisons and diagnostics live under
`experiments/data_acquisition/model1-expansion-2026-12-09/` in the
`sukhoverkov-reviewed-v2`, `sukhoverkov-labels-v2`, `sukhoverkov-comparison-v2` and
`sukhoverkov-evaluation-v2` releases. Those 29 commercial forms are not promoted.

The [2 December human-review adoption](../analysis/docs/independent-evidence-review.md)
at `experiments/data_acquisition/2026-12-02-human-review/adopted-v1/` publishes
scoped confirmed subsets and held/excluded ledgers for all 18,274 review claims.
The companion `ecotox-continuous-v8/` source view withholds result 2063905 and
retains 486 numerical rows. Older releases below remain frozen historical views.

The [1 December plant potency release](../analysis/docs/plant-potency.md) at
`experiments/data_acquisition/2026-12-01-evidence-expansion/ecotox-potency-v2/`
retains 2,233 provider endpoint reports with explicit bounds, units and context.
It is separate from percent-response training and adds no strict primary cohort
or model fit. Its 737 native context support checks remain infeasible.

The [1 December ECOTOX identity batch](../analysis/docs/accepted-sprint.md#bounded-recovery-of-provider-chemical-identities)
at `experiments/data_acquisition/2026-12-01-evidence-expansion/ecotox-continuous-identity-v7/`
retains 487 provider observations, including 74 recovered through 22 verified
provider structures in the completed 69-group frame. Source identities, 47 held
groups, overlap and 225 context
support checks remain explicit; no new strict primary cohort or model is claimed.

The [1 December eugenol reconstruction](../analysis/docs/plant-response-modeling.md#eugenol-source-reconstruction--1-december-2026)
at `experiments/data_acquisition/2026-12-01-evidence-expansion/eugenol-evidence-v3/`
retains 18 experimental germination ratios, 36 growth holds and 15 controls.
Its companion task inventory preserves all five source panels and reports
infeasible joint transfer. This is a new reconstruction of historical source
evidence with explicit assumptions, rather than historical-release replay.

The [1 December thymol source audit](../analysis/docs/rat-source-review-2026-11-12.md#thymol-regulatory-lineage-follow-up--1-december-2026)
retains a recovered regulatory PDF and complete eight-row summary review at
`experiments/data_acquisition/2026-12-01-evidence-expansion/thymol-oral-recovery-v1/`.
It clarifies source/species/evidence-tier holds and adds zero strict measurements.

The [1 December tentoxin residue review](../analysis/docs/binding-evidence.md#tentoxin-mapping-checkpoint--1-december-2026)
at `experiments/data_acquisition/2026-12-01-evidence-expansion/binding-residue-review-v1/`
maps seven author-contact residues to deposited constructs and author chains,
with explicit source discrepancies and no new affinity labels or interactions.

The [1 December continuous ECOTOX view](../analysis/docs/accepted-sprint.md#separate-continuous-ecotox-view)
at `experiments/data_acquisition/2026-12-01-evidence-expansion/ecotox-continuous-v2/`
accounts for 73,317 native records and retains 413 continuous provider assertions,
including 78 intermediate responses absent from plant-v5. It is a separate
experimental view with explicit overlap, identity assumptions and context holds.

The [1 December pulegone recovery](../analysis/docs/plant-literature.md#pulegone-potency-recovery-1-december-2026)
is a separate source-reported potency release at
`experiments/data_acquisition/2026-12-01-evidence-expansion/pulegone-potency-v3/`.
It preserves 16 fitted IC50s and two missing cells with verified source-named
R/S structures, and no new dose-response training rows or model fit. The separate
supplement review retains plotted dose curves and a soil-treatment discrepancy.

The [plant response expansion report](../analysis/docs/plant-response-modeling.md)
records the exploratory multi-species benchmarks and matched weed–crop
contrasts in their separate versioned bundles.

The local `experiments/plant-literature-2026-11-22/` directory contains
verified literature search and extraction manifests and the separate
`biochar-evidence-v2` release. Its 212 reviewed root-length observations
come from one publication and four audited structures. The source
review records controls, provenance and quarantined results. See the
[literature review](../analysis/docs/plant-literature.md).

The local `experiments/plant-evidence-monoterpenes-v2/` bundle is a
separate, reviewed measurement release dated 22 November 2026. Its
manifest pins the primary source, identity snapshot, and observation
audit. The paired split manifests record an infeasible publication and
joint holdout in each species. See the [primary table review](../analysis/docs/plant-primary-table-review.md).

The [plant evidence feasibility pass](../analysis/docs/plant-evidence-experiments-2026-11-17.md)
owns the complete-series recovery, context/continuous-response experiments and
diagnostic selection queue under `experiments/plant-evidence-2026-11-17/`
(`experiments-v3`, `validation-queue-v2`, `report-v4`; `experiments-v2` used plant-v3 labels).

The [17 November research follow-up](../analysis/docs/research-followup-2026-11-17.md)
adds a LOTUS occurrence overlay, fixed representation pilots and selection/analogue
screens. Local products are under
`experiments/data_acquisition/2026-11-17-review-followup/pilot-v2/` and `report-v3/`;
the linked report records scope, uncertainty and reproduction commands.

The [17 November accepted-data continuation](../analysis/docs/accepted-sprint-2026-11-17.md)
evaluates expanded toxicity and pooled plant models under the user's acceptance
assumptions. The current release is `plant-v5`, `plant-models-v5`,
`integrated-screen-v5`, `toxicity-v2`, `toxicity-models-v2`, `uncertainty-v2`,
and `results-v5`. It links **49 structures**
that have a catalog hit, an exact LD50, and a plant label; **10** are selected
herbicides and **4** are selected natural products. Plant labels are 733
observations / 211 structures / 76 references, with 207 high and 526 low.
The screen has 2,890 candidates and an 11-member mathematical prediction front.
The original 120-structure count, `plant-v1`, and `results-v2` are retracted.
`plant-v4` scored every percent-of-control value at or below 100 with direction
INC as low unless the comment recorded a decrease. Stimulation is now used only
when the comment documents an increase or stimulation. A comment that only names
percent of control keeps inhibition = 100 − response.
See the [corrected candidate audit](../analysis/docs/candidate-audit-2026-11-17.md).

Inventory inspected **2026-11-02**. Paths below `analysis/outputs/` are local,
ignored and absent from a clone. Dates in folder names are run identifiers;
only manifest timestamps establish actual generation times. Exact inputs/settings,
code/lock versions and output hashes live in the listed manifests. These entries
record provenance and workflow ownership, not a new scientific acceptance review.

For label review the maintained guide explicitly designates
`chembl-review-2026-10-29-final/` and `chembl-researcher-handoff-2026-10-29/`.
The feature-combination checkpoint and local delivery report point to the two
`ablations-*-2026-10-29-final/` bundles. This identifies the intended references;
no earlier bundle is declared obsolete. No activity model is accepted by this index.

## Structural, acquisition and review bundles

Run IDs below are paths relative to `analysis/outputs/`. Reproduction commands and
required flags are in the [screening guide](../analysis/docs/structural-screening.md)
and [diagnostic/review guide](../analysis/docs/diagnostics-review.md); use a fresh
output directory. The local handoff/audit generators are not present in a clone.
Historical discovery, manual curation and exact API responses cannot be inferred
from a generic acquisition command. Inspect each manifest before claiming equivalence.

| Run ID / path | Date in ID | Question / reproduction tool | Input bundle / product | Manifest | Status / supersession | Report / context |
| --- | --- | --- | --- | --- | --- | --- |
| `ablations-fixed-2026-10-29/` | 2026-10-29 | Compare feature profiles / regularization; `analysis/ablations.py` | `analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet` | `manifest.json` | Exploratory earlier export; superseding run unconfirmed | [feature combinations](../analysis/docs/feature_combination_check.md) |
| `ablations-fixed-2026-10-29-final/` | 2026-10-29 | Compare feature profiles / regularization; `analysis/ablations.py` | `analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet` | `manifest.json` | Exploratory; final variants cited by feature checkpoint; superseding run unconfirmed | [feature combinations](../analysis/docs/feature_combination_check.md) |
| `ablations-nested-2026-10-29/` | 2026-10-29 | Compare feature profiles / regularization; `analysis/ablations.py` | `analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet` | `manifest.json` | Exploratory earlier export; superseding run unconfirmed | [feature combinations](../analysis/docs/feature_combination_check.md) |
| `ablations-nested-2026-10-29-final/` | 2026-10-29 | Compare feature profiles / regularization; `analysis/ablations.py` | `analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet` | `manifest.json` | Exploratory; final variants cited by feature checkpoint; superseding run unconfirmed | [feature combinations](../analysis/docs/feature_combination_check.md) |
| `chembl-2026-10-28/` | 2026-10-28 | Bounded plant-assay acquisition; `pipeline/examples/fetch_chembl_assay.py` (per assay); historical discovery bundle needs its recorded selection | `analysis/outputs/chembl-2026-10-28/discovery.json`<br>`analysis/outputs/chembl-2026-10-28/raw/` | `manifest.json` | Frozen raw evidence; not reviewed labels; superseding run unconfirmed | [structural validation](../analysis/docs/structural_validation_check.md) |
| `chembl-pagination-check-2026-10-28/` | 2026-10-28 | Acquisition pagination check; Acquisition diagnostic; no exact command established | Not established in a root manifest; raw pagination diagnostic | None at bundle root | Diagnostic; preserve raw snapshots; superseding run unconfirmed | [structural validation](../analysis/docs/structural_validation_check.md) |
| `chembl-researcher-handoff-2026-10-29/` | 2026-10-29 | Human label adjudication working pack; Local `notes/build_label_research_handoff.py` | `analysis/outputs/chembl-review-2026-10-29-final/label_review_template.csv`<br>`analysis/outputs/chembl-review-2026-10-29-final/candidates.csv`<br>`analysis/outputs/chembl-review-2026-10-29-final/activity_review.csv`<br>`analysis/outputs/chembl-review-2026-10-29-final/manifest.json`<br>`analysis/outputs/chembl-2026-10-28/raw/` | `handoff_manifest.json` | Guide-designated working pack; policy unapproved, labels require review; superseding run unconfirmed | [label review guide](../analysis/docs/label_review_guide.md) |
| `chembl-review-2026-10-29/` | 2026-10-29 | Export frozen measurements and label worksheet; `analysis/review_assays.py` | `analysis/outputs/chembl-2026-10-28/raw/` | `manifest.json` | Earlier review export; supersession not established; superseding run unconfirmed | [label review guide](../analysis/docs/label_review_guide.md) |
| `chembl-review-2026-10-29-final/` | 2026-10-29 | Export frozen measurements and label worksheet; `analysis/review_assays.py` | `analysis/outputs/chembl-2026-10-28/raw/` | `manifest.json` | Guide-designated frozen template; superseding run unconfirmed | [label review guide](../analysis/docs/label_review_guide.md) |
| `chembl-review-2026-10-29-verified/` | 2026-10-29 | Export frozen measurements and label worksheet; `analysis/review_assays.py` | `analysis/outputs/chembl-2026-10-28/raw/` | `manifest.json` | Earlier review export; supersession not established; superseding run unconfirmed | [label review guide](../analysis/docs/label_review_guide.md) |
| `chembl-review-screen-2026-10-29/` | 2026-10-29 | Check unknown-label candidate screening; `analysis/screen.py` | `analysis/outputs/chembl-review-2026-10-29-verified/candidates.csv`<br>`analysis/outputs/chembl-review-2026-10-29-verified/label_review_template.csv` | `manifest.json` | Diagnostic; unknown-label worksheet is not training truth; superseding run unconfirmed | [label review guide](../analysis/docs/label_review_guide.md) |
| `chembl-review-screen-2026-10-29-final/` | 2026-10-29 | Check unknown-label candidate screening; `analysis/screen.py` | `analysis/outputs/chembl-review-2026-10-29-final/candidates.csv`<br>`analysis/outputs/chembl-review-2026-10-29-final/label_review_template.csv` | `manifest.json` | Diagnostic; unknown-label worksheet is not training truth; superseding run unconfirmed | [label review guide](../analysis/docs/label_review_guide.md) |
| `chembl-screen-2026-10-28/` | 2026-10-28 | Exploratory assay candidate screening; `analysis/screen.py` | `analysis/data/compound_traits.parquet`<br>`analysis/outputs/chembl-2026-10-28/candidates.csv` | `manifest.json` | Exploratory; no accepted activity model; superseding run unconfirmed | [structural validation](../analysis/docs/structural_validation_check.md) |
| `chembl-screen-2026-10-28-initial/` | 2026-10-28 | Exploratory assay candidate screening; `analysis/screen.py` | `analysis/data/compound_traits.parquet`<br>`analysis/outputs/chembl-2026-10-28/candidates.csv` | `manifest.json` | Exploratory; no accepted activity model; superseding run unconfirmed | [structural validation](../analysis/docs/structural_validation_check.md) |
| `imputation-audit-2026-10-29/` | 2026-10-29 | Audit missing-feature handling; Local `notes/audit_model_imputation.py` | Inspect `audit.json` and bundle README; no root manifest | None at bundle root | Diagnostic; not a production replacement; superseding run unconfirmed | [findings](../analysis/FINDINGS.md) |
| `stress-2026-10-28/` | 2026-10-28 | Scaffold sensitivity and shuffled labels; `analysis/stress.py` | `analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet` | `manifest.json` | Exploratory diagnostic; superseding run unconfirmed | [structural validation](../analysis/docs/structural_validation_check.md) |
| `structure-2026-10-27/` | 2026-10-27 | Structural selection discrimination; `analysis/screen.py` | `analysis/data/compound_traits.parquet` | `manifest.json` | Baseline / diagnostic; no accepted activity model; superseding run unconfirmed | [findings](../analysis/FINDINGS.md) |
| `structure-2026-10-27-verified/` | 2026-10-27 | Structural selection discrimination; `analysis/screen.py` | `analysis/data/compound_traits.parquet` | `manifest.json` | Baseline / diagnostic; no accepted activity model; superseding run unconfirmed | [findings](../analysis/FINDINGS.md) |
| `structure-2026-10-28-stress-baseline/` | 2026-10-28 | Structural selection discrimination; `analysis/screen.py` | `analysis/data/compound_traits.parquet` | `manifest.json` | Baseline / diagnostic; no accepted activity model; superseding run unconfirmed | [structural validation](../analysis/docs/structural_validation_check.md) |

## Cached presentation and pipeline checkpoints

| Path from root | Date / workflow | Inputs / provenance | Status / reproduction route |
| --- | --- | --- | --- |
| `analysis/data/` | Manifest generated 2026-10-22; evidence presentation | `experiments/data/`; `manifest.json` hashes inputs/code/products | Prepared local products; `analysis/rebuild.py`, then notebook; no superseding bundle established |
| `analysis/outputs/professor_presentation.html` | Presentation export; generation date not established here | Prepared data and notebook; no sibling manifest | Shareable static view; export command in cached guide, dynamic controls require live notebook |
| `analysis/outputs/boxplots.png`, `classifiers.png`, `descriptors.png`, `endpoints.png` | Loose presentation figures; date not established here | No sibling manifest establishing exact inputs | Illustrative exports; do not attribute them to a frozen run without verification |
| `pipeline/.live-smoke/2026-10-15/` | PubChem retrieval/normalization checkpoint | Raw snapshots, `observations.json`, ingestion/normalization observation records, product sidecars | Dated evidence check; [retrieval report](../pipeline/docs/live_retrieval_check.md); not a fixture |
| `pipeline/.live-smoke/candidates-2026-10-15/` | Candidate retrieval inspection | Saved observations and inspection/walkthrough text | Dated evidence check; same retrieval report; no supersession confirmed |
| `pipeline/.live-smoke/chronic-endpoints/` | Point-of-departure check; folder date unspecified | Typed Parquet products and `.metadata.json` dependency hashes | [Point-of-departure report](../pipeline/docs/point_of_departure_check.md); see offline EPA example for a fresh output, not an overwrite |

See [data conventions](data.md) for obtaining inputs and future run naming.
Keep old manifests and CSV/Parquet exports intact. Hash agreement establishes
file integrity; it does not establish scientific validity or automatic supersession.

## Professor follow-up — 2026-11-04

`analysis/outputs/professor-followup-2026-11-04-final/` is a new exploratory
matched-cohort checkpoint, generated by `analysis/professor_followup.py` from
`structure-2026-10-28-stress-baseline/structural_features.parquet`. Its manifest
hashes exact inputs, code, locks and five CSV products. It adds halogen ablations,
held-out attribution and raw Morgan logistic/forest comparisons without replacing
older bundles. See [findings](../analysis/FINDINGS.md#halogen-attribution-and-raw-fingerprint-classifiers--2026-11-04).

`analysis/outputs/dietary-review-2026-11-04-final/` records a **40-candidate
identity/review pilot**, not a model result. `dietary_candidates.py` consumes the
tracked seed TSV, `dietary-pubchem-2026-11-04/` snapshots and the existing structural
feature bundle. The manifest hashes four products and all inputs. There are three
holds, one existing-selection identity overlap (L-proline), and no accepted
high-dose-safety or plant-inactivity labels. Preserve the raw responses and save
human decisions in a new versioned working copy.

## Automated dietary review — 2026-11-04

`analysis/outputs/dietary-triage-sources-2026-11-04/` preserves 95 public request
snapshots (full bodies/statuses/URLs/times, including one 404). Its derived
`analysis/outputs/dietary-triage-2026-11-04-final/` bundle is generated by
`analysis/triage_dietary.py` from the frozen dietary `review.csv`, these snapshots
and the tracked `dietary-triage-v1` policy. It contains triage, extracted evidence,
text flags, curated leads, a computed README and hash manifest. This is preliminary
research prioritization (12 provisional, 26 review, 2 presumed-negative exclusions),
not accepted safety/plant labels or a validated classifier. See the
[workflow contract](../analysis/docs/dietary-triage.md) and
[findings](../analysis/FINDINGS.md#preliminary-automated-dietary-review--2026-11-04).

## Deeper review connection audit — 2026-11-05

`analysis/outputs/deeper-review-connection-2026-11-05/` is a read-only evidence/
lineage/support audit of the local 16-file `notes/compound_review_deeper_2026-10-29/`
package. It retains file/study inventories, identity overlaps, hypothetical split
support, broken-link inventory, audit counts, standalone audit code and hashes.
This is not a new assay acquisition or approved labeling/model run. See the
[integration assessment](../analysis/docs/deeper-assay-review.md) for the connection
to dietary triage and the remaining source, label and diversity requirements.

## Verification release audit — 2026-11-05

`analysis/outputs/verification-release-audit-2026-11-05-final/` is an offline audit
of the 16-file `notes/compound_verification_release_2026-11-05/` input. It retains
external reference checks, effective conditional scenarios, priority queue,
identity holds, model-readiness guards, an explicitly hypothetical isomer drawing,
11 new lead identities, five usable new fingerprints and complete hashes/versions.
It approves no labels and fits no models. The corresponding
`analysis/outputs/verification-release-sources-2026-11-05/` preserves 28 public
request snapshots (including six unresolved name-query 404s), URLs/timestamps,
response bodies, acquisition script and hashes. The earlier prototype output
without `-final` is superseded. See the [assessment and reproduction commands](../analysis/docs/verification-release.md).

## 200-compound dietary comparator audit — 2026-11-05

`analysis/outputs/food-comparator-200-audit-2026-11-05/` preserves an executed
offline identity/overlap audit of the user-reported verified-benign 200-row TSV,
with row-level checks, 200 fingerprints, formula eligibility, audit code and
input/code/output hashes. No biological labels were assigned or models fitted.
The source TSV, older working reviews and model results were preserved.
See the [scope and reproduction instructions](../analysis/docs/compound_sources.md#expanded-user-verified-dietary-list--2026-11-05).

## Weekly pilots — 10 November 2026

The [workflow contract](../analysis/docs/weekly-pilots.md) and
[dated findings](../analysis/FINDINGS.md#weekly-two-track-pilots--2026-11-10)
explain policies, counts and remaining scientific review. All paths below are
local/ignored; new versions were written without replacing earlier frozen runs.

| Run ID under `analysis/outputs/` | Products / status |
| --- | --- |
| `weekly-toxicity-2026-11-10` | EPA inventory, every-row eligibility audit, rat oral exact medians/censored bounds, pooled tertiles and figures; selection-conditioned pilot |
| `weekly-models-2026-11-10` | Matched 171-compound scaffold reports with F1, coefficient metadata, 2,048-bit OOB importance; selection diagnostics only |
| `weekly-literature-sources-2026-11-10` | 15 PubChem identities and four publisher page responses with access statuses and immutable acquisition manifest |
| `weekly-literature-pdfs-2026-11-10` | Two primary PDFs, rendered Table 2 pages, text copies and source/hash manifest |
| `weekly-literature-acquisition-input-2026-11-10` | Exact earlier acquisition resource, independently matched to its original SHA256; later annotations have a new resource version |
| `weekly-literature-2026-11-10-reviewed` | 15 provisional structures, four cited source packets, descriptor points/medians/IQRs versus 58 selected herbicides; labels remain unknown |
| `weekly-ecotox-2026-11-10` | Full chemical inventory, archive members and 100 raw evidence samples; core source relations verified, no measurement normalization |
| `weekly-research-2026-11-10-final` | Standalone walkthrough, F1 figure, fold weight summary, literature/LD50 and candidate ECOTOX overlaps; seven upstream bundles verified |

The official ZIP and acquisition manifest are under
`experiments/data/raw/ecotox/2026-09-15/`. Its SHA256 is
`6aba4def7d6e405e8f9f44173e4fe132013f3657bb4b5491f1fcc660fd1454b1`;
the HTTP byte count and all member CRCs passed. No CompTox credentials were
needed for bulk acquisition or offline preflight. The full ECOTOX ingestion plan
remains broader than this inventory prototype. No accepted activity model or
natural tested-negative cohort is established by these outputs.

## Evidence expansion — 11 November 2026

See the [dated checkpoint](../analysis/FINDINGS.md#evidence-and-comparable-toxicity-expansion--2026-11-11)
and [workflow contract](../analysis/docs/weekly-pilots.md). Paths remain local and
ignored; earlier bundles are preserved unchanged.

| Run ID under `analysis/outputs/` | Products / limits |
| --- | --- |
| `expansion-cohort-2026-11-11` | Frozen 104 source IDs, nine literature priorities, candidate-only source identity worksheet and manifest |
| `expansion-ecotox-2026-11-11-context-verified` | All selected tests/results; typed native/slot tables, dictionaries, admission reasons, source coverage and atomic completed manifest; canonical identity pending |
| `expansion-sources-2026-11-11` | Recovered original 1998 PDF and rendered source-table/figure review intermediates |
| `expansion-primary-2026-11-11-final` | Fifteen source retrieval records with frozen resource, preserved bytes, HTTP/access statuses and hashes |
| `expansion-review-2026-11-11-verified` | Fifteen compound packets, 81 study/condition observations, 32 approval worksheet rows, policy readiness, unknown seven-column labels and preserved identity hold |
| `expansion-toxicity-2026-11-11-final` | Ranked overlap queue, four sensitivity scenarios, 25 censored-observation bin sets, missingness and aquatic exposure strata; no inferred duplicate collapse |
| `expansion-walkthrough-2026-11-11-verified` | Standalone verified HTML, three figures and links to proposal/evidence worksheets; five upstream manifests checked, no models fitted |

The initial ECOTOX expansion bundle records the earlier draft context policy;
use the explicitly `context-verified` bundle above. Source dictionary/record
inspection corrected Daphnia immobilization to ITX/IMBL before the final checkpoint.
None of these bundles approves biological labels or canonical ECOTOX identities.

## Human-reviewed adoption and cohort models — 2026-11-11

See the [adoption/modeling contract](../analysis/docs/human-review.md) and
[dated findings](../analysis/FINDINGS.md#human-review-adoption-and-new-cohort-models--2026-11-11).
Local ignored products:

| Bundle under `analysis/outputs/` | Contents |
|---|---|
| `human-review-adopted-2026-11-11-final/` | Human declaration and source-workbook hash; 19 natural-origin labels; 80 activity decisions in four separate policies; original/adopted ledgers; 119 second-pass condition observations; activity support/empty predictions; preserved identity hold; 30-compound contrast features |
| `reviewed-cohort-models-2026-11-11-final/` | Eight matched five-fold cohort classifiers, out-of-fold predictions, raw-formula coefficients, held-out permutation and 2,048-bit OOB diagnostics; target is 19 natural-occurrence versus 11 commercial-herbicide comparator membership |
| `human-reviewed-progress-2026-11-11-complete/` | `walkthrough.html`, verified model metrics, biological group counts, descriptor summaries/figures and historical LD50 values with updated reviewed-group annotations |

The source workbook is
`expansion-review-2026-11-11-verified/compound_evidence_second_pass_2026-11-11.xlsx`.
No source workbook or frozen prior result was overwritten. Activity-specific
classifiers remain unsupported by within-policy scaffold/class diversity; new
cohort models do not predict biological activity, safety or origin as a universal
property. The presentation notebook and HTML remain local under ignored `notes/`.

## Identity-approved ECOTOX comparisons — 2026-11-11

See [identity approval and context-comparison contracts](../analysis/docs/human-review.md#explicit-ecotox-identity-approval)
and [dated findings](../analysis/FINDINGS.md#explicit-ecotox-identity-approval-and-comparisons--2026-11-11).

| Local bundle under `analysis/outputs/` | Contents |
|---|---|
| `ecotox-identities-approved-2026-11-11/` | Snapshot-bound user approval declaration, 104 approved mapping pairs, original-status ledger, preserved cohort |
| `ecotox-selected-approved-2026-11-11/` | Reimported 79,171 native results / 79,302 slots with approved canonical IDs; unchanged scientific source fields and policies |
| `ecotox-approved-reconciliation-2026-11-11/` | Refreshed canonical admission and overlap status; unchanged rat baseline; no duplicate decisions |
| `ecotox-approved-comparison-2026-11-11-verified/` | `walkthrough.html`, 41 core-policy ecological observations, compound/context summaries, exposure/documentation sensitivities, source row accounting, 16-record rat LD50 review queue and figures |

The core duration fields are observation times, distinct from exposure duration.
The reported exposure/control subset contains zero trout and one Daphnia record.
Ecological concentrations remain separate from rat oral LD50; identity approval
supplies no new activity labels, same-study adjudications or universal safety claim.
The local presentation notebook and HTML remain ignored and uncommitted.

All 104 source mappings are approved, but only 103 have result records.
Acacetin (`ECOTOX:chemical:480444` / `PUBCHEM:5280442`) has zero results in the
frozen snapshot and remains an assessed zero in source coverage. The reconciliation
manifest’s `approved_ecotox_identities` counts observed canonical IDs (103), not
the full approved crosswalk (104). Zero coverage supplies no safety/activity label.

## Local experimental expansion — 2026-11-12

The [experimental checkpoint](../analysis/docs/experimental-expansion-2026-11-12.md)
records permissive AI proposals and intentionally heterogeneous assay pooling.
These results are separate from the 2026-11-11 human-reviewed datasets.

| Local bundle under `analysis/outputs/` | Contents |
|---|---|
| `experimental-heterogeneous-activity-2026-11-12/` | 73-structure pooled sensitivity; four PCA activity models, support statuses and held-out predictions |
| `experimental-heterogeneous-diagnostics-2026-11-12/` | Eight fixed profiles; formula coefficients; held-out and tree-specific OOB permutations |
| `experimental-heterogeneous-controls-2026-11-12/` | Twenty shuffled-label repeats per PCA representation and fold/scaffold stress statuses |
| `experimental-publication-transfer-2026-11-12-final/` | Three publication holdouts; raw formula/Morgan logistic and forest; scaffold-purged comparison, baselines and actual split membership |
| `experimental-ecotox-decisions-2026-11-12/` | Rebuilt 41 aquatic observations with explicit duplicate-decision scenarios; no new real decisions or rat admissions |
| `experimental-research-checkpoint-2026-11-12/` | Offline walkthrough, figures, compact metrics/weights/null controls and verified summary manifest |

Ignored `experiments/bioherbicide-expansion-2026-11-12/` holds source snapshots,
the 16-study screen, 304 provisional plant and 59 other endpoint observations,
policy assumptions, source-specific proposals, identity gaps, no-fit support runs
and reproducible local scripts. Use `pooled-v2-corrected-doi/` inputs; the initial
mistyped-DOI draft is retained as superseded. The pool passes computational gates
but fails publication transfer; it is not an accepted activity or safety model.

### Aquatic context overlay sensitivity — 2026-11-12

See the [overlay contract](../analysis/docs/human-review.md#source-linked-aquatic-context-overlays)
and [dated findings](../analysis/FINDINGS.md#source-linked-aquatic-context-sensitivity--2026-11-12).

| Local bundle under `analysis/outputs/` | Contents |
|---|---|
| `aquatic-context-reviewed-2026-11-12/` | Frozen original observations, eight audited provisional pH proposals, zero adopted fields, original/source-adjudicated summaries and coverage |
| `aquatic-context-experimental-2026-11-12/` | Same source observations; eight explicitly provisional initial-pH enrichments from a primary-authored abstract; field-level provenance and uncertainty preserved |

Both retain 28 trout/13 Daphnia records and zero trout/one Daphnia in the reported-
context subset. All original row fields and the frozen comparison's hashes were
verified unchanged. No source-context assumption supplies a new rat admission or
safety claim. `experiments/aquatic-context-2026-11-12/` contains the source registry,
NCBI XML snapshot, acquisition logs, original-value-bound proposals, executed
verification and exact run source; all remain ignored.

### Experimental structural binding pilot — 2026-11-12

See [contract and checkpoint](../analysis/docs/binding-evidence.md) and
[dated findings](../analysis/FINDINGS.md#natural-product-structural-binding-pilot--2026-11-12).

`analysis/outputs/binding-structural-pilot-2026-11-12-final/` contains two audited
experimental-complex records, three protein entity/sequence records, parent versus
bound-form identities, source/host distinction, DOI/revision/resolution metadata
and hashed provenance. `experiments/binding-pilot-2026-11-12/` contains bounded
public snapshots, the declared source resource, 15 manually transcribed author
contacts, two quantities with separate roles, an executed wrong-cofactor rejection,
a rendered chemical-form comparison and limitations. Both directories are ignored.

The pilot keeps tentoxin's exact bound form distinct from cornexistin's bound
diacid; it does not substitute a cofactor, infer affinities, map weed orthologs or
train a binding model. The preliminary non-final catalog remains preserved.

### Experimental compatible-assay expansion — 2026-11-12

See the [focused checkpoint](../analysis/docs/experimental-expansion-2026-11-12.md#compatible-flavonoid-series-expansion).
The ignored local `experiments/compatible-assays-2026-11-12/transcription-v1/`
holds 324 observations for 27 compounds across two species, three doses and two
endpoints. `analysis-v2/` contains provisional structures, two unsupported
100 µM root-growth preflights, six parent/O-methylated pairs across 36 conditions,
descriptors, SVG/PNG figures and hashed manifests. `verification.json` records
source-cell, policy, constitutional-identity and 136 hash checks. The incomplete
`analysis-v1/` is superseded. These are experimental evidence and descriptive
results, with no new fitted model, reviewed labels or safety conclusion.

### Fixed transfer to the new root-growth paper — 2026-11-12

`analysis/outputs/experimental-flavonoid-transfer-2026-11-12/` contains a separate
four-publication fixed-model diagnostic; see the [checkpoint](../analysis/docs/experimental-expansion-2026-11-12.md#fixed-transfer-to-the-recovered-root-growth-series).
The primary new-paper test trains exclusively on the unchanged earlier 73
compounds and evaluates 20 new radish root-growth compounds. All three profiles
miss both high responses. Scaffold-purged sensitivities expose low precision and
unstable predictions. Concrete protocol, extended inputs and verification are in
`experiments/compatible-assays-2026-11-12/`; 24 reports, 558 predictions and 94
hashes verify. Assay targets remain incompatible; this is exploratory transfer,
without a selected model or safety inference.

### Experimental rat-source review — 2026-11-12

See the [source-review checkpoint](../analysis/docs/rat-source-review-2026-11-12.md).
`experiments/rat-source-review-2026-11-12/` contains cached primary PDF, rendered
pages, 14 material/sex table cells, two provisional acid-case eligibility records,
a conversion-discrepancy audit and separate mixed-basis arithmetic sensitivities.
`analysis/outputs/rat-source-reconciliation-2026-11-12/` adopts four experimental
`different_observation` decisions without changing historical LD50 admissions.
The source review flags two other ester conversions without correcting reported
values. Internal verification covers the source/decision/scenario products and
45 hashes. These ignored local bundles preserve dose basis, native contradictions
and AI review status; no harmonized new natural-product comparison is established.

### Pre-integration preservation

The [local preservation inventory](data.md#local-experimental-preservation--2026-11-12)
records the verified research archive and historical-code Git bundle created
before local main integration. It preserves current experimental files and their
hash-linked dependencies, including unfinished work, without promoting their
scientific status. One superseded preliminary transfer run retains an unresolved
historical script hash; canonical final runs remain separately identified.

## Separate experimental and external-model evidence — 2026-11-12

The [first A/B checkpoint](../analysis/docs/modeled-evidence-2026-11-12.md)
records a source-first provisional release and fixed separate evaluations.

| Local bundle | Contents |
|---|---|
| `analysis/outputs/separate-evidence-2026-11-12-v2/` | Separate A/B observations/targets: 4,234 experimental and 43,128 CATMoS full structures; source/identity/lineage/exclusion audits and code/lock snapshots |
| `experiments/external-evidence-2026-11-12-run1/dietary-test-v1/` | 40 dietary identity attempts; 38 stored TEST successes, two review cases; raw response/code preservation |
| `analysis/outputs/separate-evidence-models-2026-11-12-v3/` | Five scaffold/connectivity outer folds per pathway; baselines, regression/classification, weights, OOB stability, figures and C decision |
| `analysis/outputs/separate-evidence-comparison-2026-11-12-v3/` | Offline `walkthrough.html`, TEST union of 173 full structures, cohort/group descriptions, duplicate audit and paired training-lineage/similarity |

The work root also retains downloaded source packages, a held 13,680-row author
aggregation, API/platform access logs, source-specific normalization review,
independent verification and source backlog. Almost all paired A/B structures
carry teacher-training tags; agreement is not independent validation. Archive
CATMoS scale interpretation is provisional and must not be reused for fresh CLI
exports. C is deferred. No historical rat labels, human approvals, source exports
or previous manifests changed. All scientific data remain ignored/local.

The follow-up `analysis/outputs/separate-evidence-multiclass-oob-2026-11-12-v1/`
adds **same-three-class** forest OOB macro-F1 permutation diagnostics with ten
repeats and class-probability/vote records. It does not replace the frozen outer
splits or binary OOB sensitivity. The gitignored local experimental Marimo
notebook at `notes/notebooks/evidence_experiments.py` begins with Track 1/2
compound/group counts, then explores F1, logistic coefficients, forest importance
and publication-transfer failure. See the checkpoint for its scientific scope.
# Data-first evidence sprint, 17 November 2026

The [source-yield checkpoint](../analysis/docs/data-sprint-2026-11-17.md) records
exact natural-catalog overlays for frozen A/B, bounded NPASS/ToxValDB eligibility
audits, non-algal ECOTOX plant leads and the distinct occurrence/plant/LD50 overlap
tiers. COCONUT matches 1,478/4,234 A structures; 445 candidate new exact-value
ToxValDB structures retain form/lineage holds. Zero new labels are admitted.

## Context-specific screening support, 27 November 2026

`experiments/screening-panel-2026-11-27/panel-v2/` contains the versioned protocol,
observation audit, matched contrasts, per-arm response support, frozen diagnostic
memberships and hash manifest. The [panel contract](../analysis/docs/screening-panel.md)
records the run: six matched observations, three compound contrasts, one joint
study–chemistry component and insufficient independent validation support. All
candidates remain held. This reuses reviewed evidence and adds no measurements.

The companion `experiments/screening-panel-2026-11-27/cards-v1/` contains three
held research cards with plant provenance, separate endpoint records, unknowns
and explicit follow-up requirements. The reviewed aquatic ledger is hashed;
its primary snapshots are not reopened by the card exporter. There are zero
nominations and zero qualified prediction-only hypotheses.

## Screening oral-evidence linkage, 28 November 2026

`experiments/screening-panel-2026-11-28/cards-oral-v1/` exports three held cards,
now including two source-cell-verified ICE oral records. Thymol's 980 mg/kg and
carvacrol's 810 mg/kg entries remain provider-reported, with unresolved original
study lineage. See the [adapter contract](../analysis/docs/screening-panel.md#link-frozen-rat-oral-records).
The manifest binds the consumed legacy products, workbook, plant panel and code;
no frozen scientific release is modified and no candidate advances.

## Continuous oral fingerprint comparison, 28 November 2026

`experiments/screening-panel-2026-11-28/oral-fingerprint-v2/` records common-case
continuous predictions on 4,234 frozen-A targets, pooled/fold metrics, conditional
paired chemical-group intervals, ridge weights and per-fold support. The fixed
Morgan ridge reaches MAE 0.5960 log10(mg/kg); superiority to the stored forest is
not established by its paired interval. The [contract and limits](../analysis/docs/screening-panel.md#compare-continuous-oral-representations)
explain shared labels, large chemical components and absent study validation.
No prior benchmark or source release is overwritten.

## Oral agreement diagnostic, 28 November 2026

`experiments/screening-panel-2026-11-28/oral-agreement-v2/` retains all 4,234
common-case predictions, derived-bin confusion matrices, selective coverage,
all-case hazard recall, a fixed 12-form review comparison and descriptive error
dependence. The [contract](../analysis/docs/screening-panel.md#diagnose-oral-agreement-at-a-fixed-review-budget)
records the missed-hazard and coverage tradeoffs. No fitting, threshold tuning,
independent validation or candidate advancement occurs.

## Oral original-study lineage audit, 28 November 2026

`experiments/screening-panel-2026-11-28/oral-lineage-v2/` contains verified native
source-cell metadata, per-compound lineage support, provider-label counts and a
five-compound source-review queue. There are 5,935 source cells and eight provider
reference labels; the independent-study count remains unknown. The
[contract](../analysis/docs/screening-panel.md#audit-original-study-lineage-before-a-study-holdout)
explains why no study split or target correction is produced.

## 2 December 2026 — Allelochemical classification preflight and evidence refinement

[Workflow and exact commands](../analysis/docs/allelochemical-classification.md).
The local ignored release is
`experiments/data_acquisition/allelochemical-classification-2026-12-02/`, with
`report-v2/report.md`, `report-v2/final_summary.csv`, `report-v2/blockers.csv` and hashed
policy/evidence, inventory, feasibility and development-only partition bundles.
The source-recovery batch and exact-passage review remain separately versioned.

The final inventory has 4,258 records and 763 exact keys, including two
secondary-only P1 positives in one protected source group, five P3 routes and
200 N2 membership routes. Ready negatives and untouched qualification groups are
absent. Model fitting, calibration, thresholds and qualification are `NOT_RUN`;
no model improvement or 5% FOR claim is established. Statistical planning requires
234 independent negative predictions for the initial assumed 2% FOR / 80% power
scenario (about 780 evaluation groups at assumed 30% coverage). Three figures
show available support and planning; unsupported performance plots are explicitly
listed. Earlier research releases remain unchanged, and no remote push was made.

## 2 December 2026 — Reviewed-evidence reconciliation, current classification targets

The [reconciled classification workflow](../analysis/docs/allelochemical-classification.md#reviewed-evidence-reconciliation-policy-v2)
replaces the initial preflight inventory as the current source of classification
counts. Local products under
`experiments/data_acquisition/allelochemical-classification-2026-12-02/` are
`review-reconciliation-v4/`, `reconciled-labels-v1/`,
`reconciled-feasibility-v1/` and `reconciled-splits-v1/`.

The evidence supports 47 P1, 12 P2, nine P3, 60 N1, 200 N2 and eight N3 exact
structures, with overlap. Strict task targets are 53 positives/60 negatives and
53 positives/193 negatives. A 324-cell primary-source comparison resolves 586
mirrored source-availability holds; the effective scope ledger retains 6,491
reasoned holds and 15 exclusions. Per-review resolutions, exact source locators,
compound eligibility, repository-only ascertainment and native quantities remain
in auditable CSV/JSON products. Two mirrored entries remain held for a published
10.3-seed mean against a stated 10 seeds per dish. No source value is altered.

The shared-source/chemistry registry has only three positive-bearing components
for either task, and no untouched qualification population is declared. No new
model-performance or qualification claim follows from this evidence admission.

## 2 December 2026 — Reconciled allelochemical model development

[Method, commands and interpretation](../analysis/docs/allelochemical-model-development.md).
Local outputs are under
`experiments/data_acquisition/allelochemical-classification-2026-12-02/model-development-v2/`:
`validation/`, `primary-joint/`, `chemistry/`, `sensitivity/`, and `report/report.md`.
The report retains all fixed-profile results, nested selections and uncertainty,
calibration/applicability, risk–coverage rules, source-transfer and policy stress,
16 figures, research candidate artifacts and a development evidence-review queue.

The shared secondary references are distinguished from original experiments by
provenance, giving 22 positive-bearing primary-joint components while retaining
the old three-component stress design. Development candidates are combined
logistic regression for commercial comparators and Tanimoto k=10 for natural
comparators. Nested selection screens 44.2% / 64.6% of task compounds negative,
with observed FOR 2.0% / 3.8%; descriptive upper bounds remain 9.1% / 7.3%.
Those values do not establish independent 5% FOR qualification. All current cases
are development evidence; no qualification attempt was run or consumed.

## 2 December 2026 — Tier A/B model additions

[Reconciliation rules, commands and results](../analysis/docs/allelochemical-tier-ab-additions.md).
The local release is
`experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4/`,
with `report/report.md`, per-task research artifacts in `primary-joint/`, an
exact-key dossier audit in `reconciliation/`, updated `labels/` and `validation/`,
and `membership-comparison/` on shared unchanged evaluation cases.

Twenty-four new positives and 14 reinforced positives enter the evidence ledger;
37 identity-limited dossiers retain specific holds. All 77 dossiers and 682 source
claims are accounted for. The two current cohorts contain 77/60 and 77/189
positive/negative structures. Nested screening covers 34.3% and 64.3%, with
observed FOR 4.3% and 11.1%; descriptive upper bounds are 12.8% and 15.9%.
Neither task has an independent 5% FOR qualification. The report includes all
fixed-profile and nested results, source/policy stress, 16 figures, matched
training-membership comparisons and retained failures. Prior labels, models,
source holds and dataset snapshots remain unchanged. No remote push was made.

## Experimental quantitative toxicity expansion — 9 December 2026

The December 10 audit found tested-form mismatches in the oral evidence and
one new training target supported solely by manufacturing-product observations.
See the [source trace and implications](repository-review-2026-12-10.md).

The [toxicity expansion record](../analysis/docs/toxicity-expansion-progress.md)
and [source inventory](../analysis/resources/toxicity_expansion_sources.json)
cover all attempted acquisition sources, exact/censored/held evidence, frozen
evaluation protection and mixed performance outcomes. The local bundle is
`experiments/data_acquisition/toxicity-expansion-2026-12-09/`: final mammalian
cohorts/results are in `mammalian-final-v1/` and `mammalian-final-models-v1/`;
aquatic evidence/results are in `aquatic-v2/` and `aquatic-models-v2/`.
`final-verification.json` records input/product checks and frozen-label/identity
verification. These are experimental additions; historical accepted models and
result manifests remain unchanged. Raw inputs and generated results are ignored
and require the local source bundle for reproduction.

## Formula inputs across current and legacy toxicity models — 10 December 2026

The [formula/PyCaret benchmark](../analysis/docs/toxicity-formula-pycaret.md) tests the classifier's exact 27 formula
features on all 15 historically fitted toxicity targets (22 current/legacy
cohort versions). It reuses the classifier environment, protects original test
cases and saves 1,122 successful fits with no failures. Matched forests improve
MAE for six current mammalian regressions but worsen nominal Daphnia joint-fold
MAE; classifier macro F1 improves for four targets and declines for four.
Original and expanded cohorts, all fixed profiles and explicit unfitted cases
are retained in the local release. Formula inputs cannot distinguish isomers;
profile rankings are descriptive and no accepted model is replaced.
