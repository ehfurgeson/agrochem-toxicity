# Plant response expansion

## Starting point and reuse

The expansion branch starts at `4e979d8` in the private checkout
`ehfurgeson/agrochem-toxicity`. That commit is 18 commits ahead of the
locally recorded `origin/main` at `dcbfc6f`. The public comparator
referenced in the plan is a separate checkout. The local
[checkout comparison](../../docs/PRIVATE_REPO_DELTA.md) explains the
absent joint-catalog scripts and the available screening helpers.

| Plan area | Already available at kickoff | Expansion boundary |
| --- | --- | --- |
| PR0 inputs | Hashed input inventory, frozen plant-v5 and documented checkout differences | Verify the new starting point and recent research releases |
| PR1 acquisition | Bounded PubMed and Europe PMC discovery, cached PMC Cloud JATS, source-cell extracts and selected supplement recovery | Reuse the clients to acquire compatible independent studies |
| PR2 measured evidence | Reviewed releases, source digests, exact-form checks, duplicate lineage checks, matched root-length normalization and descriptive bands | Extend only scientifically supported endpoint and context coverage |
| PR3 task inventory | Per-release and per-benchmark counts | Inventory comparable task and study support across releases |
| PR4 splits | Exact structure, scaffold/connectivity, study and joint frozen holdouts | Evaluate global cross-task assignments and a distinct leave-species-out diagnostic |
| PR5–6 models | Single-context continuous benchmark, earlier contextual classification and within-study regression | Compare pooled, specialist and shared quantitative models on matched protected rows |
| PR7 abstention | Frozen plant inactivity evaluator with FOR, FNR, domain holds and independent-sample checks | Apply only when a named task has out-of-sample predictions and validation support |
| PR8 selectivity | Accepted-screen hazard helpers and reviewed field/parasite source leads | Require source-adjudicated matched weed and crop contrasts |

The primary question is whether context-aware sharing improves
out-of-study quantitative predictions over task specialists and trivial
baselines without degrading individual tasks. The near-term anchor is
root length in cultivated radish and garden cress. The exploratory
comparison tracks each species and endpoint separately, uses signed
matched-control inhibition, and protects whole chemical and study
groups as appropriate. Independent model promotion requires both axes
and sufficient independent support. A leave-species-out diagnostic
tests a separate hypothesis and does not by itself establish transfer
to novel chemistry.

## Input and access status

The imported plant-v5 manifest and training CSV still have SHA-256
`c5217e6a2f05cf6cbf84a0eb75c1b25a92bf8ce2859c6c9010438154101a194a`
and `2573d0cbf99154c83c6b4edb32b5912ab2a81cbf449eab15ecb8f1aa5b7b8e70`.
The [input readiness inventory](../../docs/DATA_READINESS.md) records
the broader import coverage and historical counts. The structural
features parquet, NICE and NPASS are present. Historical complete
ChEMBL/ECOTOX and compatible-assay reconstruction inputs are absent at
the documented locations. The exact legacy rebuild remains blocked.

The available pilot and biochar reviewed release manifests have
SHA-256 `152c4924439a29581b5ce9cd8d535b247ef9a44127500e5c4de8b32e3f11b547`
and `3bee35d0e9604652bde16a4980282062ce7bfa5269a58bdf790883a99d77b38c`.
They provide 163 and 212 local accepted measurements, respectively.
The pilot release already includes the 64 monoterpene observations.
Treat publisher snapshots and data-import bytes as local inputs, with
licence and provenance recorded by each acquisition. PubMed and
Europe PMC provide discovery; permitted primary PDFs and JATS provide
reviewable evidence. Catalog and legacy evidence remain available for
exact-identity joins and historical comparison.
