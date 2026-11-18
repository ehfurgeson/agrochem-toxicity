# Accepted-data experiments — 17 November 2026

**Correction discovered during candidate review:** the plant labels, plant-model
scores, three-axis counts and candidate rankings below describe the original
experimental run and are superseded. Its ECOTOX labeler confused percent of control
with percent inhibition. The corrected builder transforms the documented scale
and retains unknown scales without labels. Original data and frozen artifacts are
preserved. Toxicity-only cohort sizes and evaluations are unaffected. The corrected
[candidate-audit checkpoint](candidate-audit-2026-11-17.md) owns the replacement results.

This continuation follows the user's explicit instruction to assume all acquired
data is accepted and work with full experimental freedom. It advances beyond the
[earlier source audit](data-sprint-2026-11-17.md) without modifying that audit,
frozen A/B targets, historical source bytes or curated decisions. The
[workflow contract](accepted-sprint.md) owns commands and assumption policies.

## Expanded outcomes

| Accepted cohort | Exact toxicity structures | Classification structures |
| --- | ---: | ---: |
| Original A | 4,234 | 4,234 |
| Source-asserted experimental expansion | 4,679 (+445) | 5,004 |
| All-accepted experimental expansion | 8,381 (+4,147) | 9,526 |

The broad scenario accepts ChemIDplus's experimental status and NPASS's missing
acute/oral/experimental context as assumptions. Source fields and assumptions
remain distinct. Regression uses exact doses only; the additional 1,145 censored
classification structures have bounds wholly within a fixed LD50 bin. Volume/kg,
daily doses, unavailable structures and absent outcomes remain computationally
incompatible rather than receiving invented values. Existing A targets never change.
No CATMoS teacher values enter experimental targets.

The accepted plant pool has **2,260 observations / 365 structures / 342 references**:
1,862 ECOTOX, 24 ChEMBL, 294 flavonoid and 80 prior accepted categorical responses.
There are 1,099 high and 1,161 low response labels. Numerical labels use at least
40% inhibition versus at most 20%; categorical policies retain their source
thresholds. Stimulation counts as low inhibition, not universal inactivity.
The 118 structures with both outcomes retain their separate assay/dose/species
contexts. Prior source-form and dose-mapping holds are accepted for this experiment.

## Fixed comparative models

Toxicity models use seven RDKit descriptors and the same five transitive
scaffold/connectivity partitions across all three training cohorts. The following
forest results use the **same unchanged 4,234 A outcomes**:

| Training cohort | Macro-F1 | Low-LD50 recall | MAE, log10 dose |
| --- | ---: | ---: | ---: |
| Original A | 0.4235 | 0.5030 | 0.6342 |
| Source-asserted expansion | 0.4355 | 0.5279 | 0.6305 |
| All-accepted expansion | 0.4396 | 0.5182 | 0.6263 |

The gains are modest. A paired 2,000-draw bootstrap over 1,096 chemical clusters
gives an all-accepted macro-F1 difference of +0.0161 with conditional 95% interval
−0.0080 to +0.0363; its MAE difference is −0.0079 with interval −0.0171 to +0.0018.
Both include zero. These intervals condition on fixed folds and predictions;
they do not refit models or establish original-study independence.

The pooled plant forest uses inverse observation-frequency training weights so
repeated chemicals do not dominate solely through row count. Results below give
equal total evaluation weight to each structure:

| Holdout | Quantitative-only macro-F1 | Including accepted categorical labels |
| --- | ---: | ---: |
| Random rows | 0.6935 | 0.6816 |
| Publication/reference | 0.5211 | 0.5211 |
| Joint scaffold/connectivity | 0.5237 | 0.5154 |

Random splitting shares repeated chemistry and studies; those overlaps are counted
per fold. Publication holdout permits chemical overlap; chemical holdout prohibits
it. Accepting all source evidence makes these experiments possible but does not
repair weak new-study/new-chemistry transfer. Fixed majority and logistic profiles,
per-source metrics, actual predictions and support counts remain in the bundles.
Standardized logistic coefficients and five-repeat OOB permutation importance
are descriptive. OOB is a separate observation-weighted diagnostic forest because
inverse-frequency bootstrap sampling can leave rare observations without OOB votes.
OOB repeat SD is stability, not significance.

## Three-axis evidence and screening

Exact catalog matching on accepted structures gives **2,637 natural-catalog
structures with exact toxicity**, 185 structures with exact toxicity and observed
plant response, and **120 with all three axes**. These are accepted database and
experimental-context assertions, not 120 independently proven safer herbicides.
The remaining 5,744 exact toxicity structures have other or unknown origin.
Natural-catalog and remaining groups have median log10 LD50 3.1647 and 2.9345;
the unmatched source-selected groups do not establish a causal origin effect.

The integrated table also retains **469 plant-protein records / 181 source
references**, including 40 Kd/Ki records in a separate affinity channel. IC50 and
enzyme/other bioactivities remain source-specific evidence rather than inferred
binding affinities or proof of a whole-plant mechanism.

The full-data screen contains **2,985 structures** and a **15-member prediction
Pareto front** maximizing predicted LD50 and high-response probability. Observed
LD50, observed response fractions, experimental predictions and descriptor-space
coverage diagnostics occupy separate columns. Full-data predictions include
in-sample compounds. Original selection names/IDs persist; two unscorable input
rows remain in an audit. These scores define an experimental research queue,
with the weak protected plant validation visible alongside the predictions.

## Local reading package

Work root: `experiments/data_acquisition/2026-11-17-accepted-experiments/`.
Canonical bundles are `toxicity-v1/`, `toxicity-models-v1/`, `plant-v1/`,
`plant-models-v2/`, `integrated-screen-v2/`, `uncertainty-v1/` and `results-v2/`.
The last contains `RESULTS.md`, self-contained `walkthrough.html`, three scientific
PNG/SVG figures and compact model/selection tables. All source and output hashes,
acceptance declaration, code snapshots and model diagnostics are preserved locally.
The old `plant-models-v1/` attempt stopped before publication when weighted OOB
vote coverage failed; the completed v2 explicitly separates the OOB diagnostic.

## Verification

The locked offline suites pass: **363 analysis tests**, **1,078 pipeline tests**,
Ruff for both components and Git whitespace checks. Focused regressions exercise
mass-dose conversion, censor interval classes, unchanged frozen targets, repeated
value weighting, response direction/missingness, declared holdout axes, paired
bootstrap arithmetic and Pareto ties/tradeoffs. All three final scientific plots
were rendered and visually inspected.

The independent local verifier checks **56 canonical product hashes**, confirms
all frozen A targets remain unchanged, independently recomputes the 4,147 new
exact compound medians and six matched forest F1/MAE results, checks 30 plant
holdout partitions, and verifies the 120 three-axis structures and all 15 prediction
front members. `verification.json` records these checks. They verify computation
under the user's acceptance assumptions, not new external biological validation.
