# Accepted-data sprint experiments

**Response-scale correction:** the original `plant-v1/`, `plant-models-v2/` and
`integrated-screen-v2/` artifacts interpreted ECOTOX percent-of-control values as
percent inhibition. Their plant labels and prediction rankings are superseded.
The corrected builder requires documented response scale, transforms percent of
control as `100 − response`, and reverses inequality qualifiers. Undocumented
scales stay unknown. Accepting source data does not change this arithmetic.
Use `plant-v3/`, `plant-models-v3/` and `integrated-screen-v3/` for current candidate
interpretation. The [candidate audit](candidate-audit-2026-11-17.md) owns the
replacement results; the earlier toxicity-only results remain unchanged.

On 17 November 2026 the user explicitly authorized treating all acquired data as
accepted and working with full experimental freedom. This continuation implements
that instruction. The [earlier audit](data-sprint-2026-11-17.md), source records,
review decisions and frozen A/B cohorts remain available unchanged.

Build the accepted toxicity releases from the existing local sprint:

```bash
uv run --project analysis --locked python analysis/accepted_sprint.py \
  --sprint experiments/data_acquisition/2026-11-17-data-sprint \
  --release analysis/outputs/separate-evidence-2026-11-12-v2 \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/toxicity
```

`acceptance.json` records the user's declaration. Two cohorts expose its effect:
`source_asserted` admits rat acute oral LD50 data with an explicit experimental
flag; `all_accepted` additionally treats ChemIDplus's undetermined experimental
flag and NPASS's missing route/acute/experimental context as accepted experimental
assumptions. The missing source fields remain missing in original records, and
the applied assumptions remain named in every normalized row.

The exact cohorts preserve all frozen A targets and add new full structures using
medians of distinct reported exact mass doses. Repeated identical values cannot
increase their weight. Explicit g/kg and ug/kg convert to mg/kg; volume/kg and
daily dose units do not. Unparsable identities remain computationally unavailable;
source disagreements do not justify inventing a structure or stripping salts.
Existing B structures can resolve identities, while teacher predictions never
become measured labels.

Classification cohorts additionally use censored-only compounds whose complete
bound lies inside one fixed 1,080/3,400 mg/kg class. Cross-bin bounds stay unknown;
conflicting bound classes remain in the conflict ledger. Censors never become
regression targets. Existing A labels remain unchanged when new sources disagree;
those disagreements are retained in a separate ledger. All source records, prior
holds, acceptance assumptions, runtime code and input/output hashes persist.

