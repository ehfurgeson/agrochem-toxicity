# Formula-feature toxicity benchmarks with PyCaret

Completed 10 December 2026. The exact 27 formula inputs from the
allelochemical/commercial classifier were tested on every historically fitted
toxicity target: **15 targets, 22 current/legacy cohort versions, 1,122 fits and
235,018 saved predictions, with zero failed fits**. Formula features improved
matched-forest MAE for all six current mammalian regression endpoints, but
worsened nominal Daphnia joint-fold MAE. Classifier macro F1 improved for four
of eight targets and declined for four. These results do not support replacing
all toxicity inputs with formula features.

## Progress

- [x] Identify the exact formula features and reuse the classifier environment.
- [x] Inventory current continuous endpoints and legacy toxicity classifiers.
- [x] Export formula inputs once per structure with protected partitions.
- [x] Fit matched descriptor/formula forests and fixed formula model panels.
- [x] Verify predictions and document every endpoint and no-fit case.
- [x] Run relevant checks and inspect the comparison figure.
- [x] Complete the boundary for a local commit; preserve unrelated edits.

Initial commit: `8e07b7a`; working branch: `feat/toxicity-formula-pycaret`.
No accepted model, label, source file or historical result bundle was replaced.

## Inputs and evaluation

Formula features use `formula.FORMULA_FEATURES` and `formula_features` directly:
three summaries (element count, atom count, other-atom count) and counts/fractions
for C, H, N, O, P, S, F, Cl, Br, I, B and Si. RDKit derives formulas from the
exact frozen SMILES and verifies the full InChIKey. Formula inputs cannot
distinguish structural isomers. IDs, SMILES, source metadata and targets are not
predictors. Unsupported charged/isotopic formulas remain in their original
cohort and receive training-only median imputation; entirely empty training
columns become zero. Current oral includes 237 unsupported rows, dermal 14,
and nominal aquatic one. This is an exact transfer of the classifier feature
definition, including its missingness behavior.

Current cohorts come from the December 9
[toxicity expansion](toxicity-expansion-progress.md). Legacy oral uses frozen-A;
other mammalian endpoints and binary calls use saved historical targets and
folds. Both original and expanded training universes are evaluated on the same
original held-out cases. LLNA is identical across versions, so it is fitted once.
The expanded data inherit their source limitations, including the tested-form
and manufacturing-product issues identified in the local December 10 audit;
this feature comparison does not validate or recurate those observations.

Scaffold/connectivity grouping is transitive across original and expanded
structures. Test cases and labels stay fixed; training excludes every connected
test group. Recovering legacy structures reveals one group spanning historical
bacterial folds: folds 3 and 4 each lose one training row to prevent leakage.
Both feature representations use these identical protected memberships.
Nominal Daphnia retains joint chemical/study folds, inverse-compound training
weights and a separate five-series external study/scaffold holdout; external
groups are excluded from internal training too. Training counts vary by fold;
cohort sizes below are training universes before those exclusions.

The same random forest (200 trees, minimum leaf size 5, all input features at
each split) isolates the effect of inputs: original seven descriptors versus
27 formula features; aquatic references have eight descriptors including logP.
This is a fresh matched reference, not a comparison against unrelated historical
scores. Regression uses native log10 targets. Binary calls retain fixed labels;
oral categories retain the historical 1,080/3,400 mg/kg boundaries.

## Matched feature comparisons

Lower MAE is better. Mammalian cases are original protected out-of-fold compounds;
aquatic cases are study–compound series. MAE units are log10 native endpoint units.
The five external aquatic series are reported separately.

| Target | Legacy/current universe | Evaluation n | Descriptor forest MAE | Formula forest MAE |
| --- | ---: | ---: | ---: | ---: |
| Mouse LLNA EC3 | 315/315 | 315 | 0.713 | 0.709 |
| Rabbit malformation LOEL | 89/108 | 89 | 0.566 | 0.558 |
| Rat dermal LD50 | 381/922 | 381 | 0.661 | 0.595 |
| Rat malformation LOEL | 180/213 | 180 | 0.595 | 0.573 |
| Rat inhalation LC50, 4 h | 591/595 | 591 | 0.838 | 0.830 |
| Rat oral LD50 | 4234/11606 | 4234 | 0.614 | 0.565 |
| Daphnia nominal EC50 (external) | 50/189 | 5 | 1.991 | 1.687 |
| Daphnia nominal EC50 | 50/189 | 45 | 0.941 | 1.228 |

Aquatic universe sizes include the five external cases: the actual legacy/current
internal cohorts have 45/184 series. LLNA's small MAE gain accompanies worse
RMSE (0.980 → 1.023), so it is not an improvement on every metric. No uncertainty
or significance claim is made from these point estimates.

Higher macro F1 is better. The oral row uses expanded training; the other seven
classifiers recreate their legacy cohorts.

