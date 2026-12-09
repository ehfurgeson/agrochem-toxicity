# Model 1 data expansion progress

Updated: 2026-12-09. **Source acquisition is paused at the user's request.**
Branch: `research/model1-dataset-expansion`. No commits have been pushed.
Detailed provenance and source limitations live in [compound sources](compound_sources.md).

## Current acceptance rule

**Accept all scientifically and technically training-eligible compounds,
regardless of their effect on model performance.** Exact identity, existing
evidence tiers, licensing, provenance, duplicate handling, positive precedence
and feature compatibility still apply. Scores, uncertainty intervals and risk
targets diagnose the model; they do not filter valid data. Qualification of an
operating rule remains a separate decision.

The user clarified this on 2026-12-09. The earlier conservative performance gate
had left 29 verified commercial compounds outside training. That decision is
superseded: **all 29 are now included**, alongside the two new positives.
Historical source reviews, earlier decisions and unfavorable results remain
unchanged. The [superseding decision](../resources/model1_expansion_acceptance_2026_12_09.json)
records the active rule. The working `notes/DATA_EXPANSION.md` plan has also been
updated; it is deliberately not staged or committed under the repository rule.

## Accepted cohort and reproducible artifacts

| Property | Original | Current |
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

Counts describe actual inspected material. Unreviewed candidates are not accepted
scientific labels. Dataset investigation is complete only for the stated batch.

| Source | Inspected records | Current accepted contribution | Remaining limitation | Checkpoint |
| --- | ---: | --- | --- | --- |
| HRAC | 365 ingredient rows | None; `BLOCKED_LICENSE` | Reuse permission unresolved; identity leads are unverified | `1c728fe` |
| Sukhoverkov Dataset 1 | 360 rows; 30 CAS checks | **29 commercial training additions** | One CAS conflict held; 330 rows outside the bounded review; source anomalies retained | `e114b2b`; acceptance superseded here |
| cropCSM commercial | Reported 356; actual membership unavailable | None; `BLOCKED_ACCESS` | It cites Sukhoverkov; 360-to-356 filtering is unknown | `c821f6a` |
| USDA Duke | 139 activity records/131 names; 33 Allelopathic leads | **1 positive training addition** | 32 other designation leads unaccepted; other activity records need review | `cac40ce` |
| EPA PPIS | 102,952 Section 3 products; 13,536 herbicide products | 15 existing-identity registration assertions, `ACCEPTED_EVIDENCE_ONLY` | No new structures; registration is not individual marketing proof; Section 24(c) deferred | `34f0eb2` |
| Asparagus literature batch | 7 exact source-table entries | **1 positive training addition**, existing ledger identity | Six exact-form/primary-reference reviews remain unresolved | `1ac0c6e` |
| Agroscope TPPT | 1,586 compounds; 6,268 occurrence links | Discovery inventory only; `INCONCLUSIVE` | 50 bibliographic compound leads; no verified compound-specific plant assay admission | `8aec7d3` |
| ChEMBL | 197 cached activities/182 structures; 2 new assay metadata records | No new labels; cache `INCONCLUSIVE`, new complete assays `BLOCKED_ACCESS` | API endpoint failures; exact tested forms and primary support need review | `13cde91` |
| cropCSM experimental | 4,513 rows: 997 active/3,516 inactive | Inventory only, kept outside supervised training | Assay interpretation, duplication and evaluation eligibility unresolved | `c821f6a` |

PPIS assertions strengthen records already covered by the 29 commercial additions;
they are not 15 additional training examples. TPPT internal structure/key agreement
is not independent identity or plant-activity verification. No record is held
solely because it worsens model scores.

## Model diagnostics, not acceptance gates

The original nested Model 1 baseline was reproduced byte for byte. The comparison
below uses the existing `lr-combined-balanced` profile without retuning, on the
same original 137 cases (135 scored and two feature abstentions), fixed folds and
expanded component protections. New compounds are training-only where permitted.

| Metric | Original membership | All eligible additions |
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

1. Continue reviewing scientifically eligible commercial forms among the 330
   unreviewed Sukhoverkov rows, using identity/evidence criteria without score filtering.
2. Follow the remaining Duke/asparagus/TPPT primary and exact-form leads, including
   the two Impatiens naphthoquinones and ChEMBL natural-compound publications.
3. Retry the two explicit ChEMBL assay IDs when endpoints recover.
4. Continue the ordered queue with targeted ECOTOX (9), WSSA (10), NPASS (11),
   and cropCSM experimental evaluation review (12).
5. Keep LOTUS, COCONUT, Natural Products Atlas and KNApSAcK (13–16) in their
   deferred screening/provenance roles. Do not infer supervised labels from membership.

For every further batch, update this document, the owning source documentation
and the complete eligible cohort; preserve original evaluation protections and
all favorable and unfavorable diagnostics.