This accepted experimental scope allows comparative models and exploratory plant
pooling without a further approval step. Such analyses retain their actual
endpoints, split definitions and source context; acceptance does not imply that
one study became an independent external validation or that absent values became
measured outcomes. See [analysis decisions](decisions.md#accepted-data-experiments).

## Matched toxicity experiment

```bash
uv run --project analysis --locked python analysis/accepted_toxicity_models.py \
  --release experiments/data_acquisition/NEW_ACCEPTED_RUN/toxicity \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/toxicity-models
```

The three training cohorts (frozen A, source-asserted expansion, all-accepted
expansion) use the same five held-out partitions on the widest cohort. Transitive
scaffold/connectivity groups never cross folds. Regression uses exact targets;
classification additionally uses unambiguous censored classes. Evaluation strata
separate unchanged A, new source-asserted structures and additional accepted
structures. External evaluation targets use the all-accepted aggregation; this can
differ from narrower training targets. These comparisons do not reuse historical
scores from differently partitioned cohorts.

Fixed median/majority, ridge/logistic and forest profiles use the existing seven
RDKit descriptors. Outputs include pooled per-stratum/per-class metrics, actual
held-out predictions, split membership, standardized logistic weights and binary
low-LD50 OOB permutation diagnostics. Five OOB repeats measure stability, not
statistical significance or held-out publication performance.

The first accepted run has 4,679 source-asserted exact structures (+445) and 8,381
all-accepted exact structures (+4,147). Bound-compatible classification expands
these to 5,004 and 9,526 structures. Local products are under
`experiments/data_acquisition/2026-11-17-accepted-experiments/`.
On the same 4,234 A held-out outcomes, forest macro-F1 is 0.4235 for original A,
0.4355 for source-asserted expansion and 0.4396 for all-accepted expansion.
Forest log10-dose MAE is 0.6342, 0.6305 and 0.6263 respectively. These are modest
improvements in this fixed experimental comparison; broader evidence acceptance
does not by itself establish a large accuracy gain.

## Accepted plant-response experiments

```bash
uv run --project analysis --locked python analysis/accepted_plant.py \
  --sprint experiments/data_acquisition/2026-11-17-data-sprint \
  --frozen analysis/outputs/separate-evidence-2026-11-12-v2 \
  --adoption analysis/outputs/human-review-adopted-2026-11-11-final \
  --flavonoids experiments/compatible-assays-2026-11-12 \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/plant
uv run --project analysis --locked python analysis/accepted_plant_models.py \
  --release experiments/data_acquisition/NEW_ACCEPTED_RUN/plant \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/plant-models
```

The retrospective numerical policy uses inhibition at least 40% for high response,
at most 20% for low inhibition and intermediate/absent results as unknown. Complete
bound intervals can establish a class; approximate numerical responses are accepted
as reported points. ECOTOX DEC/INC represent inhibition/stimulation in this experiment;
stimulation is low inhibition, not a claim of general inactivity. NOEC and NEF do
not create numerical zero values when reported responses are missing. The accepted
ChEMBL source dose and identity mappings, including the previous Logran and
podolactone holds, are usable under the user's assumption. Original fields persist.
The prior flavonoid mean-ratio responses and original accepted categorical policies
are included, with the latter retaining their own thresholds.

The corrected dataset has 733 observations, 211 full structures and 76 references:
335 ECOTOX, 24 ChEMBL, 294 flavonoid and 80 accepted categorical responses.
There are 208 high and 525 low responses; 32 structures have both outcomes in
different contexts. Observations remain distinct rather than assigning one universal
activity to each compound. The audit retains every screened native source record
with explicit missing-response and unresolved-identity counts.

The pooled model is an authorized experimental response-band classifier. It compares
numeric-only versus numeric-plus-categorical cohorts, and random rows versus
reference-held-out versus scaffold/connectivity-held-out partitions. Repeated
chemicals receive inverse-frequency training weights. Source-specific and pooled
metrics are shown both per observation and with equal total weight per structure.
Chemical and reference overlap are counted for every fold. Random-row and OOB
performance can contain repeated chemistry/study context and must be read alongside
the protected split results. Logistic coefficients and OOB feature diagnostics are
descriptive, without causal or statistical-significance interpretation.
The OOB diagnostic fits a separate forest without inverse-frequency sample
weights: weighted bootstrap sampling can otherwise include rare observations in
every tree and leave them without any OOB vote. Its observation-weighted result
is distinct from the chemically balanced held-out fits.

## Integrated evidence and experimental screen

```bash
uv run --project analysis --locked python analysis/accepted_screen.py \
  --accepted experiments/data_acquisition/2026-11-17-accepted-experiments \
  --sprint experiments/data_acquisition/2026-11-17-data-sprint \
  --plant-bundle plant-v3 --plant-models plant-models-v3 \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/integrated-screen
```

The integrated screen covers selected compounds, accepted natural-catalog exact
toxicity structures and measured plant-response structures. Natural membership uses
exact keys from the previously verified COCONUT snapshot and computed NPASS source
structures under user acceptance. Missing catalog membership stays unknown origin.
It exports 469 plant-protein evidence records from 181 source references; 40 Kd/Ki
records remain separately tagged as affinity endpoints, while enzyme/other activity
records retain their own endpoints rather than becoming direct binding affinities.

The corrected screen has 2,908 candidate structures, 2,637 with both accepted catalog
membership and exact toxicity, 69 with exact toxicity and plant responses, and
**49 with all three evidence axes**. The 13-member prediction Pareto front maximizes
predicted LD50 and predicted high plant-response probability. These are full-data
experimental fits, including in-sample compounds, separate from held-out scores.
Observed LD50 and contextual plant-response fractions remain separate columns.
Descriptor-space nearest distances describe coverage and are not chemical similarity
or calibrated uncertainty. Original selection names/IDs and unscorable input rows
remain recoverable. The queue is an experimental research screen, not a validated
efficacy or safety ranking.

## Conditional uncertainty and final report

```bash
uv run --project analysis --locked python analysis/accepted_uncertainty.py \
  --models experiments/data_acquisition/NEW_ACCEPTED_RUN/toxicity-models \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/uncertainty
uv run --project analysis --locked python analysis/accepted_report.py \
  --accepted experiments/data_acquisition/2026-11-17-accepted-experiments \
  --output experiments/data_acquisition/NEW_ACCEPTED_RUN/results
```

Uncertainty uses 2,000 paired bootstrap draws over 1,096 scaffold/connectivity
clusters in unchanged A, retaining paired held-out predictions. It does not refit
the models or account for source-study independence. The all-accepted expansion's
macro-F1 difference is +0.0161 with conditional 95% interval −0.0080 to +0.0363;
MAE difference −0.0079 has interval −0.0171 to +0.0018. Both intervals include zero.

The historical dated report requires its original accepted release and canonical bundle
names; it does not silently substitute these results for different inputs.
`RESULTS.md`, self-contained `walkthrough.html`, three rendered PNG/SVG figures,
original-selection scores, metric tables and a hashed manifest form the final
reading package. The figures distinguish held-out toxicity comparisons, plant
split sensitivity and full-fit prediction tradeoffs. The detailed
[dated results](accepted-sprint-2026-11-17.md) preserve that run. Its plant-derived
figures and rankings are superseded by the [candidate audit](candidate-audit-2026-11-17.md).
