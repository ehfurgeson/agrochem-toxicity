# Model 1 feature and model experiments with PyCaret

Completed 9 December 2026 on `research/model1-dataset-expansion`, in the isolated
`agrochem-toxicity-model1` worktree. These experiments use the accepted
[ChEMBL cumulative cohort](model1-data-expansion-progress.md#chembl-source-membership-successor--current-model-1)
without changing labels, source admission, feature eligibility or Model 2.
They do not replace the existing raw logistic candidate.

## Main results

**XGBoost with the current combined features has the highest observed macro F1,
0.954453.** Random forest with training-selected features has macro F1 0.946734.
RBF SVM with combined features has the highest AUROC, 0.989476, while its
threshold-0.5 recall is lower than the best tree models. No hyperparameters or
thresholds were searched. All results are exploratory development comparisons.

### Features first: fixed class-balanced logistic regression

Every feature condition uses the same original evaluation cases and protected
training partitions. Missing formula values remain in the common cohort and are
imputed within fitting pipelines; no feature condition obtains an easier subset.

| Features | Columns | Macro F1 | AUROC | Positive recall | Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Six physicochemical descriptors | 6 | 0.689370 | 0.727273 | 0.805195 | 0.214517 |
| All maintained RDKit descriptors | 11 | 0.740228 | 0.820645 | 0.688312 | 0.185163 |
| Molecular formula | 27 | **0.922840** | **0.954098** | **0.987013** | **0.062912** |
| Morgan fingerprint | 2,048 | 0.814652 | 0.880206 | 0.740260 | 0.159051 |
| Descriptors + Morgan | 2,059 | 0.792581 | 0.878639 | 0.701299 | 0.166957 |
| Current combined: formula + descriptors + Morgan | 2,086 | 0.822134 | 0.907971 | 0.740260 | 0.145861 |

Formula features comprise elemental counts/fractions and three composition
summaries. The six descriptors are molecular weight, logP, TPSA, hydrogen-bond
donors/acceptors and rotatable bonds. The maintained 11-descriptor set adds ring
count, fraction sp3 carbon, synthetic accessibility and the existing Lipinski/Tice
proxy violation counts. Morgan fingerprints retain radius 2 and chirality.
No PCA, learned embedding, polynomial expansion or toxicity/source identifiers
enter these experiments.

Feature selection happens separately inside each outer training partition:
three frozen, source/chemistry-protected inner folds select the highest mean
macro F1, with inner AUROC then fixed serialized feature order breaking ties.
It selects **formula in outer folds 0–3 and combined in fold 4**. The formula row
above describes that fixed representation on all outer cases; it is distinct
from the nested selection procedure in the model table below. Outer outcomes
never choose a feature set.

### Model families after feature selection

Each model is tested twice: with the training-selected representation and with
the fixed current combined representation. This allows tree models to benefit
from fingerprints even when logistic feature selection prefers formula features.
Macro F1 is the primary comparison metric; the highest observed entry is a
development result, not a model-selection or deployment certification.

| Model | Macro F1, training-selected features | Macro F1, combined | AUROC, combined | Recall, combined | Brier, combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic regression | 0.915859 | 0.822134 | 0.907971 | 0.740260 | 0.145861 |
| Random forest | **0.946734** | 0.938969 | 0.966413 | 0.974026 | 0.075660 |
| Extra trees | 0.923712 | 0.924089 | 0.963054 | 0.948052 | 0.086546 |
| XGBoost | 0.931158 | **0.954453** | 0.960815 | **0.974026** | **0.044337** |
| LightGBM | 0.931158 | 0.946985 | 0.966861 | 0.961039 | 0.047512 |
| RBF SVM | 0.931837 | 0.925233 | **0.989476** | 0.896104 | 0.065517 |
| Linear SVM | 0.909315 | 0.700930 | 0.888043 | 0.532468 | 0.179369 |
| Five nearest neighbors | 0.886878 | 0.438405 | 0.574116 | 0.298701 | 0.303162 |
| Gaussian naïve Bayes | 0.819487 | 0.630468 | 0.669055 | 0.441558 | 0.362963 |
| Training-prior dummy | 0.300518 | 0.300518 | 0.326691 | 0.000000 | 0.304740 |

The dummy predicts the training-fold prior, which varies across the uneven
protected folds; pooled OOF AUROC therefore need not equal 0.5. Its balanced
accuracy is 0.5. It is retained as a diagnostic baseline.

XGBoost combined makes **two false negatives and four false positives**:
`[[54,4],[2,75]]`. Accuracy is 95.56%, balanced accuracy 95.25%, positive precision
94.94% and recall 97.40%. Its observed false-omission rate is **2/56 = 3.57%**,
but the pointwise descriptive one-sided 95% upper bound is **10.82%**. The
5% upper-bound target remains unmet. This bound also does not account for trying
multiple models, historical development-set use or unverified independence.

## Fixed protocol and limitations

- Accepted labels: 262 positives / 634 commercial comparators. The unchanged
  feature processor supports **261 / 473**, giving the same 734 usable structures;
  162 identities retain feature abstention. The 46 accepted unresolved claims
  remain outside numerical fitting.
- The original **137 evaluation cases** and five frozen folds are retained.
  **135 are scored: 77 positives / 58 comparators**; two unsupported cases abstain.
  Scored fold sizes are 10, 71, 16, 17 and 21. Expanded transitive exact-identity,
  connectivity, scaffold and primary-study groups protect all original fold
  members; connected training rows are purged. No random compound holdout is used.
- Inner feature selection and SVM calibration use explicit protected partitions
  exported before modeling. PyCaret's train/test order and membership are checked
  against the export. Identifiers, group IDs and labels never enter feature X.
- PyCaret `setup` and `create_model` train explicit sklearn-compatible pipelines.
  Preprocessing is disabled in `setup` and lives inside each estimator pipeline,
  so cross-validation refits imputation and scaling. No default random split or
  unprotected `compare_models` CV replaces the frozen design. Fit errors raise.
- Class-balanced logistic uses C=1 and liblinear, matching the existing candidate.
  Random forest/extra trees use 300 trees, leaf size 2 and square-root feature
  sampling; their class weights are balanced per bootstrap sample / balanced.
  XGBoost uses 200 depth-3 trees, learning rate 0.05, 0.8 row/column subsampling,
  and the outer training negative/positive ratio. LightGBM uses 200 trees,
  15 leaves, learning rate 0.05 and balanced weights. Trees are unscaled.
- Linear/RBF SVMs use C=1 and balanced weights; RBF gamma is `scale`. Sigmoid
  probability calibration uses three protected inner partitions, each fitting
  its own full preprocessing pipeline. Other models retain raw probabilities.
  Neighbors use k=5 and distance weights; naïve Bayes uses equal class priors.
  Non-tree models are standardized. Runs are CPU-only, one worker, fixed seed.
- The published PyCaret 3.3.2 dependency family differs from the main analysis
  stack. The separate Python 3.11.13 environment pins sklearn 1.4.2, NumPy 1.26.4,
  XGBoost 2.1.4 and LightGBM 4.6.0. The main analysis/pipeline dependencies and
  lockfiles are unchanged. The combined logistic reference reproduces all
  previous classifications and AUROC exactly; maximum probability difference is
  8.66e-8. [Published release](https://pypi.org/project/pycaret/3.3.2/) ·
  [Versioned classification API source](https://github.com/pycaret/pycaret/blob/3.3.2/pycaret/classification/oop.py).

Many earlier decisions have already inspected these original development cases.
The expanded training population and evaluation population have different class
and source compositions. Formula's strong result can reflect collection
composition: supported comparator halogen prevalence is 64.90%, versus 0.38%
among positives. Model scores establish membership discrimination in this cohort,
not field efficacy, safety, mechanism or generalization to new natural compounds.
The best of 20 observed conditions remains subject to selection optimism.

The local report includes 500-draw paired protected-group intervals against the
same-environment combined logistic reference. They condition on frozen OOF
predictions, omit refitting and feature/model selection uncertainty, and cover
contrasts chosen after seeing results. Across 54 protected evaluation groups,
the XGBoost combined macro-F1 change has an interval of [−0.0164, 0.1840]; even
its large point improvement is uncertain under group resampling. They are descriptive, not significance
tests or independent qualification. No operating threshold or candidate is promoted.

## Coefficients and forest OOB diagnostics

Additional full-cohort descriptive fits save standardized logistic coefficients
for formula and combined representations. For formula logistic, larger element
diversity (coefficient −2.543) and chlorine count (−1.583) favor the comparator
class; hydrogen count (+1.475) and oxygen fraction (+0.929) favor allelochemicals,
conditional on the other correlated columns. Coefficient signs are not causal
effects or independent feature significance.

The same fixed formula random-forest profile supplies tree-specific OOB
permutation diagnostics using the existing `oob.py` helper and ten repeats.
Every one of 734 rows has OOB votes, minimum 86. Element diversity has the largest
mean positive-class F1 drop, 0.0160 (repeat SD 0.0048), followed by atom count
and chlorine count. OOB macro F1 is 0.9285, but OOB does not hold out chemistry
or studies and preprocessing uses the whole cohort. Repeat SD measures stability;
no formal null-hypothesis significance claim is made. These extra fits do not
change the protected evaluation predictions or production candidate.

## Reproduction and local artifacts

The main analysis environment exports chemistry once. The isolated PyCaret
environment consumes numeric features and explicit partitions without importing
the RDKit/pipeline environment. Run from the isolated research repository root,
using a fresh directory for every output:

```bash
uv sync --project analysis/pycaret_benchmark --python 3.11 --locked

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis --locked --offline python analysis/allelochemical_pycaret.py \
  MODEL1_LABEL_RELEASE ORIGINAL_EVALUATION_LABELS ORIGINAL_VALIDATION NEW_EXPORT \
  --reference PREVIOUS_MATCHED_COMPARISON

PYCARET_CUSTOM_LOGGING_PATH=YOUR_IGNORED_LOG OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis/pycaret_benchmark --locked --offline \
  python analysis/pycaret_benchmark/run_benchmark.py features NEW_EXPORT NEW_FEATURE_RESULTS

PYCARET_CUSTOM_LOGGING_PATH=YOUR_IGNORED_LOG OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis/pycaret_benchmark --locked --offline \
  python analysis/pycaret_benchmark/run_benchmark.py models NEW_EXPORT NEW_MODEL_RESULTS \
  --feature-results NEW_FEATURE_RESULTS

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
uv run --project analysis/pycaret_benchmark --locked --offline \
  python analysis/pycaret_benchmark/interpret_benchmark.py NEW_EXPORT NEW_INTERPRETATION
```

The completed outputs are under the existing ignored experiments root:
`experiments/data_acquisition/model1-pycaret-2026-12-09/`.

| Bundle | Contents |
| --- | --- |
| `export-v1/` | Numeric matrix, keys/groups, feature allowlists, all outer/inner partitions, abstentions, prior reference predictions and membership audit |
| `features-v1/` | Six feature conditions, inner score grids, training-only choices, 810 scored OOF predictions and pooled metrics |
| `models-v1/` | Twenty model/feature conditions, 2,700 OOF predictions, pooled/fold metrics, 100 fit-support records and estimator settings |
| `interpret-v1/` | Formula/combined logistic coefficients, formula-forest OOB probabilities, permutation drops and explicit scope |
| `report-v2/` | Feature/model PNG and SVG comparisons, conditional paired intervals and the report design; pinned local driver `make_report_v2.py` |

All releases refuse existing output directories, verify consumed products and
pin code, input and isolated lock hashes. All 20 conditions score exactly the
same 135 unique original keys. The original label release remains unchanged.
**740 main analysis tests, seven isolated PyCaret integration tests and analysis
Ruff pass.** Tests cover source hashes, inner/outer leakage, abstentions, a real
PyCaret counterfactual proving held-out outcomes do not choose features, all model
families, and OOB scope. Acquisition is not part of ordinary tests.