| Target | Evaluation n | Descriptor forest F1 | Formula forest F1 |
| --- | ---: | ---: | ---: |
| Rat oral LD50 categories | 4234 | 0.441 | 0.469 |
| Bacterial mutagenicity | 1495 | 0.566 | 0.549 |
| EpiDerm skin irritation | 62 | 0.592 | 0.435 |
| Human maximization sensitization | 854 | 0.567 | 0.526 |
| Human repeat patch sensitization | 237 | 0.578 | 0.676 |
| Rabbit eye irritation | 134 | 0.627 | 0.596 |
| Rat feed carcinogenicity | 109 | 0.478 | 0.565 |
| Rat Hershberger antagonism | 110 | 0.553 | 0.654 |

## Original training universes

These original-cohort fits also change only the feature representation on the
same protected evaluation cases. The unchanged LLNA cohort appears above.

| Legacy target | Evaluation n | Descriptor forest MAE | Formula forest MAE |
| --- | ---: | ---: | ---: |
| rabbit fetal malformation loel | 89 | 0.560 | 0.527 |
| rat dermal ld50 | 381 | 0.640 | 0.608 |
| rat fetal malformation loel | 180 | 0.616 | 0.583 |
| rat inhalation lc50 4h | 591 | 0.839 | 0.829 |
| rat oral ld50 | 4234 | 0.634 | 0.584 |
| daphnia nominal (external) | 5 | 1.118 | 1.118 |
| daphnia nominal | 45 | 2.531 | 2.531 |

Legacy oral three-category macro F1 is 0.428 with descriptors and 0.476 with
formula features (4,234 original cases).

## Formula model panel

Current regressions and LLNA test median dummy, ridge (alpha 1 and 10), two
forests (all features/square-root features), Extra Trees, linear/RBF SVM,
XGBoost and LightGBM. To limit redundant computation, historical regression
universes test the original five-profile subset: dummy, both ridges and both
forests. Every classifier tests prior dummy, logistic regression, both forests,
Extra Trees, linear/RBF SVM, distance-weighted kNN, Gaussian naive Bayes, XGBoost
and LightGBM. Each partition also fits the matched descriptor forest.

All profiles are fixed in [the runner](../pycaret_benchmark/toxicity_benchmark.py).
There is no tuning, feature selection, calibration or threshold search. Binary
probability models use threshold 0.5; SVMs use default class decisions and
uncalibrated margins for AUROC. Imputation and any standardization are fitted
only inside training pipelines. Two worker processes, one estimator thread each,
limit memory and avoid nested parallelism. Atomic per-task checkpoints prevent
redoing completed fits and reject changed exports or runner code.

The table below ranks formula profiles by their observed outer-fold score.
**These are descriptive rankings with selection optimism**, not independently
selected or validated winners. The complete release retains dummy comparisons,
RMSE, R², Spearman correlation, classification accuracy/AUROC and every legacy
result, including worse outcomes.

| Target | Lowest observed formula MAE / highest macro F1 | Profile |
| --- | ---: | --- |
| Mouse LLNA EC3 | 0.708 | `ridge_alpha10` |
| Rabbit malformation LOEL | 0.463 | `svm_rbf` |
| Rat dermal LD50 | 0.588 | `forest_sqrt` |
| Rat malformation LOEL | 0.548 | `svm_rbf` |
| Rat inhalation LC50, 4 h | 0.812 | `forest_sqrt` |
| Rat oral LD50 | 0.561 | `forest_sqrt` |
| Rat oral LD50 categories | 0.484 | `extra_trees` |
| Bacterial mutagenicity | 0.600 | `knn` |
| EpiDerm skin irritation | 0.564 | `forest_sqrt` |
| Human maximization sensitization | 0.577 | `extra_trees` |
| Human repeat patch sensitization | 0.761 | `svm_linear` |
| Rabbit eye irritation | 0.616 | `logistic` |
| Rat feed carcinogenicity | 0.633 | `extra_trees` |
| Rat Hershberger antagonism | 0.762 | `svm_rbf` |
| Daphnia nominal EC50 (external) | 1.317 | `forest_sqrt` |
| Daphnia nominal EC50 | 0.932 | `svm_linear` |

No profile is promoted. In particular, the best aquatic external profile still
has negative R² on just five cases; formula features do not establish transfer.

## Unfitted inventory

The exporter records explicit reasons in `no_fit.csv`. These were not historically
fitted models and are not silently dropped from the inventory:

| Endpoint | Rows | Reason |
| --- | ---: | --- |
| AR agonist transactivation, legacy | 104 | Only 14 positives; original fit required 15, and no accepted folds exist. |
| Daphnia measured, legacy/current | 3/26 | No original accepted joint-fold evaluation; three original series cannot support recreating that protocol. |
| Daphnia unknown concentration basis, current | 560 | Evidence-only observations remain outside trained nominal/measured cohorts. |

## Environment and reproduction

