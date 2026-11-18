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
