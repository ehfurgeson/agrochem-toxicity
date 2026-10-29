# Professor presentation: herbicides and natural compounds

This analysis uses the public `agrotox` pipeline to explore molecular traits
and toxicity-evidence availability in a purposive compound selection. Reviewed
analysis scripts and their tests are committed; raw caches, generated tables,
logs, and local preparation material remain ignored.

## Structural evaluation ordering

`structure_models.evaluate` sorts eligible unique canonical structures before
splitting or fitting. Reordering the same compound records preserves the model
report, scaffold assignments, probabilities and exported out-of-fold row order
in the same locked environment. When several compound IDs share a structure,
the lexicographically smallest ID represents it; conflicting known target
labels still raise `ValueError`. Alias records must contain consistent chemistry.
This does not make different dependency versions numerically identical or
normalize tautomers, salt parents or stereoisomers.

Run the focused checks with
`uv run --project analysis pytest analysis/tests/test_structure_models.py -q`.

## Open the marimo notebook

The prepared local data is ready for the presentation:

```bash
uv run --project analysis marimo run analysis/professor_notebook.py
```

For editing, replace `run` with `edit`. The notebook starts with all seven
primary endpoint availability distributions, followed by molecular weight,
XLogP, polarity, complexity, evidence coverage, and classifier accuracy versus
baseline. Source, extra-trait, and observation selectors support exploration.
Actual toxicity observations are shown with study context; chronic doses are
not pooled without comparable context.

To capture a shareable snapshot of the current view:

```bash
uv run --project analysis marimo export html analysis/professor_notebook.py -o analysis/outputs/professor_presentation.html
```

