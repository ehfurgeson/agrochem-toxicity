# Model 1 data expansion progress

Updated: 2026-12-09. **Acquisition resumed under the source-based sniff test.**
Branch: `research/model1-dataset-expansion`. No commits have been pushed.
Detailed provenance and source limitations live in [compound sources](compound_sources.md).

## Duke source-category import — current Model 1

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

**Implementation status:** policy v4 now extends the one-source route beyond the
book import: S1 for allelochemicals and C1 for commercial membership. Both affect
Model 1 only. The full Sukhoverkov and Duke plant-category sources are reassessed above; other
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

Counts describe each source's latest built release; Sukhoverkov and Duke now use the sniff test. Historical holds are pending reassessment, not automatic
rejections under the new rule. “User can help” describes an available route; routine
review/parsing remains agent work and does not require user intervention.

| Source | Inspected records | Last built contribution / status | Remaining work | Explanation: can the user resolve it, and how? | Checkpoint |
| --- | ---: | --- | --- | --- | --- |
| HRAC | 365 ingredient rows | None; `BLOCKED_LICENSE` | Reuse terms and structure mapping | **Yes, for permission:** provide existing written reuse permission or request it from HRAC. A classification-list citation can satisfy the new membership sniff test; it does not settle reuse terms. The agent can map names and structures once use is permitted. | `1c728fe` |
| Sukhoverkov Dataset 1 | **All 360 rows reassessed** | **360 accepted claims; 353 mapped, seven unresolved; 275 newly eligible identities after book release** | Resolve seven concrete representation conflicts | **No routine user action needed:** all source-supported memberships are accepted. You can help supply a source mapping for the seven named conflicts; representation remains unresolved until then. Source salts and unspecified stereo need no additional confirmation. | `sukhoverkov-sniff-v1/`; prior reviews preserved |
| cropCSM commercial | Reported 356; actual membership unavailable | None; `BLOCKED_ACCESS` | Locate the actual commercial membership list | **Yes, if you have access:** provide the authors' 356-compound export/supplement or request it from them. The agent can cite the collection's commercial designation once members are known. A reported total cannot reveal which four Sukhoverkov rows were omitted, so the agent cannot reconstruct the missing list reliably from counts. | `c821f6a` |
| USDA Duke | **All 139 plant-activity records / 131 names** | **139 accepted claims; 117 mapped rows/109 names; 22 unresolved; 91 newly positive identities** | Resolve 22 source-name representations; preserve ambiguous references | **No routine user action needed:** one source category suffices; primary full text is not required. You can help supply an identifier/structure for an unresolved name. Those memberships are already retained. | `duke-sniff-v1/`; prior P1 review preserved |
| EPA PPIS | 102,952 Section 3 products; 13,536 herbicide products | 15 existing-identity registration assertions; `ACCEPTED_EVIDENCE_ONLY` | Reassess registration context; Section 24(c) remains unparsed | **No immediate user action needed:** relevant registration/classification context can imply herbicide membership under the sniff test; individual marketing proof is no longer required. These 15 identities already overlap accepted data, so adding their citations cannot create 15 new examples. The agent can inspect further ingredients and Section 24(c). | `34f0eb2` |
| Asparagus literature batch | 7 source-table entries | **1 positive training addition**, existing ledger identity | Revisit six previously held forms | **Partly:** the table already provides autotoxic group designations, so primary experiments are no longer required. The agent can accept those source claims and review representations. **You can help** identify a specific enantiomer/E/Z form from a source figure, identifier or structure; otherwise keep the source-level claim and unresolved form explicit. | `1ac0c6e` |
| Agroscope TPPT | 1,586 compounds; 6,268 occurrence links | Discovery inventory; `INCONCLUSIVE` | Reassess 50 bibliographic compound leads and context | **Partly:** a citation/location linking an individual compound to plant-inhibitory or allelopathic effects can suffice; no new pure-compound experiment is required. The agent can inspect the existing leads. General plant-derived toxicity includes animal toxicity, so membership in this broad database alone does not necessarily imply the intended group. You can supply a relevant passage if it is inaccessible. | `8aec7d3` |
| ChEMBL | 197 cached activities/182 structures; 2 new assay metadata records | No new labels; cache `INCONCLUSIVE`, complete new assays `BLOCKED_ACCESS` | Reassess cached contexts; retrieve two complete assays | **Partly:** provide an accessible export for `CHEMBL4235789`/`CHEMBL4235790` or their linked document `CHEMBL4229520`, if available. You cannot directly repair the provider's server failures; the agent can retry later. Existing accessible source claims may pass the sniff test without primary-paper access, but two assay metadata records do not identify all tested compounds. | `13cde91` |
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

| Metric | Original membership | Last built 31-addition cohort |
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
2. Duke category reassessment is complete. Its 22 unresolved names remain
   representation leads; continue EPA PPIS registration contexts and asparagus.
3. Follow the remaining Duke/asparagus/TPPT source and representation leads, including
   the two Impatiens naphthoquinones and ChEMBL natural-compound publications.
4. Retry the two explicit ChEMBL assay IDs when endpoints recover.
5. Continue the ordered queue with targeted ECOTOX (9), WSSA (10), NPASS (11),
   and cropCSM experimental evaluation review (12).
6. Keep LOTUS, COCONUT, Natural Products Atlas and KNApSAcK (13–16) in their
   deferred screening/provenance roles. Do not infer supervised labels from membership.

For every further batch, update this document, each row's user-action explanation,
the owning source documentation and the complete eligible cohort. Preserve
original evaluation protections and all favorable and unfavorable diagnostics.
