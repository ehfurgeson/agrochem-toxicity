# Professor presentation: herbicides and natural compounds

[PCA and UMAP exploration of Model 1 and Model 2](docs/dimensionality-reduction.md)
provides class-colored fingerprint, descriptor and combined-feature plots, with
interactive exports and a reproducible command using the accepted local cohorts.

## December research map and portable examples

[See the results](docs/ensemble-results-2026-12-02.md),
[explore release/model tables](../docs/data/README.md), or run the standard-library
example from the repository root:

```sh
python3 analysis/cleanup_example.py docs/data/example
```

The [implementation audit](docs/ensemble-implementation-2026-12-02.md) distinguishes
artifact inspection, source replay and new development diagnostics. No module or
historical release was relocated. Full classifier reproduction remains in
[the Tier A/B guide](docs/allelochemical-tier-ab-additions.md#rebuild-commands).
New source publication should use the explicit-acceptance path:

```sh
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/plant_evidence_release.py REVIEW.json SNAPSHOT_ROOT NEW_RELEASE --strict
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/plant_task_inventory.py --release NEW_RELEASE --output NEW_INVENTORY --strict
```

For one completely specified context, pass `--context CONTEXT.json` to
`plant_splits.py` alongside `--species`, `--endpoint` and `--folds`.
The JSON must contain every `plant_context.CONTEXT_V2` field as reviewed,
nonblank native text. Do not fill unknown cultivar, medium or control with an
invented value to pass the check. `plant_benchmark.py` consumes the context and
its digest from the frozen split. V2 requires explicit accepted rows and reports
infeasible support without fallback. Omitting the new options keeps the
historical-v1 workflow available for dated cohort reproduction.
New abstention policy JSON should set `protocol_version: 2`; it withholds
qualification without an actual development-membership audit.
`plant_abstention.py --development-membership MEMBERSHIP.json` audits actual
full-key, chemistry-group and study intersections before evaluating a purported
independent test; the JSON is an array of development memberships.

Use `ensemble_review.py IDENTITIES.csv PREDICTIONS.csv OBSERVATIONS.csv POLICY.json
NEW_OUTPUT` for the explicit long-table contract. The policy must declare all
required axes, directions, context and a review budget. It cannot qualify
experimental candidates. The [dictionary](../docs/data/dictionary.md) defines
native accounting, missingness and the observed/predicted boundary.


Maintained research workflows explore molecular traits, toxicity-evidence
availability and structural classification in a purposive compound selection.
[Findings](FINDINGS.md) preserves dated results; the [module map](../docs/architecture.md)
explains ownership. These analyses support toxicity-profile comparisons and
safer bioherbicide discovery; structural selection classification does not establish
herbicidal activity or protein binding.

Latest review: [user-adopted independent evidence decisions](docs/independent-evidence-review.md),
with scoped confirmed views and explicit held/excluded queues.
The [historical human review workflow](docs/human-review.md) preserves
versioned approvals, policy-specific activity readiness and reviewed-cohort models.
The [5 November verification release](docs/verification-release.md) preserves the
identity hold and earlier source checks.

The [plant potency source view](docs/plant-potency.md) retains ECOTOX
EC50/IC50/ED50 reports separately from fixed-dose percent responses.

## Quickstart

Requires Python 3.12+ and `uv`. All commands here run from the repository root:

```bash
uv sync --project analysis --locked
uv run --project analysis pytest analysis/tests -q
uv run --project analysis ruff check analysis
```

The locked environment installs sibling `pipeline/` as an editable dependency.
Setup may download dependencies; tests use synthetic inputs without research caches.

For a local research bundle (absent from a fresh clone):

```bash
uv run --project analysis python analysis/rebuild.py --source experiments/data --output analysis/data
uv run --project analysis marimo run analysis/professor_notebook.py
```

Use a fresh `--output` directory for comparison runs; set `AGROTOX_ANALYSIS_DATA`
to that prepared directory before opening the notebook. Cached rebuilds do not
fetch data or require API keys. See [input requirements](../docs/data.md).

Choose a guide: [cached rebuild and presentation](docs/cached-analysis.md),
[structural screening and labels](docs/structural-screening.md),
[diagnostics and assay review](docs/diagnostics-review.md), or the
[researcher label guide](docs/label_review_guide.md). The
[deeper assay-review assessment](docs/deeper-assay-review.md) connects the local
study-level review package to dietary triage and the remaining activity-label needs.
See the [result inventory](../docs/results.md) for frozen local runs.

The [professor follow-up notebook](../notes/notebooks/findings.py)
explains the halogen diagnostics, matched raw Morgan logistic/forest comparisons,
and dietary-comparator review pilot. It reads the local frozen model, dietary review/triage and deeper-review audit
bundles; it does not fit models or assign biological labels:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis marimo run notes/notebooks/findings.py
```

The opening is a concise three-part results walkthrough: halogen prevalence,
matched formula/fingerprint performance, and biological-verification priorities.
Graphs show the group counts and verified frozen AUROC/balanced accuracy on a
shared 0–1 scale. Verification instructions and detailed methods/audits follow;
the [full checklist](docs/verification-checklist.md) covers human source review.
The [200-compound update](docs/compound_sources.md#expanded-user-verified-dietary-list--2026-11-05)
adds user-reported benign dietary comparators, audited identities/overlaps and
section 6.1; the old 40-compound triage remains a historical pilot.
Data-loading and metric-validation cells precede the graphs, so the opening also
runs in source order. After updating an already-open session, restart its kernel
and run all cells to clear stale execution state. In an editor that still reports
duplicate definitions after cells were moved, close and reopen the notebook from
disk; restarting a kernel alone does not remove stale editor cells. The bundle
loader owns `frozen_bundle_integrity` once; the final table only reads it.
No model is refitted.
The notebook is now saved under
`findings.py`; its former filename was `professor_followup.py`.

Its local `findings.html` sibling is a static reading copy. See the
[diagnostic contract](docs/diagnostics-review.md#professor-follow-up-halogens-and-raw-fingerprints)
and [candidate review contract](docs/compound_sources.md#dietary-comparator-review-pilot--2026-11-04)
for reproduction commands and required human decisions. The
[preliminary automated triage](docs/dietary-triage.md) prioritizes the 40-candidate
worksheet using saved PubChem/CFR evidence, explicit rules and unadjudicated text
leads; it does not assign safety or plant-inactivity labels.

The [weekly research pilots](docs/weekly-pilots.md) add a conservative cached EPA
rat oral LD50 comparison alongside literature review and model-readiness work.

## ChEMBL publication page provenance

`plant_evidence_experiments.chembl_rows` reads complete publication series in
numeric offset order. Inconsistent offsets or totals, duplicate activity IDs,
and rows assigned to another publication fail the import. Each audit record,
experimental response and separate potency record identifies its activity page
and JSON row index and records the SHA-256 of those page bytes.

Run the focused checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_evidence_experiments.py -q`.

## Reviewed plant evidence releases

`plant_evidence_release.py` verifies local source snapshots and publishes a
versioned observation table with a row-level audit and disposition ledger.
Reported root lengths can use an explicitly located, same-unit control mean.
See the [plant evidence contract](docs/plant-evidence-contract.md) for the
review JSON requirements and pilot decision. Run the focused checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_evidence_release.py -q`.

## Primary monoterpene tables

`plant_primary_tables.py` prepares a reviewed draft from a versioned primary
paper snapshot and cached chemical identities. It accounts for every cell
in both treatment tables, including control references. See the
[source review](docs/plant-primary-table-review.md).
Run the focused checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_primary_tables.py -q`.

## Scientific literature acquisition

`plant_literature.py` discovers publications with PubMed and Europe PMC,
reconciles identifiers, and retrieves versioned open-access full text.
It preserves native tables and methods in a separate review bundle.
See the [literature workflow](docs/plant-literature.md) for cache replay,
source licensing and evidence outputs. Run the focused checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_literature.py -q`.

`plant_literature_review.py` converts explicit source-cell decisions into
reviewed release inputs. The biochar study adapter demonstrates complete
dish-level accounting and matched water controls. Run the focused checks
with `uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_literature_review.py tests/test_plant_literature_biochar.py -q`.

The [November 25 allelopathy pass](docs/allelopathy-model-evidence-2026-11-25.md) adds a reviewed
plant release and a separate endpoint-specific toxicity ledger for exact-structure joins.
The [Daphnia benchmark](docs/allelopathy-model-evidence-2026-11-25.md#protected-daphnia-benchmark)
uses the cached EPA bulk archive and a reserved primary study.

## Protected plant evaluation splits

`plant_splits.py RELEASE OUTPUT --species SPECIES --endpoint ENDPOINT`
verifies the reviewed evidence release and freezes deterministic fold
memberships in `split_manifest.csv`. The manifest records support,
cross-axis overlap and infeasible protocols. Run the focused checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_splits.py -q`.

## Frozen quantitative plant benchmarks

`plant_benchmark.py RELEASE SPLITS OUTPUT --protocol PROTOCOL` compares
median, dose-only ridge and a chemistry model chosen on grouped development
folds. It reports paired outer-test MAE, group intervals and applicability
diagnostics for one compatible exposure context. Run the focused checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_benchmark.py -q`.

## Plant inactivity validation

`plant_abstention.py POLICY PREDICTIONS OUTPUT` writes a validation report
from a frozen rule and separately reviewed held-out labels. The report
distinguishes false omission from false negatives, quantifies abstention
and withholds high-confidence inactivity when support is inadequate.
See the [validation contract](docs/plant-abstention.md). Run the focused
checks with
`uv run --directory analysis --locked python -X utf8 -m pytest tests/test_plant_abstention.py -q`.

## Detailed guide links

- [Plant response expansion and protected comparisons](docs/plant-response-modeling.md)

Former section anchors are retained below for existing bookmarks.

## Structural evaluation ordering

See [Structural evaluation ordering](docs/structural-screening.md#structural-evaluation-ordering).

## Open the marimo notebook

See [Open the marimo notebook](docs/cached-analysis.md#open-the-marimo-notebook).

## Environment and cached rebuild

See [Environment and cached rebuild](docs/cached-analysis.md#environment-and-cached-rebuild).

## Endpoints and evidence classes

See [Endpoints and evidence classes](docs/cached-analysis.md#endpoints-and-evidence-classes).

## Trait flags and denominators

See [Trait flags and denominators](docs/cached-analysis.md#trait-flags-and-denominators).

## Distributions and comparisons

See [Distributions and comparisons](docs/cached-analysis.md#distributions-and-comparisons).

## Classifiers

See [Classifiers](docs/cached-analysis.md#classifiers).

## Outputs and checks

See [Outputs and checks](docs/cached-analysis.md#outputs-and-checks).

## Presentation views

See [Presentation views](docs/cached-analysis.md#presentation-views).

## Structural analysis environment

See [Structural analysis environment](docs/structural-screening.md#structural-analysis-environment).

## Formula composition

See [Formula composition](docs/structural-screening.md#formula-composition).

## Structural screening descriptors

See [Structural screening descriptors](docs/structural-screening.md#structural-screening-descriptors).

## Reviewed compound labels

See [Reviewed compound labels](docs/structural-screening.md#reviewed-compound-labels).

## Scaffold-held-out structural models

See [Scaffold-held-out structural models](docs/structural-screening.md#scaffold-held-out-structural-models).

## Offline structural screening workflow

See [Offline structural screening workflow](docs/structural-screening.md#offline-structural-screening-workflow).

## Complete formula identity checks

See [Complete formula identity checks](docs/structural-screening.md#complete-formula-identity-checks).

## Compound expansion sources

See [Compound expansion sources](docs/structural-screening.md#compound-expansion-sources).

## Structural stress diagnostics

See [Structural stress diagnostics](docs/diagnostics-review.md#structural-stress-diagnostics).

## Frozen assay review exports

See [Frozen assay review exports](docs/diagnostics-review.md#frozen-assay-review-exports).

## Researcher label handoff

See [Researcher label handoff](docs/structural-screening.md#researcher-label-handoff).

## Structural feature-block ablations

See [Structural feature-block ablations](docs/diagnostics-review.md#structural-feature-block-ablations).

## Nested structural regularization experiments

See [Nested structural regularization experiments](docs/diagnostics-review.md#nested-structural-regularization-experiments).

Separate source-first experimental and external-model evidence uses the
[A/B collection and evaluation protocol](docs/modeled-evidence.md). This workflow
keeps provisional bulk identities and teacher estimates apart from accepted labels.

For a local experimental reading/exploration notebook (when the ignored scientific
bundles and notebook are available):

```bash
uv run --project analysis --locked --offline marimo edit notes/notebooks/evidence_experiments.py
```

The notebook starts with compound counts for both tracks, then uses F1-first
scores, class-specific logistic weights and forest OOB permutation importance.
It distinguishes stability from statistical significance. The maintained
[same-target OOB command](docs/modeled-evidence.md#same-target-forest-oob-exploration)
rebuilds the additional diagnostic bundle; the notebook itself stays untracked.

The [current Model 1 expansion](docs/model1-data-expansion-progress.md)
uses source-based policy v5 and adds 23 ChEMBL positive memberships after the
PPIS, Sukhoverkov, Duke and asparagus batches: 262 positives /
634 commercial comparators, with 734 feature-supported fitted structures. Source-supported unresolved claims
remain accepted separately; model scores do not filter data. Model 2 stays frozen.

The [PyCaret Model 1 benchmark](docs/pycaret-model1.md) compares six feature sets,
then ten model families on protected original folds, with a formula-only follow-up
and three-series comparison chart. It uses a separate locked environment and
preserves the accepted cohort and existing candidate. Linear SVM diagnostics
record coefficients, calibration effects and interpretable margin contributions.

The [allelochemical classification workflow](docs/allelochemical-classification.md)
builds separate evidence-ledger targets for the two compound-membership tasks;
historical biological labels and toxicity models remain unchanged.

The [verified book-table importer](docs/model1-data-expansion-progress.md#reproducible-book-import-checkpoint)
reproduces the historical reviewed-table release of 144 positives and 89 commercial
comparators with full-key deduplication, source and identity audits, and a
fixed-profile refit. It preserves newer cumulative policies when reused. Identity
reviews, user skips and source names remain explicit.

To reuse the existing reviews for the two membership targets, run
`allelochemical_reconcile.py` before constructing the labels. The
[current reconciliation commands and per-record hold audits](docs/allelochemical-classification.md#reviewed-evidence-reconciliation-policy-v2)
supersede the initial unassessed-import preflight counts.

For the accepted 53-positive cohorts, see
[provenance-aware allelochemical model development](docs/allelochemical-model-development.md):
matched structure baselines, nested grouped calibration and screening, preserved
source-transfer stress, policy sensitivities and explicit unrun qualification.

[User-selected Tier A/B additions](docs/allelochemical-tier-ab-additions.md) now
supply 24 new strict-policy positives and reinforce 14 existing positives.
Updated models use 77/60 and 77/189 positive/negative cohorts, with explicit
identity holds and matched training-membership comparisons.
