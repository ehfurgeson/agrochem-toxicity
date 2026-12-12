# Documentation index

Start with [See the results](../analysis/docs/ensemble-results-2026-12-02.md),
[Explore the tables](data/README.md), or
[Reproduce a count](data/example/README.md).

Use this index for maintained guidance. Dated records explain a particular run;
their test counts and results are historical observations.

| Audience / task | Current guide |
| --- | --- |
| New collaborator | [Project overview](../README.md), [component architecture](architecture.md) |
| December 9 model and repository review | [Data checks, findings and coverage](repository-review-2026-12-10.md) |
| Scientific reviewer | [Comprehensive project review against the goals, 1 December 2026](comprehensive-project-review-2026-12-01.md) |
| Evidence-expansion handoff | [Completed execution appendix, results and future-agent tips, 1 December 2026](AGROTOX_EXECUTION_APPENDIX_2026-12-01.md) |
| Independent evidence review | [User-adopted decisions, corrections and current confirmed views, 2 December 2026](../analysis/docs/independent-evidence-review.md) |
| Pipeline developer | [Setup and minimal example](../pipeline/README.md), [inputs/identity](../pipeline/docs/inputs-identity.md), [retrieval/cache](../pipeline/docs/retrieval-cache.md) |
| Evidence analyst | [Normalization](../pipeline/docs/normalization.md), [endpoint comparisons](../pipeline/docs/endpoints-comparisons.md), [EPA/ChEMBL](../pipeline/docs/epa-chembl.md) |
| Research analyst / presenter | [Analysis quickstart](../analysis/README.md), [cached analysis](../analysis/docs/cached-analysis.md) |
| One-week research priorities | [20-hour goal roadmap and repository review](one-week-goal-roadmap-2026-11-28.md) |
| Completed research-week delivery | [30 November results, presentation and reproduction](../analysis/docs/goal-week-results-2026-11-30.md) |
| Model screening and research status | [Plant activity and toxicity model inventory](../analysis/docs/model-screening-status-2026-11-27.md) |
| Context-specific screening protocol | [Development panel and evidence requirements](../analysis/docs/screening-panel.md) |
| Separate measured / modeled toxicity | [A/B protocol and release workflow](../analysis/docs/modeled-evidence.md) |
| New source evidence and natural-product overlap | [Data-first sprint](../analysis/docs/data-sprint.md) |
| Accepted-data experimental continuation | [Accepted sprint cohorts and experiments](../analysis/docs/accepted-sprint.md) |
| Structure analyst | [Screening and labels](../analysis/docs/structural-screening.md), [stress/ablations/review](../analysis/docs/diagnostics-review.md) |
| Protein-interaction analyst | [Experimental structural-evidence pilot](../analysis/docs/binding-evidence.md): exact ligand/form and deposited protein checks; no affinity inference |
| Toxicity source reviewer | [Experimental rat-source checkpoint](../analysis/docs/rat-source-review-2026-11-12.md): primary result mapping, dose basis, overlap decisions and unresolved source contradictions |
| Human label reviewer | [Researcher label guide](../analysis/docs/label_review_guide.md) |
| Data and reproducibility | [Reproduction and acquisition guide](reproducibility.md), [dataset citations and access](data/sources.md), [initial selection and provenance](data/initial-selection/README.md) |
| Data custodian | [Data conventions and bootstrap](data.md), [literature catalog](references.md), [frozen results](results.md) |

## Scientific contracts and rationale

- [Pipeline decisions](../pipeline/docs/decisions.md): identity, missingness, evidence classes, context matching, provenance and analysis boundaries.
- [Analysis decisions](../analysis/docs/decisions.md): chemistry, independent origin/activity labels, scaffold validation and diagnostic controls.
- [Table/provenance contract](../pipeline/docs/tables-provenance.md): typed products and dependency hashes.
- [Shared endpoint configuration](../pipeline/examples/endpoints.yaml): executable research policies; its location under examples does not make it disposable.

## Dated findings and checks

- [Findings by checkpoint](../analysis/FINDINGS.md): start at the pointer for the question being asked.
- [Structural validation, 2026-10-28](../analysis/docs/structural_validation_check.md).
- [Feature combinations, 2026-10-29](../analysis/docs/feature_combination_check.md).
- [Compound expansion evidence](../analysis/docs/compound_sources.md): checked sources supporting the selection.
- [Separate A/B modeled evidence, 2026-11-12](../analysis/docs/modeled-evidence-2026-11-12.md): broad source-first release, separate evaluations and teacher-overlap limits.
- [Experimental expansion, 2026-11-12](../analysis/docs/experimental-expansion-2026-11-12.md): permissive assay-pooling experiment, source transcription and failed publication transfer; separate from accepted labels.
- [Live retrieval checkpoint](../pipeline/docs/live_retrieval_check.md) and [point-of-departure checkpoint](../pipeline/docs/point_of_departure_check.md): dated evidence checks, not clean-clone fixtures.

## Historical and local material

The [prototype status](../prototype/README.md) identifies the earlier retrieval
implementation. Local `notes/README.md` indexes current research context, dated scientific reports,
provenance and utilities. Local agent instructions live in `notes/AGENTS/README.md`;
these local files are not clean-clone prerequisites. See [data](data.md)
for acquisition dependencies and ignored input requirements.

Experimental regression data acquisition and reproduction: [toxicity expansion](../analysis/docs/toxicity-expansion-progress.md).

Formula inputs across current and legacy toxicity models: [PyCaret comparison and reproduction](../analysis/docs/toxicity-formula-pycaret.md).
