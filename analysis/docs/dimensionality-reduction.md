# PCA and UMAP for Model 1 and Model 2

The December 9 exploration is available in the local-only file
`analysis/outputs/allelochemical-embeddings-2026-12-09/index.html`.
Each feature representation has four panels: Model 1 PCA/UMAP above Model 2
PCA/UMAP. Interactive HTML supports hovering for compound identities and zooming;
PNG and SVG copies support sharing. Teal circles indicate allelochemicals,
purple triangles herbicide comparators, and orange diamonds natural comparators.

## Cohorts

The figures use the two development snapshots listed below. The Model 1 panels
show the earlier asparagus cohort. The subsequent classifier benchmark uses
262 positives and 634 commercial comparators. [December 9 benchmark](pycaret-model1.md)

| Task | Label release | Allelochemicals | Plotted comparators | Excluded |
|---|---|---:|---:|---:|
| Model 1 | `experiments/data_acquisition/model1-expansion-2026-12-09/asparagus-labels-v1` | 79 | 58 herbicides | 2 multicomponent herbicide forms |
| Model 2 | `experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4/labels` | 77 | 189 natural compounds | 0 |

The shared policy builder exposes two newer positive eligibilities in Model 2,
but those additions were not promoted into its accepted training cohort. This
exploration preserves the accepted memberships. The 29 evidence-only commercial
additions are also outside Model 1. No labels or trained classifier artifacts
are changed. Natural comparator membership does not establish inactivity or safety.

## Features and interpretation

All fits use structure features only; target labels enter plotting colors and
shapes after fitting. Exact full InChIKey uniqueness and structure agreement are
checked. Unsupported multicomponent forms are listed explicitly, without removing
counterions or substituting parents. Each task and feature view is fitted
separately using its complete development cohort. This is exploratory analysis,
not held-out evaluation or a new estimate of classifier performance.

The main view uses the classifiers' 2,048-bit chiral Morgan fingerprints, radius 2.
PCA centers the unscaled binary bits. UMAP uses the full fingerprint's Jaccard
distance, equal to one minus binary Tanimoto similarity. Constant-on bits remain
in the distance calculation. Supplemental views use the 11 existing descriptors,
or the combined 27 formula features, 11 descriptors and 2,048 fingerprint bits.
Those views apply median imputation and unit scaling as in the classifier
preprocessing; constants are removed. Missing formula features are imputed rather
than interpreted as measured zeros. Missing-cell counts are in `summary.json`.

PCA displays PC1 and PC2, ordered by explained variance. UMAP produces two layout
coordinates with no explained-variance ordering. UMAP uses 15 neighbors,
`min_dist=0.1`, spectral initialization and seed 42, with a precomputed chemical
distance matrix. Additional fingerprint layouts check neighbors 5 and 30 at seed
42 and seeds 7 and 123 at 15 neighbors. No settings were selected using labels.
The sensitivity figure retains every prespecified layout.

| Features | Model 1 PC1 + PC2 variance | Model 2 PC1 + PC2 variance | Model 1 / Model 2 UMAP trustworthiness |
|---|---:|---:|---:|
| Morgan fingerprints | 9.9% | 19.8% | 0.908 / 0.967 |
| Descriptors | 67.0% | 72.2% | 0.936 / 0.982 |
| Combined, standardized | 5.9% | 5.6% | 0.539 / 0.612 |

Trustworthiness compares the projected neighborhoods with the original feature
distance at 10 neighbors; it does not use labels. The combined view preserves
neighborhoods poorly, so it is supplementary. Unit scaling gives rare binary
features substantial weight. The main fingerprint view shows clearer class
structure for Model 1, while Model 2 has mixed neighborhoods and several natural
compound clusters. Both classes overlap. The descriptor views also show overlap.
The broad fingerprint patterns recur across the inspected UMAP layouts, while
orientation, gaps and relative cluster locations change. These visual impressions
are descriptive, with no inferential test or cluster-based safety claim.

## Reproduce

Run from the repository root. The real label bundles are local ignored research
inputs and are required; no source retrieval or credentials are needed. The
optional pinned overlay installs UMAP without changing the main dependency lock.
The first setup may need network access; later runs can add `--offline`.
Choose a fresh output directory, since existing outputs are never overwritten.

```sh
UV_CACHE_DIR=analysis/.uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 \
uv run --project analysis --locked \
  --with-requirements analysis/resources/embedding-requirements.txt \
  python analysis/allelochemical_embedding.py \
  --model1-labels experiments/data_acquisition/model1-expansion-2026-12-09/asparagus-labels-v1 \
  --model2-labels experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4/labels \
  --output analysis/outputs/allelochemical-embeddings-NEW
```

The output includes all coordinates, cohort membership, exclusions, PCA component
weights, UMAP sensitivity coordinates, parameters, package versions, and a manifest
binding the original inputs, code and products by SHA-256. The three feature
grids and the sensitivity grid each have offline HTML, SVG and PNG copies.

Focused checks:

```sh
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  pytest analysis/tests/test_allelochemical_embedding.py -q
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  ruff check analysis/allelochemical_embedding.py analysis/tests/test_allelochemical_embedding.py
```

Five checks cover exact Tanimoto distances with shared constant-on bits,
label/provenance exclusion from each feature representation, and multicomponent
exclusion without parent substitution. All four exported PNG grids were inspected.
