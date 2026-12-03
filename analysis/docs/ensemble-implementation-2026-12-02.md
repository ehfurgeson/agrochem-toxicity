# Ensemble cleanup implementation — 2 December 2026

[Presentation view](ensemble-results-2026-12-02.md) ·
[Access guide](../../docs/data/README.md) ·
[Original staged plan](../../docs/ensemble-cleanup-plan-2026-12-02.md).

Implementation base: `feat/plant-response-expansion` at
`4f0b69e346da4840c47f663a43b45ad730af0990`, fourteen commits after `4b7b0d9`.
The initial worktree contained only the user-supplied untracked plan. No branch
switch, commit, remote write, scientific source edit or historical-manifest edit
was required. This report describes working-tree changes; code and data hashes,
not an invented producing commit, identify the new delivery.

## Implemented boundaries and remaining gates

| Gate | Delivered | Remaining requirement |
| --- | --- | --- |
| M1 presentation/access | Three reader routes, dated three-path report, release-bound claim table, real attributed offline example and worked original/scoped trace | Full research tables require authorized transfer; no public archive location was supplied or published. |
| M2 portable evidence | Explicit root/file resolver, product/dependency verification, recursive inventory, traversal and symlink rejection, real source relocation and clean-source clone exercise | Exact full historical replay still needs original code/locks and unresolved historical preparation provenance. Unknown redistribution rights remain unknown. |
| M3 registry/common splits | Task/profile/context registry, strict-v2 explicit acceptance, common full-context selector, protected split checks, no-fit records, cross-lane membership audit | New independent joint plant support and a genuinely reserved cross-task holdout have not appeared through code cleanup. |
| M4 ensemble comparison | Fixed equal means vs single profiles on common saved classifier/oral/aquatic development cases; residual dependence, coverage and conditional group intervals | No fitted convex blend, newly selected frozen operating rule or independent ensemble superiority claim. |
| M5 COCONUT pilot | Long-table join/card adapter and deterministic synthetic contract pilot, with invalid IDs, aliases, missing scores and adverse measurements retained | A real three-path pilot needs frozen model/feature contracts and support, catalog/terms decisions, a declared scenario and protected evaluation. |
| M6 full release/qualification | Explicitly unrun; zero qualified nominations carried forward | Full catalog accounting/inference, exposure-based thresholds and independent evidence are not supplied by this cleanup. |

The implementation follows the plan's presentation/access-first order. The
later research program is gated rather than replaced with fabricated training
support or catalog predictions. Complete synthetic profiles can be selected for
evidence review; this is separate from experimental qualification.

## Changed owners and data locations

Root/component READMEs, the documentation index, architecture, data guide,
readiness pointer and result catalog now lead to the same research map. Historical
reports link back while retaining their dated cohorts. Flat imports, compatibility
exports, source ledgers, raw ChEMBL and cross-component tests remain in place.
[workflows.csv](../../docs/data/workflows.csv) classifies module roles, including
the three different classifier families.

[releases.csv](../../docs/data/releases.csv), [files.csv](../../docs/data/files.csv)
and [dependencies.csv](../../docs/data/dependencies.csv) inventory **82 manifests,
1,642 files and 3,759 path/digest assertions** in the selected recursive scope.
All **785 output assertions** verify. Of the remaining assertions, 125 differ
from current bytes: 82 declared code entries, 9 locks and 34 inputs (33 Python
files and one historical literature-query JSON). This is principally historical
code/environment drift, not a new observed-data correction. Producing commits
are unknown in 77 manifests and remain unknown.

The five initially missing canonical locators were recovered by exact digest
from `340f20a0032e34d1ab4c314546f7a958fcc25c9f` using
[recoveries.csv](../../docs/data/recoveries.csv) and
[recover_release_inputs.py](../recover_release_inputs.py). Original register
findings remain intact; the new local bundle emits an explicit resolver mapping.
No recovered code was imported, ported or executed. Recovery does not reproduce
the historical additional-endpoint fit.

Sibling-path inspection also found `catalog_bulk_screen.py`,
`catalog_hazard_review.py` and `joint_catalog_screen.py` on `feat/import-coverage`,
594 added lines across the three files relative to this base. They are not in
this checkout's maintained code. The sibling's `nice_endpoint_models.py` and
endpoint guide identify the additional-endpoint owner: numeric median-of-distinct
log targets, descriptor/Morgan forests and protected folds. The old endpoint
manifest did not pin that generator's hash, so the branch version is a reviewed
reconstruction lead, not a proven original producing revision.

The model register has **408 profile/context records**, including baselines,
development candidates, historical fits and explicit unsupported plant tasks.
The presentation index has **40 claims** and **three traced source cells**.
The full model outputs remain ignored local bundles; only metadata and the
attributed small source example are new tracked data. Access routes and limits
are documented in the [data guide](../../docs/data/README.md).

