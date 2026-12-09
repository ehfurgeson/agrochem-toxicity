# Model 1 data expansion progress

Updated: 2026-12-09. **Source acquisition is paused at the user's request.**
Branch: `research/model1-dataset-expansion`. No commits have been pushed.
Detailed provenance and source limitations live in [compound sources](compound_sources.md).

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

**Implementation status:** this is a plan/progress-document update. The cohort,
software classification policy v2 and frozen artifacts below have not been
relabeled or rebuilt under the sniff test. On resumption, create a versioned
successor and reassess previous holds; do not carry strict-review exclusions
forward automatically or claim the new route meets historical strict P1/P2 rules.
Source acquisition remains paused.

## Last built cohort and reproducible artifacts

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

Counts and accepted contributions below describe the last built releases, before
the sniff-test relaxation. Historical holds are pending reassessment, not automatic
rejections under the new rule. “User can help” describes an available route; routine
review/parsing remains agent work and does not require user intervention.

| Source | Inspected records | Last built contribution / status | Remaining work | Explanation: can the user resolve it, and how? | Checkpoint |
| --- | ---: | --- | --- | --- | --- |
| HRAC | 365 ingredient rows | None; `BLOCKED_LICENSE` | Reuse terms and structure mapping | **Yes, for permission:** provide existing written reuse permission or request it from HRAC. A classification-list citation can satisfy the new membership sniff test; it does not settle reuse terms. The agent can map names and structures once use is permitted. | `1c728fe` |
| Sukhoverkov Dataset 1 | 360 rows; 30 CAS checks | **29 commercial training additions** | Reassess 330 unreviewed rows and one CAS conflict | **No user action needed for routine review:** the commercial list already supplies group context, so independent CAS confirmation is no longer a blanket gate. The agent can process the remaining rows. **You can help** with an authoritative structure or corrected source row for a concrete name/CAS disagreement; an assertion alone cannot select between conflicting structures. | `e114b2b`; acceptance superseded by `b7ea6be` |
| cropCSM commercial | Reported 356; actual membership unavailable | None; `BLOCKED_ACCESS` | Locate the actual commercial membership list | **Yes, if you have access:** provide the authors' 356-compound export/supplement or request it from them. The agent can cite the collection's commercial designation once members are known. A reported total cannot reveal which four Sukhoverkov rows were omitted, so the agent cannot reconstruct the missing list reliably from counts. | `c821f6a` |
| USDA Duke | 139 activity records/131 names; 33 Allelopathic leads | **1 positive training addition** | Reassess source categories and name/structure mappings | **No additional primary proof is needed from you:** the Allelopathic category can itself satisfy the new sniff test with its record locator. The agent can revisit those leads and the Herbicide/Phytotoxic contexts. **You can help** resolve a genuinely ambiguous name with a source identifier or structure; missing primary full text alone is no longer a blocker. | `cac40ce` |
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
None of the historical source holds above has been newly applied as a sniff-test
rejection during this documentation update.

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

When the user resumes acquisition:

1. Implement a versioned source-based sniff-test route and reassess historical
   holds. Require one supporting source/location and a brief inference rationale,
   without strict P1/P2, primary-paper or routine independent-CAS gates.
2. Continue the 330 unreviewed Sukhoverkov rows without score filtering.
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
