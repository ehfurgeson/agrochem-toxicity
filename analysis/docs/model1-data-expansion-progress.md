# Model 1 data expansion progress

Updated: 2026-12-09. **Acquisition resumed under the source-based sniff test.**
Branch: `research/model1-dataset-expansion`, isolated at
`/Users/ehfurgeson/Documents/GitHub/agrochem-toxicity-model1` after concurrent
work switched the shared checkout to the toxicity branch. PPIS is preserved on
this research branch as `ad5380e`; the shared checkout's original `9551816` is
left intact. No history was rewritten and no commits were pushed. The ignored
research bundles are linked to their existing locations; main analysis/pipeline
lockfiles are unchanged. The optional PyCaret benchmark has its own separate lock.
Detailed provenance and source limitations live in [compound sources](compound_sources.md).

## Formula-only follow-up and linear SVM interpretation — 9 December 2026

The user-requested formula-only sweep is complete: **ten models, 50 fits, 27
fixed formula columns and 1,350 added predictions** on the same 135 scored keys.
The [updated benchmark guide](pycaret-model1.md) and three-series chart in
`model1-pycaret-2026-12-09/report-formula-v1/` compare **30 conditions**. Earlier
20-condition predictions and all accepted labels remain unchanged. The new
`formula-models-v1/` records all settings, support and fold/pooled metrics.

Formula-only improves macro F1 over combined features in six of nine learned
families. Formula linear SVM has **macro F1 0.954227**, recall **0.987013**, precision
**0.938272**, AUROC **0.942454** and Brier **0.066310**. It makes one false negative /
five false positives, versus two / four for combined XGBoost (macro F1 0.954453).
Both have six errors and 95.56% accuracy; their F1 difference is only 0.00023.
The SVM's descriptive FOR upper bound is 8.49%, still above 5%. Combined XGBoost
retains higher ranking AUROC. Formula is not universally better: extra trees,
XGBoost and LightGBM have higher F1 with combined features.

`linear-svm-diagnostics-v1/` reproduces both SVM representations' probabilities
exactly. Across 15 dependent inner fits, combined raw-margin median training /
protected-validation F1 is **1.000 / 0.843**, versus **0.917 / 0.902** for formula.
Median active dimensions are 1,728 versus 23 for a median 449 training compounds.
Rare scaled bits and fixed C=1 are plausible contributors; no controlled scaling,
filter or regularization search establishes a unique cause. All fits converge.
Calibration also changes the fixed-threshold results, as the guide records.

Among 469 comparators / 260 positives with finite formula values, C/H/O-only
prevalence is 3.4% / 80.4%, and chlorine prevalence 51.2% / 0.38%. Four comparator
and one positive formula vectors require training-only imputation. Formula SVM
weights for hydrogen count, distinct-element count and chlorine count have
consistent signs in all 15 dependent fits. These are interpretable collection
membership patterns, with correlated-feature and source-composition limitations,
not causal herbicide design rules. Per-case margin contributions reconstruct
exactly; the calibrated ensemble probability remains nonlinear in those margins.
The pinned local diagnostic driver is `diagnose_linear_formula.py`.

All prior overlapping formula predictions reproduce exactly, including the full
logistic formula reference. Chart metrics are independently recomputed from all
30 conditions' saved predictions before plotting. **Eight isolated PyCaret tests
and analysis Ruff pass.** Main analysis/pipeline code and all dependency locks are
unchanged. Product/input hashes are verified. No model is promoted and Model 2
is unchanged. The initial benchmark and acquisition queue below are preserved.

## PyCaret feature and model experiments — initial sweep, 9 December 2026

The user's requested [two-stage PyCaret experiment](pycaret-model1.md) is complete:
six feature representations first, then ten model families under both
training-selected and current combined features. The unchanged accepted cohort
has 262 positives / 634 comparators, with 734 feature-supported structures. Every
condition retains the same 137 original cases/folds and scores the same 135 keys.
Protected inner folds choose features; held-out outcomes do not choose features,
hyperparameters or thresholds. No labels, admission decisions or Model 2 change.

Formula-only balanced logistic has macro F1 **0.922840**, versus **0.822134** for
the current combined logistic reference. Inner selection chooses formula in four
outer folds and combined in one. Among the 20 model/feature conditions, combined
XGBoost has the highest observed macro F1 **0.954453**, AUROC **0.960815**, recall
**0.974026**, precision **0.949367** and Brier **0.044337**. It makes two false
negatives / four false positives. Training-selected random forest has macro F1
0.946734. Combined RBF SVM has the highest AUROC, 0.989476, with recall 0.896104.

XGBoost's observed FOR is **2/56 = 3.57%**, descriptive upper bound **10.82%**,
still exceeding the 5% upper-bound target. A 500-draw paired bootstrap across 54
protected evaluation groups gives its macro-F1 change versus combined logistic
an interval [−0.0164, 0.1840]. This conditions on fixed predictions and omits
refitting/model selection uncertainty. Source composition remains a major limit,
including the strong halogen imbalance. No experimental model is promoted; the
accepted raw candidate below remains unchanged.

Local outputs under `experiments/data_acquisition/model1-pycaret-2026-12-09/` are
`export-v1`, `features-v1`, `models-v1`, `interpret-v1` and `report-v2`. They retain
explicit inner/outer memberships, all feature/model predictions, fit support,
coefficients, tree-specific OOB permutations, comparison figures and conditional
intervals. OOB is a separate descriptive check, not protected validation or a
formal significance test. All products/consumed input hashes match; all 20
conditions score exactly the same 135 unique original keys. The current logistic
reference reproduces classifications/AUROC exactly, with maximum probability
difference 8.66e-8 across the isolated dependency versions.

**740 main analysis tests, seven isolated PyCaret integration tests and Ruff pass.**
The isolated Python 3.11 / PyCaret 3.3.2 environment leaves both main lockfiles
unchanged. Reproduction commands, all model metrics, fixed settings and material
limits live in the [benchmark guide](pycaret-model1.md). Source acquisition's
remaining queue below is preserved.

## ChEMBL source-membership successor — current Model 1

