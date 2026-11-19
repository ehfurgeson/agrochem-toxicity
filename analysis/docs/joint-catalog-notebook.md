# Joint catalog review notebook

Run from the repository root with the locked analysis environment.

```powershell
uv run --project analysis --locked marimo run analysis/joint_catalog_notebook.py
```

The live notebook has a plant-score cutoff control, a measured-compound search,
validation tabs, and model selectors for logistic coefficients and forest feature
importance. The HTML export shows the default view. The Python notebook runs
the controls using the local input files.

## Rebuild the data and diagnostics

The notebook reads the catalog, plant scores, and toxicity scores from the
existing exports. The catalog methods cover source acquisition, structure
validation, deduplication, and model application. The joint screen guide covers
the exact-structure join, measured evidence and screening thresholds.
[Toxicity catalog](catalog-bulk-screen.md) · [Plant catalog](catalog-plant-screen.md) · [Joint screen](joint-catalog-screen.md)

After restoring `data_imports/plant-v5/` and building the joint screen, run the
diagnostics into a fresh folder. The notebook defaults to the paths below. Set
`AGROTOX_JOINT_ROOT` to the parent run directory when opening a copy of the results.

```powershell
$run = 'experiments/import-expansion'
uv run --project analysis --locked python -X utf8 analysis/joint_catalog_diagnostics.py `
  --root $run --training data_imports/plant-v5/plant_training_observations.csv `
  --nice data_imports/NICE --output "$run/catalog-joint-diagnostics-v1"
uv run --project analysis --locked marimo export html analysis/joint_catalog_notebook.py `
  --no-include-code -o "$run/joint_catalog_review.html"
```

## Diagnostic details

- **Validation.** The notebook uses existing grouped toxicity results. The
  diagnostic run reproduces the pooled plant splits and fixed assay-specific
  forest splits. It reports the actual regressor errors and the median baseline
  errors. Assay-band F1 is secondary and omitted for panels with zero high labels.
- **Logistic coefficients.** Oral weights come from the saved standardized
  A and B benchmark fits. Plant weights come from the reconstructed standardized
  logistic benchmark. Raw fold values are retained. Benchmark models have no
  role in the catalog score calculation.
- **Out-of-bag permutation.** The diagnostic refits all 20 screening forests
  with their original task, features and training settings. Within each tree's
  unsampled rows, it shuffles one descriptor, the dose, or the whole Morgan
  fingerprint block. It aggregates the changed votes and reports the mean
  macro-F1 decrease for classifications or mean MAE increase for regressions
  over three shuffles. Rows without any unsampled votes are omitted and the
  coverage count is displayed. The shuffle SD describes variation across
  the three shuffles. Chemical-group and publication holdouts are the separate
  validation results shown in the notebook.

The generated CSVs and manifest live in `catalog-joint-diagnostics-v1`.
The full joined Parquet is read lazily for the cutoff control. All artifact inputs
stay local.
