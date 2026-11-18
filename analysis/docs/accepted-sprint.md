# Accepted-data sprint experiments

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