The run directly reused the classifier interpreter:
`../agrochem-toxicity-model1/analysis/pycaret_benchmark/.venv/bin/python`.
Python 3.11.13, PyCaret 3.3.2 and scikit-learn 1.4.2 match the classifier; both
worktrees' benchmark lockfiles have SHA256
`ee6bfcc5696e51af0006ee0bd8d0ae5f09aa84e14c9a8b43ba021d7730fa3f03`.
No package installation or environment change was needed. RDKit feature export
runs separately in the locked analysis environment; PyCaret consumes the cached
numeric matrices. A clean reproduction can create the benchmark environment
using its existing lockfile when the classifier worktree is unavailable.

PyCaret receives explicit training/test tables and `create_model` with
`cross_validation=False`; see the pinned
[regression](https://github.com/pycaret/pycaret/blob/3.3.2/pycaret/regression/oop.py)
and [classification](https://github.com/pycaret/pycaret/blob/3.3.2/pycaret/classification/oop.py)
APIs. PyCaret 3.3.2 cannot route nested pipeline fit weights through this path;
`FrozenWeightPipeline` routes the frozen training weights internally instead.
A real PyCaret regression test verifies weighted predictions and independence
from held-out outcomes. PyCaret internally rounds regression training labels to
float32 (maximum absolute change 2.381e-7); evaluation uses the original float64
labels. All recorded fits completed. Recorded warnings contained no convergence,
ill-conditioning, invalid-value or overflow warnings.

From the repository root, using fresh output directories:

```sh
export TOX_FORMULA_RUN=experiments/data_acquisition/toxicity-formula-pycaret-2026-12-10
export TOX_FORMULA_PY=../agrochem-toxicity-model1/analysis/pycaret_benchmark/.venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYCARET_CUSTOM_LOGGING_PATH="$TOX_FORMULA_RUN/pycaret.log"
uv run --project analysis --locked --offline python analysis/toxicity_formula_export.py \
  --output "$TOX_FORMULA_RUN/export-reproduction"
"$TOX_FORMULA_PY" analysis/pycaret_benchmark/toxicity_benchmark.py \
  "$TOX_FORMULA_RUN/export-reproduction" "$TOX_FORMULA_RUN/results-reproduction" --workers 2
"$TOX_FORMULA_PY" analysis/pycaret_benchmark/toxicity_report.py \
  "$TOX_FORMULA_RUN/export-reproduction" "$TOX_FORMULA_RUN/results-reproduction" \
  "$TOX_FORMULA_RUN/report-reproduction"
```

The current local bundle has `export-v1/`, `results-v1/` and `report-v1/`.
A final exporter cleanup removes dependence on unrelated local workbook-reader
edits by reading only literal SMILES cells using the standard library; formulas
in identity cells are rejected. `export-v2/` and `export-equivalence.json` verify
identical matrices, targets, partitions and row metadata to the fitted v1 export.
The original export, fitted results and manifests remain unchanged; equivalent
inputs do not require repeating 1,122 fits. `exporter-used-v1.py` preserves the
original export script locally. Reproduction uses the cleaned exporter above.

All bundles and source workbooks are ignored local artifacts. The scripts fail
clearly when required local inputs are absent; a clean clone is not a scientific
reproduction dataset. Manifests record inputs, products, code and environment.
Models are refitted for evaluation; the release saves predictions and settings,
not serialized final production models.

## Verification and outputs

The report recomputes metrics from all 235,018 predictions, verifies exact frozen
targets and complete model case coverage, checks all 27 formula inputs, validates
product hashes and rejects chemical/study leakage. Confirmed overlap is zero.
The comparison figure was inspected visually.

- `export-v1/inventory.csv`, `no_fit.csv`: complete cohort and exclusion inventory.
- `results-v1/<task>/`: predictions, metrics, settings, support, warnings and failure tables.
- `report-v1/all_metrics.csv`: all profiles and all original/current cohorts.
- `report-v1/matched_features.csv`: controlled forest feature comparisons.
- `report-v1/best_observed_formula.csv`: descriptive profile rankings.
- `report-v1/verification.json`: fit/prediction counts and preserved-target checks.
- `report-v1/matched_feature_comparison.png` and `.svg`: current regression and legacy classifier comparisons.

Checks completed in the locked environments:

```sh
uv run --project analysis --locked --offline python -m pytest analysis/tests -q
# 760 passed
../agrochem-toxicity-model1/analysis/pycaret_benchmark/.venv/bin/python \
  -m pytest analysis/pycaret_benchmark -q
# 11 passed
uv run --project analysis --locked --offline ruff check \
  analysis/toxicity_formula_export.py analysis/tests/test_toxicity_formula_export.py \
  analysis/pycaret_benchmark/toxicity_benchmark.py \
  analysis/pycaret_benchmark/toxicity_report.py \
  analysis/pycaret_benchmark/test_toxicity_benchmark.py
# All checks passed
```

Full-analysis lint also ran: its only failures are two pre-existing import-order
errors in tracked scratch file `analysis/_probe_nice.py`, which is unchanged.
Documentation links and staged whitespace checks pass. No `notes/` files are
staged. The work remains local; no push or merge is performed.