The previously failing ChEMBL endpoints recovered. Complete bundles for
`CHEMBL4235789` and `CHEMBL4235790` contain two activities each. With the 20 cached
assays, the successor reviews **22 complete assays, 201 unique activities, 183
source molecule IDs and 20 publications**, under ChEMBL_37. Earlier access failures
and strict holds remain historical artifacts; no accessible export is currently
needed from the user for those two assays.

**23 S1 claims across five publications are accepted and mapped**, adding 23
positive identities: four fungal ophiobolins, one Ligularia eremophilane, five
Chenopodium apocarotenoids, two named lariciresinol natural-product prototypes,
and eleven podolactones explicitly designated allelochemicals. The
[source review](compound_sources.md#chembl-source-membership-successor--2026-12-09)
records DOI citations, membership scope, explicit/inferred status and qualifiers.
The podolactone collection includes natural and synthetic members; its explicit
designation suffices without falsely asserting all are natural. Synthesized
lariciresinol test materials and optional provider context remain explicit.

Low, negative or missing assay values do not filter qualifying memberships. Both
podolactone assays attach to one claim per publication/molecule, avoiding duplicate
training examples. Source molecule IDs suffice as names when native names are
absent. All 201 native activity contexts are retained, including controls and
experimental series without a new membership assignment. The two recovered
assays contain a synthetic antibacterial analogue and glyphosate; an assay name
alone does not make those allelochemicals. Source values remain unnormalized.

The cumulative cohort is **262 positives / 634 commercial comparators**, **896**
full keys, 864 connectivity groups and 309 ring scaffolds. All **734**
feature-supported structures are fitted. **162** known identities retain feature
abstention (155 multicomponent and seven unsupported inorganic/noncarbon forms).
The preceding 46 unresolved membership claims remain accepted separately; no new
ChEMBL claim is unresolved. All **6,647** previous evidence records remain unchanged,
followed by 23 S1 claims, giving **6,670** records. Model 2 targets are unchanged.
Policy v5 is inherited from the PPIS base; no feature or label policy changes.

Current local outputs under
`experiments/data_acquisition/model1-expansion-2026-12-09/`:

- `chembl-sniff-v1/`: cumulative evidence/labels, 23-row membership audit,
  201 native activity contexts in the summary, and the raw refit with all 734
  training keys and 162 feature-abstention keys.
- `chembl-sniff-comparison-v1/`: same original 137 cases/folds, 135 scored,
  preceding PPIS versus expanded membership, fixed `lr-combined-balanced` profile.
- `chembl-sniff-diagnostics-v1/`: 500-draw paired protected-group intervals,
  fixed original threshold-0.5/domain-0 risks, composition and full-source stress.
  The pinned local driver is `diagnose_chembl_sniff.py`.
- `chembl-sniff-complete-v1/raw/chembl/`: the two recovered complete bundles.
  Earlier failed responses are preserved in the acquisition history.

The comparison protects the expanded primary-study/chemistry components in both
conditions. Added DOI edges remove linked training rows in both arms, so its
matched PPIS baseline differs from the earlier PPIS-only report; original
evaluation cases and folds remain fixed. AUROC **0.901702 → 0.907971**, balanced
accuracy **0.842141 → 0.835647**, recall **0.753247 → 0.740260**, and Brier
**0.144843 → 0.145861**. Expanded confusion is `[[54,4],[20,57]]`.
At the original fixed rule, false omissions increase **19/73 → 20/74**, observed
FOR **27.03%**, descriptive one-sided 95% upper bound **36.80%**. The 5% target
remains unmet; no threshold, calibration or deployment rule is promoted.

Paired 95% intervals for changes are AUROC [−0.001260, 0.010438], balanced
accuracy [−0.046200, 0.000000] and Brier [−0.003797, 0.007337]. These intervals
condition on fixed development predictions and omit refitting/selection
uncertainty. Halogen prevalence remains 64.90% among feature-supported comparators
versus 0.38% among positives. Full-source/chemistry protection leaves only 29
positives / one comparator for training and holds 866 identities (704 scored).
The fixed profile has stress AUROC 0.903812 and recall 0.762931; this extreme
imbalance does not establish independent qualification. All eligible data remain
included regardless of score changes.

Reproduce from the isolated research repository root into a fresh directory:

```bash
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_chembl_sniff.py \
  "$BASE/ppis-sniff-v3" analysis/resources/chembl_2026_sniff_review.json NEW_MODEL1_DIRECTORY
```

The [review input](../resources/chembl_2026_sniff_review.json) pins all assay and
supplementary-context snapshots. Native graph/key mappings preserve stereo and
whole forms. Missing/conflicting graphs retain an unresolved accepted claim.
Pagination, activity uniqueness, foreign keys, DOI joins and membership scope are
checked offline. DOI lineage verification means a native metadata join, not
primary-paper validation; study edges remain protected. ChEMBL derived records
retain attribution and CC BY-SA 3.0 terms; publication/provider rights remain
separate. Raw exports remain ignored. **738 analysis tests and analysis Ruff pass.**
Actual corpus preservation, Model 2 equality, exact fit keys and release
input/code/lockfile hashes are checked. No pipeline implementation changed.

<a id="ppis-sole-listed-ingredient-successor--current-model-1"></a>

## PPIS sole-listed-ingredient successor — preceding Model 1

The pinned Section 3 inventory has **659** ingredient PC codes; **526** occur as
the sole listed ingredient of at least one herbicide-coded registration. The
successor reviews every one of those 526 codes. **487 compound membership claims
are accepted as C1**, inferred from that regulatory-reference context. **39**
explicit biological preparations, mixtures or variable-composition materials
remain reference context without constituent targets. The other **133** codes
occur only in multi-ingredient products and remain separate role-discovery leads.

PPIS product classification can be noisy, and other pesticidal roles can coexist.
This is a disclosed membership inference, not evidence of marketed sales, a
pure-compound assay or universal herbicidal activity. No extra consensus or
marketing check is imposed after that source inference qualifies. All source PC
codes, chemical aliases, CAS alternatives, formulation rows, product IDs, native
percentages and active/cancelled buckets remain available. Of the 487 compound
claims, representative registrations comprise 276 active and 211 cancelled records.

**470 claims have mapped representations; 17 remain accepted with unresolved
representations.** No salt parent, counterion, constituent or isomer is substituted.
A source-ambiguous alkylamine/isooctyl form does not inherit a provider's selected
constituent. Five mapped PPIS claims retain positive precedence: allyl
isothiocyanate, cinnamaldehyde, EPA's vinegar/acetic-acid ingredient code, limonene
and D-limonene. EPA PC 044001 lists both acetic acid/ethanoic acid and the display
name Vinegar, with CAS 64-19-7; the mapping represents that declared ingredient,
not an independently characterized whole vinegar preparation.

**270 identities gain commercial-comparator eligibility**, giving **239 positives /
634 commercial comparators**, 873 full keys, 844 connectivity groups and 298 ring
scaffolds. The raw refit includes all **711 feature-supported structures**. **162**
cohort identities retain feature abstention: 155 multicomponent forms and seven
known inorganic/noncarbon forms. There are 17 new and 29 preceding unresolved
membership claims outside numerical training. All **6,160** preceding evidence
records remain unchanged, followed by 487 new C1 records. Model 2 is unchanged.

[Policy v5](../resources/allelochemical_classification_policy_v5.json) preserves
source-supported, graph/key-consistent inorganic forms with their exact identity
and target while retaining feature abstention. The molecular feature calculator
is unchanged. Versions 1–4 retain their historical behavior. Source imports
inherit a newer policy from their base release and reject explicit downgrades,
preventing later source batches from silently dropping accepted v5 forms.

Current local outputs under
`experiments/data_acquisition/model1-expansion-2026-12-09/`:

- `ppis-sniff-v3/`: current cumulative evidence/labels, 487-row membership audit,
  17 unresolved claims, 39 preparation contexts in the summary, and the raw refit
  with all 711 training keys and 162 feature-abstention keys.
- `ppis-sniff-comparison-v1/`: original 137 cases/folds, prior asparagus versus
  expanded cohort, fixed balanced combined logistic profile and identical
  expanded-component protections for both conditions.
- `ppis-sniff-diagnostics-v1/`: extended metrics, 500-draw paired group intervals,
  original threshold-0.5/domain-0 risks, composition and full-source stress. The
  hashed local driver is `diagnose_ppis_sniff.py`.

On 135 scored original cases, AUROC **0.946932 → 0.897895**, balanced accuracy
**0.881214 → 0.840013**, Brier **0.095270 → 0.142189**, and positive recall
**0.883117 → 0.766234**. At the fixed original screening rule, false omissions
increase **9/60 → 18/71**: observed FOR **25.35%**, descriptive one-sided 95% upper
bound **35.24%**. The 5% target is unmet. All eligible data remain included.
Paired 95% intervals for changes are AUROC [−0.071046, 0.001683], balanced
accuracy [−0.071236, 0.027664] and Brier [−0.026565, 0.071794]. These conditional
fixed-prediction intervals omit model-refitting and selection uncertainty.

Halogen prevalence is 64.90% among feature-supported commercial comparators versus
0.42% among positives. Full source/chemistry protection leaves only 29 positives /
one comparator for training and holds 843 identities (681 scored). The fixed
profile has AUROC 0.900130 and recall 0.746411 on that severe, imbalanced stress.
Collection composition, regulatory-category noise and uncertain original-study
independence remain material limitations; no qualified operating rule is promoted.

Reproduce from the repository root into a fresh directory:

```bash
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_ppis_sniff.py \
  "$BASE/ppis-inventory-v4" "$BASE/asparagus-sniff-v2" \
  analysis/resources/ppis_2026_sniff_identity_review.json NEW_MODEL1_DIRECTORY
```

The [review](../resources/ppis_2026_sniff_identity_review.json) accounts for all 526
codes, pins provider snapshots and records failed lookups, discarded constituent
candidates and the bounded acquisition driver. Official EPA public exports stay
ignored; derived references retain agency attribution without asserting a CC
license. CSV provenance fields are read losslessly up to 16 MiB, restoring the
caller's parser setting; a 163,305-character ascertainment field exposed the
previous default-field-limit failure. Intermediate releases v1/v2 remain frozen;
v3 has byte-identical labels and fitted model plus the final compatibility checks.
**733 analysis tests, 1,078 pipeline tests and analysis Ruff pass.** No pipeline
code changed. No user action is needed for routine PPIS parsing; authoritative
form mappings can resolve the 17 outstanding representations. Section 24(c) and
the multi-ingredient-only role leads remain pending.

<a id="asparagus-source-table-successor--current-model-1"></a>

## Asparagus source-table successor — preceding Model 1

All **seven** Table 1 autotoxic-substance claims in the pinned
[asparagus review](https://doi.org/10.3390/biology15070537) are now accepted as S1,
including the six held under the old strict review scope. Every row has a mapped
representation. **Four identities gain positive Model 1 eligibility**:
unspecified-stereo caffeic acid, tryptophan and 3,4-methylenedioxycinnamic acid,
and the documented iso-agatharesinol standard-name mapping. The other three
reinforce existing positives. Original `3.4-` source punctuation remains visible;
the lookup uses `3,4-`. Explicit trans-cinnamic acid retains E geometry. Generic
source names do not select an E/Z form or an amino-acid enantiomer.

The complete cohort now contains **239 positives / 364 commercial comparators**,
**603** full keys, 584 connectivity groups and 257 ring scaffolds. All **589**
feature-supported structures are fitted; 14 multicomponent members abstain.
There are no unresolved asparagus entries; the 22 Duke and seven commercial
unresolved claims remain accepted separately. All **6,153** prior evidence records
are preserved, with seven new S1 claims. Model 2 remains unchanged.

Current local releases under
`experiments/data_acquisition/model1-expansion-2026-12-09/`:

- `asparagus-sniff-v2/`: cumulative evidence/labels, seven-row audit, fixed-profile
  raw candidate and exact training keys.
- `asparagus-sniff-comparison-v2/`: same original 137 cases/folds, preceding Duke
  versus expanded cohort under expanded transitive component protection.
- `asparagus-sniff-diagnostics-v2/`: matched metrics, original threshold-0.5/domain-0
  risks, 500-draw paired intervals, composition and source/chemistry stress. Its
  pinned local driver is `diagnose_asparagus_sniff_v2.py`.

The [v2 identity review](../resources/asparagus_2026_sniff_identity_review_v2.json)
adds the explicit PubChem synonym snapshot: the literal isoagatharesinol query
returns CID 15558522, titled Agatharesinol, whose synonym list includes
Isoagatharesinol. This provider mapping and its tested-lot limits stay explicit.
Review/release v1 remains frozen; v2 clarifies mapping rationales and synonym
provenance, with byte-identical compound labels and fitted model.

On 135 scored original cases, AUROC **0.945589 → 0.946932** and Brier
**0.096207 → 0.095270**; balanced accuracy remains **0.881214**, recall
**0.883117**. The original fixed rule still has **9/60** false omissions:
observed FOR **15%**, descriptive one-sided 95% upper bound **24.72%**. The 5%
target remains unmet. Paired 95% intervals for changes are AUROC
[approximately 0, 0.006884], balanced accuracy [0, 0] and Brier
[−0.003424, −0.000237]. These condition on fixed predictions and omit refitting
and selection uncertainty; a zero conditional interval does not establish zero
uncertainty about future performance. Data acceptance is independent of scores.

Full-source/chemistry stress leaves 32 positives/three comparators for training
and holds 568 identities (555 scored). Fixed-profile AUROC is **0.925766** and
recall **0.694175**. Halogen prevalence is 64.10% for feature-supported commercial
comparators versus 0.42% for positives. Source and collection-composition effects
remain material; no independent qualification, new calibration or deployed rule
is asserted.

Reproduce from the repository root into a fresh output directory:

```bash
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_asparagus_sniff.py \
  "$BASE/raw/asparagus-review-publisher.xml" "$BASE/duke-sniff-v1" NEW_MODEL1_DIRECTORY \
  --identity-review analysis/resources/asparagus_2026_sniff_identity_review_v2.json
```

The article is CC BY 4.0; author attribution, exact table/row names, native
mechanism annotations, references, provider snapshots and mapping assumptions
are retained. No additional primary experiment is required. **No user action is
needed for these seven entries.** Verification: **729 analysis tests pass**,
including two new asparagus regressions, and analysis Ruff passes. Previous
source commits are `f99075a` (Sukhoverkov) and `d31f51c` (Duke); none are pushed.

<a id="duke-source-category-import--current-model-1"></a>

## Duke source-category import — preceding Model 1

All **139** Duke plant-activity records qualify under policy v4: 33 explicit
`Allelopathic` claims and 106 inferred claims from the 103 `Herbicide`/three
`Phytotoxic` annotations in their phytochemical context. These infer positive
group membership, not commercial use or independently verified experimental
activity. The two `Herbicide-Safener` records remain outside this group.
Missing primary papers and incomplete reference codes are visible, not gates.

The 131 literal names yield **109 mapped names / 117 mapped rows** and **22
accepted unresolved names/rows**. Standard-name PubChem responses and existing
repository mappings supply representations; generic terpenoid/phenylpropenoid
names retain unspecified stereo. No salt constituent or particular enantiomer is
invented. Failed and ambiguous lookups, source reference disagreements and three
discarded provisional mappings remain in the
[identity review](../resources/duke_sniff_identity_review_2026_12_09.json).

**91 identities gain positive Model 1 eligibility.** The cumulative cohort now
has **235 positives / 364 commercial comparators**, 599 full keys, 581 connectivity
groups and 255 ring scaffolds. All **585 feature-supported structures** enter the
raw fixed-profile refit; **14** multicomponent members retain feature abstention.
The 22 Duke and seven preceding commercial claims with unresolved mappings remain
accepted outside numerical training. All **6,014** preceding evidence records
are unchanged, with 139 new S1 records. Model 2 targets and artifacts stay frozen.

Local outputs under `experiments/data_acquisition/model1-expansion-2026-12-09/`:

- `duke-sniff-v1/`: current complete evidence/label release, all 139 membership
  audit rows, 22 unresolved claims and the 585-key raw fitted artifact.
- `duke-sniff-comparison-v1/`: original 137 development cases/folds, identical
  expanded-component protection in both conditions, fixed balanced combined
  logistic profile, prior Sukhoverkov cohort versus cumulative Duke cohort.
- `duke-sniff-diagnostics-v2/`: extended metrics, composition, 500-draw paired
  group intervals, full-source stress and `fixed_original_rule_risk.csv`, using
  the original **threshold 0.5/domain 0**. The hashed local driver is
  `diagnose_duke_sniff_fixed_rule.py`. Diagnostic v1 and the comparison's auxiliary
  rule selected on its previous-cohort predictions use threshold 0.1; they are
  preserved but do not replace the fixed original-rule comparison.

On 135 scored original cases, AUROC **0.937976 → 0.945589**, balanced accuracy
**0.870354 → 0.881214**, Brier **0.103379 → 0.096207**, and positive recall
**0.844156 → 0.883117**. With the original fixed screening rule, false omissions
are **12/64 → 9/60**, observed FOR **15%** and descriptive one-sided 95% upper
bound **24.72%**. The 5% target remains unmet; data acceptance does not depend on
these results. Paired 95% intervals (expanded minus preceding) are AUROC
[−0.022030, 0.021008], balanced accuracy [−0.026818, 0.047116], and Brier
[−0.019123, 0.027411]. Fixed-prediction intervals omit refitting/selection
uncertainty. No new calibration or independent qualification is asserted.

Halogen prevalence is 64.10% among feature-supported commercial comparators
versus 0.43% among positives. Full source/chemistry protection leaves only 32
positives/three comparators for training; 564 held identities include 551 scored.
The fixed profile's AUROC is 0.926296 and recall 0.698020 on that stress. Strong
collection composition and uncertain original-study independence limit transfer.

Reproduce offline from the repository root into a fresh output directory:

```bash
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_duke_sniff.py \
  "$BASE/raw/Duke-Source-CSV.zip" "$BASE/sukhoverkov-sniff-v1" \
  analysis/resources/duke_sniff_identity_review_2026_12_09.json NEW_MODEL1_DIRECTORY
```

Provider snapshots referenced by the review are required; their paths/hashes and
bounded acquisition drivers remain in the local bundle. The archive is the
CC0 Figshare file 43363335, not a guessed database version. **No routine user
intervention is needed.** An explicit source identifier/structure may resolve
one of the 22 names, but membership is already accepted. Verification: **727
analysis tests pass**, including two new Duke regressions, and analysis Ruff
passes. No pipeline code changed. Sukhoverkov checkpoint: local commit `f99075a`.

<a id="complete-sukhoverkov-sniff-test-import--current-model-1"></a>

## Complete Sukhoverkov sniff-test import — preceding Model 1

Policy [v4](../resources/allelochemical_classification_policy_v4.json) accepts
all **360** Dataset 1 membership claims using the paper's explicit commercial
collection designation. **353 rows have mapped representations; seven retain
accepted membership with unresolved representation.** No primary assay,
independent CAS check or performance improvement is required. Literal salts and
unspecified stereochemistry remain unchanged. The earlier 29 N1 reviews and all
5,654 preceding evidence records are preserved, with 360 new C1 source claims.

The cohort now has **144 positives / 364 commercial comparators**, 508 full keys,
499 connectivity groups and 209 ring scaffolds. **275 identities gain Model 1
training eligibility** relative to the book release. The refit contains all
**495 feature-supported structures**; 13 multicomponent cohort members retain
feature abstention. Seven additional source claims lack resolved keys and remain
outside numerical training. Positive precedence and every Model 2 target remain
unchanged. C1 is source-based membership, not historical strict N1 crosschecking.

Current local outputs under
`experiments/data_acquisition/model1-expansion-2026-12-09/`:

- `sukhoverkov-sniff-v1/`: cumulative evidence, all 360 audit rows, seven unresolved
  mappings, exact labels, policy, repository-only positive ascertainment and a
  raw `lr-combined-balanced` refit with training keys and artifact hash.
- `sukhoverkov-sniff-comparison-v1/`: original 137 development cases/folds, both
  conditions protected by expanded transitive components, fixed balanced combined
  logistic profile. The previous condition includes all book additions.
- `sukhoverkov-sniff-diagnostics-v1/`: matched metrics, 500-draw paired group
  intervals, composition and full-source/chemistry transfer stress. The pinned
  local driver is `diagnose_sukhoverkov_sniff.py` in the same parent directory.

On the 135 scored original cases, AUROC **0.974474 → 0.937976**, balanced accuracy
**0.924541 → 0.870354**, Brier **0.053948 → 0.103379**, and positive recall
**0.987013 → 0.844156**. At the unchanged 0.5 threshold/domain 0, false omissions
rise **1/51 → 12/64** screened negatives: observed FOR 18.75%, descriptive one-sided
95% upper bound **28.60%**. The 5% target is unmet. Data remain accepted.
Paired 95% intervals (expanded minus previous) are AUROC [−0.056128, 0.030008],
balanced accuracy [−0.081207, 0.030947] and Brier [−0.017313, 0.076681]. These
condition on fixed development predictions and omit refitting/selection uncertainty.

Halogen prevalence remains 64.10% among feature-supported commercial comparators
versus 0.69% among positives, a substantial collection-composition shortcut.
Full secondary-source/chemistry protection leaves only 45 positives/four commercial
comparators for training and holds out 459 identities (447 scored). The same
profile has AUROC 0.956635 and recall 0.858586 on this severe, imbalanced stress;
its descriptor and neighbor sensitivities also remain saved. This is conditional
development evidence, not independent qualification or a newly qualified rule.

Reproduce the source import into a fresh directory from the repository root:

```bash
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_commercial_sniff.py \
  "$BASE/raw/RA-011-D1RA00914A-s002.xlsx" "$BASE/raw/sukhoverkov-complete.xml" \
  experiments/data_acquisition/book-review-2026-12-09/model1-v2 NEW_MODEL1_DIRECTORY
```

The [review input](../resources/sukhoverkov_2021_sniff_review.json) pins the CC BY
source snapshots and seven concrete conflicts: flupropanate's acid/anion fields,
oleic acid's E/Z fields, vernolate's earlier CAS disagreement, and both members
of the cyclopyrimorate/tiafenaci and tioclorim/tolpyralate depiction collisions.
Trifludimoxazin's truncated CAS remains metadata; its internally consistent
source structure is accepted. **No user action is needed for routine processing.**
An authoritative mapping can resolve those seven forms; membership is already
accepted. Reimporting is idempotent and outputs never overwrite a prior release.

Verification: 725 analysis tests pass, including four new importer regressions;
analysis Ruff passes. No pipeline code changed. See the source section in
[compound sources](compound_sources.md#complete-sukhoverkov-source-membership--2026-12-09).

<a id="verified-book-review-import--current-model-1"></a>

## Verified book-review import — preceding Model 1

`analysis/allelochemical_book_import.py` processes every Compound table in the
user-reviewed `notes/ALLELOPATHIC_REVIEW.md`, including bibliography-derived
entries and their original biological-context qualifiers. The 118 source rows
yield **115 accepted rows / 114 unique full InChIKeys**. The user explicitly
skipped o-Coumarin, Acetic acid (salts) and Propionic acid (salts), and corrected
Samphene to **camphene**, key `CRPUJAZIXJMDBK-UHFFFAOYSA-N`.

All 115 in-scope rows now have resolved representations, positive Model 1
labels and inclusion in the fitted artifact. Fifty rows already represented
49 positive identities; **65 identities gain positive training eligibility**:
49 existed elsewhere in the evidence ledger and 16 are new to that ledger.
Cinnamic acid and trans-cinnamic acid share one full key and one training row.
Model 1 now contains **144 positives / 89 commercial comparators**, 233 cohort
identities and 231 feature-supported training structures. Its two pre-existing
unsupported multicomponent comparators retain feature abstention. No in-scope
book entry abstains. Model 2 targets and its frozen fitted artifacts are unchanged.

The preceding local book release is
`experiments/data_acquisition/book-review-2026-12-09/model1-v2/`:

- `membership_audit.csv`: all 118 original rows, actions, names, locators,
  identity rationales, three user skips and positive targets.
- `candidate_evidence.json`, `evidence_ledger.csv`, `compound_labels.csv`:
  all 5,539 preceding evidence records unchanged plus 115 membership records.
- `source_review.md`, `identity_review.json`, `label_policy.json`: source copy,
  pinned identity mappings/snapshots and policy v3. The mapping input is
  `../identity_review_v2.json`; acquisition responses and figure transcriptions
  remain under `../raw/`. The early `model1-v1/` is superseded.
- `model_1_raw_development_candidate.pkl` and its JSON metadata: refit of the
  existing `lr-combined-balanced` profile, with exact training keys and hash.
  Load only this trusted local pickle. No new calibration, threshold,
  comparative performance estimate or independent qualification is asserted.

Membership uses the user's verification, recorded as the new **S1** route under
[policy v3](../resources/allelochemical_classification_policy_v3.json). This
implements the source-based acceptance rule for this import without relabeling
historical P1/P2 evidence; subsequent source reassessment is recorded above. Identity mappings
reuse documented standard names, explicit identifiers and source figures;
they do not certify tested-lot stereochemistry. The uncommon ursane derivative
was transcribed from Tuyen 2018 Figure 1. The acetylbrachycarpone derivative was
transcribed from a numbered published figure and its complete derived key matches
PubChem CID 21592399. Earlier conflicting methyl-jasmonate name lookups are retained;
the import uses the C13 methyl jasmonate and NIST-supported epi-jasmonate mappings.
See [source details](compound_sources.md#user-verified-book-review-tables--2026-12-09).

Run from the repository root with the existing locked analysis environment:

```bash
# Optional: prepare an offline identity-review template for a new review.
uv run --project analysis --locked --offline python analysis/allelochemical_book_import.py \
  inventory notes/ALLELOPATHIC_REVIEW.md \
  experiments/data_acquisition/model1-expansion-2026-12-09/eligible-reviewed-v1 \
  NEW_INVENTORY_DIRECTORY

# Reproduce the accepted import into a fresh directory.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_book_import.py \
  import notes/ALLELOPATHIC_REVIEW.md \
  experiments/data_acquisition/model1-expansion-2026-12-09/eligible-reviewed-v1 \
  experiments/data_acquisition/book-review-2026-12-09/identity_review_v2.json \
  NEW_MODEL1_DIRECTORY --reviewed-at 2026-12-09
```

The reviewed identity JSON must match the source hash and account for every row.
Each mapping carries the original name, SMILES/full key or an explicit unresolved
reason, and a rationale. An explicit user skip carries `skip: true` and
`skip_reason`; corrected names can use `resolved_name`. Provider snapshot hashes
are verified before import. Molecular graphs must reproduce their full keys.
Unresolved verified entries remain accepted membership claims with representation
abstention; this run has none. Outputs never overwrite an existing release.
Reimporting the same mappings on the new release adds no duplicate evidence or
training structures. A changed source/mapping requires a fresh successor built
from the preceding base, preserving the frozen earlier version.

Verification for this import: **721 analysis tests pass**, including nine focused
import tests, and analysis Ruff passes. All final release input/product, code
and lockfile hashes match. The audit covers 118/118 rows; every in-scope full key
is present in the actual fitted pickle. Reimport retains exactly the same
evidence and produces a byte-identical refit. No pipeline code changed.

## Reproducible book-import checkpoint

The book importer, policy v3 and its offline regressions are now included on the
research branch rather than depending on untracked files in the shared checkout.
The legacy import was reproduced in the isolated locked environment into
`experiments/data_acquisition/book-review-2026-12-09/repro-isolated-v1/` using the
frozen `model1-v2/source_review.md`, the preceding eligible-reviewed release and
the original v2 identity review. Its labels and 231-key fitted model are
**byte-identical** to the frozen book release. No data or Model 1 membership changed.

For a newer cumulative base, the importer now inherits that release's policy
instead of downgrading it to v3. A regression checks that accepted v5 inorganic
identities retain their target and feature abstention. The original v3 behavior,
user skips, corrected names and Model 2 targets remain intact. Thirteen focused
book/PPIS tests, all 729 tracked analysis tests and analysis Ruff pass; the owning
source details remain below.

## Current acceptance rule

**Use the user's source-based “sniff test”: one traceable source that states or
reasonably implies membership in the desired group is sufficient.** Cite the
source and the supporting table/row, page/section, record ID or equivalent
location. Keep a short quotation or faithful paraphrase, mark explicit versus
inferred membership, and explain any inference briefly.

A source category, review, article, regulatory/classification entry or commercial
reference list can suffice. Multiple sources, primary full text, independent
confirmation, separate natural-occurrence studies, quantitative pure-compound
assays, controls and the former strict P1/P2 package are not prerequisites.
Source qualifiers and uncertainty remain visible. Mere name occurrence without
relevant group context is insufficient; animal toxicity alone does not imply
allelopathy, and an explicitly experimental synthetic compound alone does not
imply commercial use. Do not invent a chemical form or measured result.

Retain source-supported claims even if their structures need resolution; track
representation/feature abstention separately. A reasonable documented source-name
mapping suffices without routine independent CAS confirmation. Licensing,
provenance, duplicate handling and positive precedence still apply. Model scores
never filter eligible data; operating-rule qualification remains separate.

This latest instruction supersedes the stronger evidence threshold used for the
previous batches. The [earlier decision](../resources/model1_expansion_acceptance_2026_12_09.json)
removed performance gating and admitted all 29 verified commercial additions;
it records the preceding checkpoint, not an implementation of the new sniff test.
The working `notes/DATA_EXPANSION.md` now explicitly defines the relaxed rule.
It remains unstaged and uncommitted under the repository's notes rule.

**Implementation status:** policy v5 preserves the general source-based route beyond the
book import: S1 for allelochemicals and C1 for commercial membership. Both affect
Model 1 only. Sukhoverkov, Duke, asparagus and the PPIS sole-ingredient scope are reassessed above; other
historical source holds below are pending reassessment. Frozen v2/v3 artifacts
remain unchanged. Old strict-review exclusions are not automatic rejections.

## Pre-book policy-v2 cohort and reproducible artifacts

| Property | Original | Last built |
| --- | ---: | ---: |
| Allelochemical positives | 77 | 79 |
| Commercial comparators | 60 | 89 |
| Unique full InChIKeys | 137 | 168 |
| Connectivity groups | 136 | 167 |
| Nonempty ring scaffolds | 63 | 79 |
| Feature-compatible structures | 135 | 166 |
| Unsupported multicomponent forms retained with abstention | 2 | 2 |

The 31 training additions comprise 29 exact commercial forms, one newly resolved
Duke identity and one existing cinnamic-acid identity with new exact trans P1
support. There are 30 new full keys in the overall evidence ledger; the remaining
addition was already present without main training eligibility. All 5,508
original evidence records and subsequent historical holds are preserved.

All local artifacts are under
`experiments/data_acquisition/model1-expansion-2026-12-09/` (ignored):

- `eligible-reviewed-v1/`: combined 5,539-record evidence corpus.
- `eligible-labels-v1/`: current complete eligible cohort, classification policy v2.
- `eligible-cumulative-comparison-v1/`: original 137 evaluation cases/folds,
  expanded transitive component protection, eight fixed existing profiles.
- `eligible-development-v1/`: unconditional data acceptance, diagnostic intervals,
  cohort counts and raw fixed-profile Model 1 refit. `evaluate_eligible.py` is pinned
  in its manifest. The refit is a research artifact without a newly qualified rule.

No Model 2 refit or expansion was performed. Shared label construction exposes
79 positive/189 comparator eligibility; its accepted historical cohort remains
77/189 and its artifacts remain frozen.

## Dataset checkpoints

Counts describe each source's latest built release; Sukhoverkov, Duke, asparagus and the PPIS successor now use the sniff test. Historical holds are pending reassessment, not automatic
rejections under the new rule. “User can help” describes an available route; routine
review/parsing remains agent work and does not require user intervention.

| Source | Inspected records | Last built contribution / status | Remaining work | Explanation: can the user resolve it, and how? | Checkpoint |
| --- | ---: | --- | --- | --- | --- |
| HRAC | 365 ingredient rows | None; `BLOCKED_LICENSE` | Reuse terms and structure mapping | **Yes, for permission:** provide existing written reuse permission or request it from HRAC. A classification-list citation can satisfy the new membership sniff test; it does not settle reuse terms. The agent can map names and structures once use is permitted. | `1c728fe` |
| Sukhoverkov Dataset 1 | **All 360 rows reassessed** | **360 accepted claims; 353 mapped, seven unresolved; 275 newly eligible identities after book release** | Resolve seven concrete representation conflicts | **No routine user action needed:** all source-supported memberships are accepted. You can help supply a source mapping for the seven named conflicts; representation remains unresolved until then. Source salts and unspecified stereo need no additional confirmation. | `sukhoverkov-sniff-v1/`; prior reviews preserved |
| cropCSM commercial | Reported 356; actual membership unavailable | None; `BLOCKED_ACCESS` | Locate the actual commercial membership list | **Yes, if you have access:** provide the authors' 356-compound export/supplement or request it from them. The agent can cite the collection's commercial designation once members are known. A reported total cannot reveal which four Sukhoverkov rows were omitted, so the agent cannot reconstruct the missing list reliably from counts. | `c821f6a` |
| USDA Duke | **All 139 plant-activity records / 131 names** | **139 accepted claims; 117 mapped rows/109 names; 22 unresolved; 91 newly positive identities** | Resolve 22 source-name representations; preserve ambiguous references | **No routine user action needed:** one source category suffices; primary full text is not required. You can help supply an identifier/structure for an unresolved name. Those memberships are already retained. | `duke-sniff-v1/`; prior P1 review preserved |
| EPA PPIS | 102,952 Section 3 products; **526 sole-ingredient PC codes reviewed** | **487 inferred compound claims; 470 mapped/17 unresolved; 270 newly eligible comparator identities. 39 preparations retained as context** | Section 24(c), 133 multi-ingredient-only role leads and 17 mappings | **No routine user action needed:** regulatory context suffices with its uncertainty disclosed. The agent can parse further exports. You can help supply a source form for an unresolved mapping; membership is already retained. | `ppis-sniff-v3/`; earlier 15 registration assertions preserved |
| Asparagus literature batch | **All seven table entries** | **Seven accepted/resolved claims; four newly positive identities after Duke** | Complete for this table; pursue additional literature separately | **No user action needed:** source autotoxic designations suffice. All representations are mapped with source spelling, generic stereo and PubChem synonym assumptions retained. | `asparagus-sniff-v2/`; prior P1 review preserved |
| Agroscope TPPT | 1,586 compounds; 6,268 occurrence links | Discovery inventory; `INCONCLUSIVE` | Reassess 50 bibliographic compound leads and context | **Partly:** a citation/location linking an individual compound to plant-inhibitory or allelopathic effects can suffice; no new pure-compound experiment is required. The agent can inspect the existing leads. General plant-derived toxicity includes animal toxicity, so membership in this broad database alone does not necessarily imply the intended group. You can supply a relevant passage if it is inaccessible. | `8aec7d3` |
| ChEMBL | 22 complete assays, 201 activities / 183 molecule IDs, 20 publications | 23 S1 claims accepted and mapped; +23 positive identities | Current `chembl-sniff-v1`; broader targeted discovery and scope/representation leads remain separate | **No current user action needed:** both formerly blocked assay bundles are complete. All cached contexts are reassessed under the sniff test; qualifying natural/source-designated compounds are included without primary-full-text or response thresholds. | `chembl-sniff-v1/`; old strict audit preserved |
| cropCSM experimental | 4,513 rows: 997 active/3,516 inactive | Inventory only, outside supervised membership training | Keep assay activity and commercial/natural membership distinct | **No user action needed to retain this as experimental data.** You can help by providing a source/location stating or implying natural allelochemical or commercial membership for particular entries. Experimental activity by itself does not imply either origin or marketing status, and an inactive assay result is not a commercial-comparator label. The agent can reassess annotated entries and evaluation use. | `c821f6a` |
| EPA ECOTOX | Not newly processed in this loop | Queued; earlier holdings exist | Target compound/context review | **No current user blocker:** the agent can inspect local holdings on resumption. You can help with an inaccessible export or a cited natural-compound/group context. Plant toxicity records can support an implication when linked to the intended group; unrelated exposure endpoints do not automatically do so. | Queue item 9 |
| WSSA resources | Not processed in this loop | Queued | Locate usable list and check access/reuse | **No established blocker yet:** the agent must inspect the source first. If access or reuse is restricted, you can provide an authorized export or permission. A relevant herbicide-list entry can satisfy the membership sniff test without extra marketing verification. | Queue item 10 |
| NPASS | Not processed in this loop | Queued for targeted discovery | Locate compound-specific group or plant-activity context | **No current user action needed:** the agent can inspect relevant annotations. You can supply a specific record/citation if you already have one. Broad natural-product or nonplant bioactivity membership alone does not necessarily imply allelochemical membership. | Queue item 11 |
| LOTUS | Not processed in this loop | Deferred screening/provenance | Keep occurrence and desired-group claims distinct | **No access problem established.** Natural occurrence alone may not imply the desired group; you can help with a linked allelopathic/plant-inhibitory source. The agent can join such citations when this source is revisited. It remains a screening/provenance resource where no group claim is available. | Queue item 13 |
| COCONUT | Not processed in this loop | Deferred screening | Inspect relevant group annotations if revisited | **No user blocker established:** broad natural-product membership alone need not imply allelopathy. You can provide a relevant record or passage; otherwise the agent can inspect annotations when its queue turn arrives. No additional experiment is required if a qualifying source implication exists. | Queue item 14 |
| Natural Products Atlas | Not processed in this loop | Deferred screening/provenance | Link compounds to relevant group claims | **No current user action needed:** microbial natural origin alone does not necessarily imply plant inhibition. A cited record/article implying the desired group would suffice, and you can provide it if known. The agent can examine those links when the deferred source is revisited. | Queue item 15 |
| KNApSAcK | Not processed in this loop | Deferred screening/provenance | Add relevant group context to occurrence records | **No user blocker established:** a metabolite–organism occurrence link alone may lack the desired group claim. You can supply a citation/location that supplies that implication; the agent can otherwise investigate. Without that context, retain the occurrence data in its provenance role. | Queue item 16 |

The new criterion removes independent primary-assay and routine crosscheck burdens;
it does not make missing files appear, grant reuse rights, resolve contradictory
structures or create distinct examples from duplicate identities. Source-supported
membership claims and usable molecular representations are tracked separately.
Sukhoverkov memberships have now been reassessed; its seven representation conflicts
retain membership. Other historical holds await their own source reassessment.

## Model diagnostics, not acceptance gates

The original nested Model 1 baseline was reproduced byte for byte. The comparison
below uses the existing `lr-combined-balanced` profile without retuning, on the
same original 137 cases (135 scored and two feature abstentions), fixed folds and
expanded component protections. New compounds are training-only where permitted.

| Metric | Original membership | Historical pre-book 31-addition cohort |
| --- | ---: | ---: |
| AUROC | 0.986565 | 0.970219 |
| PR-AUC | 0.990282 | 0.975121 |
| Balanced accuracy | 0.883565 | 0.922414 |
| Macro-F1 | 0.891279 | 0.930337 |
| Brier score | 0.063985 | 0.062467 |
| Recall | 0.974026 | 1.000000 |
| False omissions / screened negatives | 2 / 48 | 0 / 49 |
| Observed FOR | 4.17% | 0% |
| One-sided descriptive 95% upper FOR bound | 12.54% | 5.93% |
| Screening coverage | 35.04% | 35.77% |

The screening threshold/domain rule was selected using baseline predictions and
then fixed. The 5% upper-bound target remains unmet. Paired protected-group
bootstrap intervals (500 draws, expanded minus original) are AUROC
[−0.057931, −0.000959], balanced accuracy [0.014286, 0.120797], and Brier
[−0.010101, 0.020269]. These condition on fixed predictions and omit model-refitting
and selection uncertainty. **AUROC deterioration is retained and reported; it
does not remove the valid additions.** Historical source-shift stress results
remain in their source releases. Independent qualification has not been run.

## Verification and Git checkpoints

- Baseline reproduction and original release-product hashes checked.
- Current combined corpus, source snapshots and release input/product hashes checked.
- Full analysis suite: 707 passed before the acceptance clarification; the correction
  passed 29 focused commercial, label-policy and comparison tests.
- Pipeline suite: 1,078 passed earlier in this expansion; no pipeline code changed.
- Analysis Ruff passed for the completed source adapters; the correction is checked
  separately. Tests remain offline; acquisition is separate.
- Comparison infrastructure commits: `45938c4` (fixed original evaluation) and
  `dfdc7e9` (retain previous training-only additions across incremental comparisons).
- All commits are local. Nothing under `notes/` is staged or committed.
- Concurrent dimensionality-reduction/embedding work is unrelated and is left
  untouched and unstaged by this task.

## Resume queue

Acquisition is active:

1. Policy v4 and all 360 Sukhoverkov claims are complete. Resolve its seven
   representation conflicts when suitable mappings are available.
2. Duke, asparagus Table 1 and all 526 PPIS sole-listed-ingredient contexts are
   reviewed. Continue PPIS Section 24(c), 133 multi-ingredient-only role leads,
   and representation resolution without score-based exclusions.
3. Resolve Duke representation leads and follow TPPT/literature contexts, including
   the two Impatiens naphthoquinones. The five cached ChEMBL natural/source-designated
   publication groups are now imported.
4. The two explicit ChEMBL assay IDs are complete and no longer access blockers.
   Preserve experimental/control contexts and pursue further group-specific discovery
   rather than reimposing the old strict paper-review holds.
5. Continue the ordered queue with targeted ECOTOX (9), WSSA (10), NPASS (11),
   and cropCSM experimental evaluation review (12).
6. Keep LOTUS, COCONUT, Natural Products Atlas and KNApSAcK (13–16) in their
   deferred screening/provenance roles. Do not infer supervised labels from membership.

For every further batch, update this document, each row's user-action explanation,
the owning source documentation and the complete eligible cohort. Preserve
original evaluation protections and all favorable and unfavorable diagnostics.