## Replay versus inspection

The exact Tier A/B recipe in
[the classifier guide](allelochemical-tier-ab-additions.md#rebuild-commands) ran
through reconciliation, labels, validation, nested primary-joint fitting,
chemistry-only profiles, sensitivity, matched-membership comparison and report
in a fresh `analysis/outputs/ensemble-cleanup-2026-12-02/tier-ab-replay/` root.
Both label ledgers, primary-joint memberships, both complete OOF tables and the
final development summary are byte-identical to Tier A/B v4. Fitted artifacts
were generated by trusted local code; no arbitrary pickle was loaded.

The continuous oral recipe reran against the frozen cohort/reference into
`oral-replay/` and reproduced the stored metrics. The pulegone adapter reran
with pinned XML and both identity snapshots into `pulegone-replay/`. It also ran
from a second source root; its potency CSV was byte-identical to the original:
`5ec8d100c5aa132d9747b93fdeeb2c4e5e42e4bd197dd8aa1a24dbeb97323594`.

A new strict-v2 eugenol release preserved every audit row and admitted no blank
review decision. Its strict inventory records `NO_EXPLICITLY_ACCEPTED_ROWS`.
This does not retract the historically accepted/adopted ratio views.
ECOTOX v8 products and aquatic results were inspected through verified products;
no new aquatic model was fitted. The current historical panel recipe stopped
on the pinned `accepted_plant.py` mismatch. Its saved products remain verified;
source/generator reconstruction requires the matching historical bytes or a
separately versioned curation run. No hash check was weakened to force replay.

The new within-task comparisons consume only saved, hash-verified predictions.
They are retrospective diagnostics, not external tests. The two classifier means
did not beat their better component on macro-F1. Oral/aquatic pooled MAE improved,
but the group intervals do not establish superiority over every component.
[Full comparison](../../docs/data/ensemble-comparison.json).

## Second-folder exercise and checks

The public example reproduces 18 real pulegone slots, 16 fitted IC50s, two missing
cells and zero dose-response targets; every native table cell is checked against
the pinned XML offline. The synthetic integration reproduces five native rows,
three valid exact forms, one evidence-review selection, two held cards and zero
qualified cards. A source export excludes all ignored research inputs and
credentials; a temporary Git commit and clone exercise checks the public files
through Git's actual LF normalization. It is a verification snapshot, not a new
commit in this working repository. Standard-library commands from the root are:

```sh
python3 analysis/bundle_access.py docs/data/example/manifest.json
python3 analysis/cleanup_example.py docs/data/example
python3 analysis/ensemble_review.py docs/data/example/identities.csv \
  docs/data/example/predictions.csv docs/data/example/observations.csv \
  docs/data/example/policy.json /tmp/FRESH_CARDS_OUTPUT
```

Setup used `UV_CACHE_DIR=analysis/.uv-cache` so uv stays in writable workspace
cache storage. Both locks are unchanged. Both projects synced with `--locked`.
Before implementation: **1,078 pipeline tests and 655 analysis tests passed**.
Final checks use the locked environments and the plan's offline commands:

```sh
UV_CACHE_DIR=analysis/.uv-cache uv sync --project pipeline --locked
UV_CACHE_DIR=analysis/.uv-cache uv sync --project analysis --locked
UV_CACHE_DIR=analysis/.uv-cache uv run --project pipeline --locked --offline pytest pipeline/tests -q
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline pytest analysis/tests -q
UV_CACHE_DIR=analysis/.uv-cache uv run --project pipeline --locked --offline ruff check pipeline
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline ruff check analysis
git diff --check
git status --short
```

Final test outcomes and environment/lock hashes are recorded in
[implementation-audit.json](../../docs/data/implementation-audit.json).
Tests cover relocation/missing/hash mismatch, path escapes and duplicate
basenames, unit/direction/context joins, absent comparator scores, model-only
records, measured/predicted conflicts and bounds, native catalog accounting,
protected group overlap, explicit plant acceptance and full context isolation.
The existing cross-component pipeline regressions remain in the full suite.

Detailed local before/after, replay, inventory, branch-recovery, clone and
relocation logs are preserved under
`analysis/outputs/ensemble-cleanup-2026-12-02/checks/`. They are ignored local
records, not public download assets. The delivered report/data hashes are frozen
in [delivery-manifest.json](../../docs/data/delivery-manifest.json).

The researcher still owns the intended plant/field context, acceptable crop
injury, required non-target exposures and thresholds, false-omission tolerance,
independent evaluation cohort and experimental review budget. The exploratory
access/presentation delivery does not make those decisions implicitly.