The local HTML export is already generated. It captures the default view;
Python-backed controls require the live app. See the
[marimo export guide](https://docs.marimo.io/guides/exporting/static_html/).
The HTML includes the displayed data, so share the intended prepared selection.
Exports, session state, input data, and source experiments remain ignored.
Use `AGROTOX_ANALYSIS_DATA` to select another prepared product directory.

## Environment and cached rebuild

Run from the repository root:

```bash
uv sync --project analysis --locked
uv run --project analysis python analysis/rebuild.py --source experiments/data
```

The locked analysis environment installs the pipeline from `../pipeline` plus
marimo and Altair. `--source` can be any existing selection and raw-cache root;
there is no dependency on experiment Python files. Products are written into
ignored `analysis/data/` by default, outside the source directory. Source files
are read only. The rebuild never fetches missing descriptors or API records;
absent cached descriptors stay missing, and missing approved EPA caches raise.

Required source inputs are `compounds.csv`, `compound_classes.csv`, validated
PubChem caches, and optionally `epa_identity_crosswalk.parquet` with raw EPA
hazard caches. Cached computed descriptors, ToxCast coverage, and property
coverage enrich the traits when present. The existing local preparation scripts
and curated provenance in `notes/` stay outside the tracked presentation code.

The rebuild runs trait assembly, source coverage, distributions, comparisons,
and models, then writes `data/manifest.json` with input/code/output hashes and
an explicit EPA-availability state. PubChem-only rebuilds are supported in a
clean output directory. No API key is needed for cached analysis.

## Endpoints and evidence classes

The experiments load `pipeline/examples/endpoints.yaml`, covering all seven
types through eight named policies:

| Policy | Endpoint | Context |
|---|---|---|
| `mammal_oral_ld50` | LD50 | Mammal, oral, mg/kg |
| `fish_lc50` | LC50 | Broad fish availability, mg/L |
| `trout_lc50_96h` | LC50 | Rainbow trout, 96 hours, mg/L |
| `daphnia_ec50_48h` | EC50 | Daphnia magna, 48 hours, mg/L |
| `mammal_oral_noael_daily` | NOAEL | Mammal, oral, mg/kg-day |
| `mammal_oral_loael_daily` | LOAEL | Mammal, oral, mg/kg-day |
| `mammal_oral_bmd_daily` | BMD | Mammal, oral, mg/kg-day |
| `mammal_oral_bmdl_daily` | BMDL | Mammal, oral, mg/kg-day |

EPA measurements are rebuilt from selected raw caches through
`agrotox.epa_workflow.build_epa_hazard_offline`; legacy processed experiment
hazard tables are never analysis inputs. Source eligibility requires an explicit
experimental mark. BMD/BMDL remain **model-derived points of departure from that
evidence**, distinct from stored TEST predictions. Normalized study-level values
retain units, qualifiers, study context, provenance, and review reasons.

Chronic example policies count availability only: no heterogeneous chronic doses
are pooled into potency medians. Their summary medians remain null unless a
custom potency policy supplies the context required by the pipeline.
PubChem prose extraction remains acute-only. Its chronic zeros describe parser
coverage, not absence of chronic evidence. PubChem annotations are not all
independently verified as experimental. TEST predictions remain in their own
table and do not enter these distributions or classifiers.

## Trait flags and denominators

Both sources' coverage reports retain the full selected compound universe,
including unresolved identities and those awaiting EPA review. Audits explain
why a compound has no extracted match; coverage zero never implies no hazard.

The trait table preserves every selected compound and provides:

- `has_pubchem_<policy>`: evidence extracted from the PubChem cache.
- `has_epa_<policy>`: eligible evidence extracted from the EPA hazard cache.
- `has_<policy>`: the union of those source flags, replacing the earlier
  PubChem-only meaning of this prefix.

A source flag is one for a match, zero for an assessed source with no match,
and null when the identity/retrieval is unavailable. A union is one if either
source matches, zero only if both sources were assessed without a match, and
otherwise null. Empty retrieved EPA responses are assessed; unapproved identities
are not. Source-specific flags and audits must accompany interpretation.

Other traits retain computed PubChem descriptors (mass, XLogP, TPSA, hydrogen-bond
counts, complexity, etc.), PubChem extraction counts, ToxCast assay activity,
and EPA hazard/property counts. Missing optional traits remain missing.

## Distributions and comparisons

The distribution and comparison scripts retain numeric traits and every endpoint flag, including all-null and
all-zero flags. Output kinds separate `molecular_property`,
`endpoint_availability`, `study_coverage`, and `assay_activity`.

Availability distributions describe binary evidence indicators, not toxicity
doses or concentrations. Each group has explicit present/missing counts. Missing
groups yield null estimates and console `NA`, not zero or exceptions. Group
comparisons report median differences, percentile bootstrap intervals,
unadjusted permutation p-values, and the probability that a value from the
herbicide group exceeds one from the natural-product group (AUC).

The selection is purposive, not representative. Multiple unadjusted tests and
sparse endpoints cannot establish general population differences, causation,
or safety. ToxCast fractions also depend on which assays tested each compound;
a shared-assay analysis is needed to investigate that confounding.

## Classifiers

Descriptors predict group membership, PubChem study coverage, or each
source-specific/combined endpoint availability flag. Endpoint flags are labels,
never predictor features. Missing labels are excluded rather than imputed to
zero. Training-fold median imputation and scaling are applied to held-out
compounds using the training parameters.

Five-fold validation requires at least five examples of each class. Other
targets retain a row with `insufficient_class_support`, null accuracy, and no
fitted weights. This includes absent BMD and sparse BMDL in the current caches.
Reported coefficients are full-sample descriptive fits for evaluated targets;
the models predict evidence availability, not endpoint doses or safety.

## Outputs and checks

| Output under `data/` | Contents |
|---|---|
| `epa_analysis/*.parquet` | Eleven current EPA evidence, coverage, audit, review, and summary tables, each with a dependency sidecar |
| `epa_endpoint_coverage.csv` | Source-specific counts with equal full-selection denominators |
| `compound_traits.parquet`, `.csv` | Wide traits with source-specific and combined endpoint flags |
| `traits.parquet`, `traits_long.parquet` | Existing compatibility exports; the long-form value column is text |
| `distributions.csv` | Per-group numeric summaries and availability distributions |
| `comparison.csv` | Group differences with sample counts, intervals, p-values, and AUC |
| `classifiers.csv` | Target counts, class balance, status, accuracy, and fitted weights |

Older `epa_hazard_comparison.*` and raw-ingestion products may still exist;
current endpoint consumers rebuild from raw caches instead of using them.
`FINDINGS.md` records a dated cached-run checkpoint.
Generated outputs stay local and must be refreshed after pipeline changes.

From the repository root:

```bash
pipeline/.venv/bin/python -m pytest pipeline/tests/test_experiment_endpoints.py pipeline/tests/test_experiment_distributions.py pipeline/tests/test_experiment_models.py -q
pipeline/.venv/bin/python -m pytest pipeline/tests -q
```

Tests use synthetic data and injected descriptor values. They verify raw-cache
rebuilding, all-seven-endpoint availability, null/zero distinctions, sparse
summaries, and valid classifier preprocessing without live API calls.

## Presentation views

The presentation helpers order the seven primary endpoints before chemical
traits. Endpoint charts show evidence found, no extracted match, and unassessed
states as shares of the full selected group. Actual toxicity observations retain
their units and study context; the presentation does not pool chronic doses.
Molecular distributions use empirical CDFs normalized within each group, with
finite-value sample sizes in tooltips. Classifier charts show held-out accuracy
beside the majority-class baseline rather than treating raw accuracy as skill.
Prepared product hashes are checked before presenting; changed results require
a rebuild. Source code for these views is in `presentation.py`.

## Structural analysis environment

The locked analysis environment includes RDKit (SMILES chemistry, Morgan
fingerprints and the bundled Ertl SA scorer) and scikit-learn (fold-local
preprocessing, PCA and regularized classification). These dependencies belong
to analysis; cached toxicity retrieval keeps its existing environment.
Run `uv sync --project analysis --locked` from the root, then
`uv run --project analysis pytest analysis/tests/test_structure_environment.py -q`.

## Formula composition

`formula.formula_features` returns distinct element count, total atom count,
counts and fractions for C/H/N/O/P/S/F/Cl/Br/I/B/Si, and other-atom count.
Only complete flat neutral formulas are accepted, including repeated tokens.
Missing formulas have `missing` status; invalid symbols, charges, isotopes,
groups and hydrate notation have `unsupported` status and all-null features.
Unsupported inputs are retained for review. Formula describes composition;
isomers can share every formula feature.
Run `uv run --project analysis pytest analysis/tests/test_formula.py -q`.

## Structural screening descriptors

`structure.structure_features(smiles)` derives formula composition, RDKit
molecular weight, Crippen logP, TPSA, donors/acceptors, rotatable bonds, rings,
fraction sp3, a radius-2 2048-bit chiral Morgan fingerprint, canonical SMILES,
InChIKey, Murcko scaffold and bundled Ertl synthetic accessibility (1 easy–10
hard). Identity strings are audit keys, never numeric predictors.
Single-component carbon structures are supported; missing/invalid SMILES,
mixtures, radicals and unsupported chemistry retain status and null features.
No largest-fragment selection or salt neutralization is implicit.

`screening_rules` counts Lipinski violations (MW >500, logP >5, HBD >5,
HBA >10) and **Tice-inspired proxy** violations (MW outside 150–500, logP
>3.5, HBD >3, HBA outside 2–12, rotatable bonds >12). Boundaries are inclusive.
These use RDKit definitions, not the original paper's descriptor calculators.
The proxy ranges follow the primary [2022 screening study](https://www.mdpi.com/2073-4395/12/7/1635);
see [Tice's original paper](https://doi.org/10.1002/1526-4998(200101)57:1%3C3::AID-PS269%3E3.0.CO;2-6).
They are descriptors, not activity labels, safety tests or hard filters.
Run `uv run --project analysis pytest analysis/tests/test_structure.py -q`.

## Reviewed compound labels

`labels.attach_labels(compounds, labels)` validates independent natural-origin
and herbicidal-activity records keyed by unique `compound_id`. Optional CSV
fields are `natural_origin` (`natural`, `synthetic`, `unknown`),
`origin_reference`, `herbicidal_activity` (`active`, `inactive`, `unknown`),
`activity_reference`, `activity_context`, and `activity_policy`.
Known origin needs a citation. Known activity needs a citation, assay context
(species, dose, duration and endpoint) and a shared reviewed policy identifier.
A negative means experimentally inactive under that policy, not universally
nonherbicidal. Missing/unknown labels remain null. Natural means documented
natural occurrence, independent of manufacturing route.

Unknown fields, orphan/duplicate IDs, invalid values, conflicting labels for
identical structures and mixed activity policies raise `ValueError`. References
are required text; the validator does not verify their scientific conclusions.
Selection membership is a separate diagnostic target; no selection category
supplies activity or origin ground truth automatically.
Run `uv run --project analysis pytest analysis/tests/test_labels.py -q`.

## Scaffold-held-out structural models

`structure_models.evaluate(rows, target, representation)` compares `formula`,
`descriptors`, `morgan`, and `combined` chemistry representations. Formula-only
models test whether elemental composition helps discriminate the selected
groups; they still need valid structures for scaffold assignment.
The estimator uses training-fold median imputation, training-constant removal,
standardization, PCA retaining 95% training variance, and L2 logistic regression
(C=1, balanced class weights). All settings are fixed in advance. No toxicity,
availability flag, ID, source or group label enters the predictor matrix.

Deterministic five-fold stratified group validation keeps each Murcko scaffold
in one fold. Identical canonical structures count once per target; conflicting
targets raise `ValueError`. Missing labels and unusable structures are excluded
with counts. Each class needs five compounds and five scaffold groups, and each
actual train/test partition must contain both classes. Otherwise results retain
an explicit support status, null metrics and no fitted model. Constant training
features yield `no_training_variation`; invalid configurations raise `ValueError`.

Results include out-of-fold predictions, confusion counts, balanced accuracy,
ROC-AUC, average precision, precision/recall, accuracy and a majority baseline
fitted independently in each fold. A separate full-sample estimator is available
only after evaluation succeeds. Its scores are exploratory and uncalibrated;
no model-selection search, external validation or reliable performance claim
is implied. Scaffold partitions are stricter than the old random splits, but
are not proof of prospective generalization.
Run `uv run --project analysis pytest analysis/tests/test_structure_models.py -q`.

## Offline structural screening workflow

Run independently of the toxicity presentation, using a fresh output directory:

```bash
uv run --project analysis python analysis/screen.py \
  --compounds analysis/data/compound_traits.parquet \
  --output analysis/outputs/structure-review
```

Inputs may be CSV or Parquet and require unique nonempty `compound_id` values.
SMILES is read from `canonical_smiles`, `smiles`, or `connectivity_smiles` in
that priority order. `chemical_group` supplies only the selection diagnostic.
Optional `molecular_formula` and `inchikey` are checked against derived chemistry;
conflicts get `identity_mismatch` and are excluded from modeling but retained in
exports. Formula model predictors use the formula derived from SMILES, ensuring
consistent features across cached and new compounds. Missing cached descriptors
are not needed; all chemical predictors are computed locally.

Add `--labels reviewed_labels.csv` to evaluate reviewed activity and origin.
Use the generated `label_review_template.csv` as the schema, preserving existing
reviewed records separately (the template is intentionally all unknown).
Add `--candidates natural_candidates.csv` for new compounds with their own IDs
and SMILES. Candidate scores use only reviewed activity models, never selection
models. Scoring requires successful scaffold validation but is still exploratory;
no automated “performs well” threshold or deployment approval is implied.
Identical labeled structures get `already_labeled_structure`. Scores include
maximum training Morgan Tanimoto similarity and whether the scaffold was seen;
these are context indicators, not validated applicability cutoffs. Invalid or
unsupported candidates and unavailable activity models produce explicit status
rows with null probabilities. Candidate IDs must be disjoint from training IDs.

Products under `--output`:

| File | Contract |
|---|---|
| `structural_features.parquet`, `.csv` | Every input compound, status, identity checks, structural features and labels; fingerprint list in Parquet only |
| `structure_models.csv` | Twelve target/representation reports, including unsupported targets |
| `out_of_fold.csv` | Held-out predictions, labels, scaffold, fold and fold-specific baseline |
| `label_review_template.csv` | Unknown-label review worksheet keyed by compound ID |
| `candidate_features.parquet` | Every candidate and computed features, when candidates are supplied |
| `candidate_scores.csv` | Candidate/representation activity scores or explicit blocked states |
| `manifest.json` | Input/code/lock/product hashes, package versions, settings and reports |

The command never fetches data. It rejects nonempty output directories and
output ancestors of input paths with `ValueError`, preventing stale products or
source overwrites. Inputs and the existing presentation outputs remain intact.
Run `uv run --project analysis pytest analysis/tests/test_screen.py -q`.

## Complete formula identity checks

`formula_composition` preserves every parsed element in a canonical audit string.
Formula identity comparison uses that string, including uncommon elements, rather
than the reduced numerical feature vector. This distinguishes Ge from Sn even
though both contribute to the same `other_atom_count` predictor. Equivalent
repeated tokens compare equally. The audit string never enters model features.
Run `uv run --project analysis pytest analysis/tests/test_screen.py -q`.

## Compound expansion sources

[Compound expansion evidence](docs/compound_sources.md) records checked
acquisition routes for HRAC/WSSA herbicides, COCONUT, LOTUS and KNApSAcK natural
products, plus ChEMBL/PubChem plant-bioactivity leads for real positive/negative
labels. Database occurrence and herbicidal activity stay separate. Broad
natural-product ingestion remains deferred until reviewed activity labels and
independent validation support meaningful screening.

## Structural stress diagnostics

`stress.stress(rows, target = "selection_target", permutations = 20)` compares
all four representations on the same formula-eligible, labeled, deduplicated
cohort. It retains five-fold reports, three-/ten-fold sensitivity reports,
reports after omitting the largest scaffold group, and fixed-seed shuffled-label
controls. The largest group uses a lexicographic tie break. Permutations preserve
class counts, use identical shuffled labels across representations and refit the
complete preprocessing/model pipeline. Each diagnostic retains support failures
and null metrics; failed controls are never silently discarded.

These are exploratory checks, not a hyperparameter search, independent external
validation or a significance test. Selection targets describe curation, not
herbicidal activity. Omitting a scaffold changes the evaluated population; it
does not measure performance on that omitted group. Shuffled-label variability
is descriptive, and twenty permutations are a small control set.

Use an existing `screen.py` feature export to run the offline command:

```bash
uv run --project analysis python analysis/stress.py --features analysis/outputs/structure/structural_features.parquet --output analysis/outputs/structure-stress --permutations 20
```

The fresh output directory contains `stress_models.csv` and `manifest.json`
with exact input/code/lock/output hashes, package versions and control seeds.
Unknown targets and permutation counts outside integer 0–1000 raise `ValueError`;
nonempty output directories and outputs containing the input are rejected.
Run the focused checks with
`uv run --project analysis pytest analysis/tests/test_stress.py -q`.

## Frozen assay review exports

`review_assays.run(snapshots, output)` rebuilds review material from the frozen
`raw/chembl/*.json` bundles written by `agrotox.chembl.fetch_assay`. It operates
entirely offline and validates all inputs before writing products. No scratch
script or generated intermediate table is required.

```bash
uv run --project analysis python analysis/review_assays.py --snapshots analysis/outputs/chembl-2026-10-28 --output analysis/outputs/chembl-review-2026-10-29-final
```

Use a fresh output directory on subsequent runs. Snapshot and output roots must
be separate, with neither containing the other. Existing nonempty outputs,
missing snapshot files, invalid source/assay/document identities, non-UTC retrieval
times, inconsistent page offsets/counts, duplicate activity IDs, mixed database
versions and conflicting source SMILES raise `ValueError` before any products
are written. Malformed JSON and nonfinite numbers are rejected. File access
errors propagate; concurrent source/output writers are not supported.

| Product | Contents |
|---|---|
| `activity_review.csv` | Every activity, source value/qualifier, assay/publication context, database version, retrieval time, raw snapshot path/hash and complete `raw_activity_json` |
| `candidates.csv` | One row per source molecule ID, with its supplied canonical SMILES |
| `label_review_template.csv` | Full label schema with activity and natural origin set to unknown and reference/context/policy fields blank |
| `manifest.json` | Exact consumed input, code, dependency-lock and product hashes, database version and row/missing-structure counts |

Review rows sort by activity ID; candidates sort by molecule ID. Repeated
measurements are retained. For a given molecule ID, a missing SMILES can be
filled from a consistent nonempty source record; conflicting nonempty strings
require explicit reconciliation. Separate molecule IDs are not merged on the
basis of identical structures. Missing or invalid SMILES remain review
candidates; chemistry validation occurs in `screen.py`. Empty assays retain
header-only exports and explicit zero counts.

CSV blanks represent missing selected fields; `raw_activity_json` preserves the
original record's nulls, types and unknown fields. The saved raw bundle and hash
retain the complete source assay/document metadata. No endpoint/unit conversion,
qualifier interpretation or active/inactive label assignment is performed.
The candidate list can be passed to `screen.py --candidates`; the worksheet is
usable with `--labels` only for the matching compound IDs and remains all unknown
until reviewed. These exports do not establish biological comparability.

Run the focused checks with
`uv run --project analysis pytest analysis/tests/test_review_assays.py -q`.

## Researcher label handoff

The [compound label research guide](docs/label_review_guide.md) explains the
154-compound ChEMBL worksheet, independent origin/activity labels, required
citations and assay context, policy decisions, conflicting outcomes and schema
validation. It maps each label row to frozen measurements and structures and
provides a compound-by-compound research workflow. The local handoff pack under
`analysis/outputs/chembl-researcher-handoff-2026-10-29/` contains evidence packets,
a navigation index, an unchanged working label copy, an observation-level log
and an unapproved policy draft. It supplies research context without assigning
scientific labels or changing the frozen template.

## Structural feature-block ablations

`ablations.ablate(rows, target = "selection_target")` compares nine predeclared
feature/preprocessing profiles on one formula-eligible, deduplicated cohort with
complete finite chemistry. The four original PCA baselines are accompanied by
formula + descriptors, formula + Morgan, combined with formula outside PCA,
combined with formula/descriptors outside fingerprint-only PCA, and formula +
Morgan with formula outside fingerprint PCA. Preserved features are standardized
individually; each projected block removes training constants, standardizes and
retains 95% training variance using PCA. Logistic regression remains L2,
class-balanced, C=1. No imputation or production-model replacement occurs.

All profiles share the same five scaffold folds, seed and compound order.
Missing targets, unsupported formulas and unusable structures are excluded from
the common cohort. Duplicate identities count once; conflicting targets and
invalid/duplicate IDs raise `ValueError`. Missing predictor values raise
`ValueError` rather than being filled. Class/scaffold support failures retain
null metric rows; a projected block lacking training variation retains
`no_training_variation`, without partial predictions. Raw preserved features
can include training constants, which scale to zero. There is no full-data fit.

```bash
uv run --project analysis python analysis/ablations.py --features analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet --output analysis/outputs/ablations-fixed-2026-10-29
```

Use a fresh output directory. `ablation_models.csv` contains pooled held-out
metrics; `folds.csv` records fold sample sizes, dimensions and training/test
balanced accuracy; `out_of_fold.csv` preserves per-compound predictions and
assignments; `cohort.csv` identifies the exact compounds. `manifest.json` hashes
inputs, code, locks and products and records profile columns, versions and seed.
Nonempty outputs and output ancestors of the input are rejected. These are
exploratory selection comparisons, not evidence of herbicidal activity.
Run the focused checks with
`uv run --project analysis pytest analysis/tests/test_ablations.py -q`.

## Nested structural regularization experiments

`ablations.ablate(rows, target = "selection_target", tune = True)` selects
logistic-regression C independently within each outer training partition using
three inner scaffold folds. The predeclared grid is 0.01, 0.1, 1, 10 and 100;
smaller C means stronger L2 regularization. Selection maximizes mean inner-fold
balanced accuracy; ties within 1e-12 choose the smaller C. The selected estimator
is then refitted on all outer training compounds before predicting outer held-out
compounds. No outer test score is used to choose C.

```bash
uv run --project analysis python analysis/ablations.py --features analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet --output analysis/outputs/ablations-nested-2026-10-29 --tune
```

All nine profiles still share the same outer folds and complete cohort. Each
inner transformation fits exclusively on its own training partition; transformed
arrays may be reused across C values within that split because preprocessing
is independent of C. `inner_scores.csv` preserves every C/inner-fold score,
with profile, outer fold and sample sizes. It has only a header for fixed-C runs.
`folds.csv` records the chosen C and its mean inner score; the manifest records
nested mode, inner-fold count and the entire grid. The `tune` API flag must be a
boolean. Unsupported inner splits retain `insufficient_inner_scaffold_support`;
a projected block lacking variation in any required training split retains
`no_training_variation`. Neither case emits partial held-out predictions.

These experiments tune C only; PCA variance, class weights, threshold and profiles
remain fixed. Choosing a profile after inspecting outer scores remains exploratory
and requires independent confirmation. No full-sample estimator is fitted or
installed into the production screening workflow.
Run the focused checks with
`uv run --project analysis pytest analysis/tests/test_ablations.py -q`.
