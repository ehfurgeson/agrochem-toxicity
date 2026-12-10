# Experimental toxicity expansion

Working record for the 9 December 2026 expansion. Source outcomes, reproduction
commands and verification are maintained here as each source boundary completes.

- Initial branch: `research/model1-dataset-expansion`
- Initial commit: `6f830576d7897738bf3c9d9c3db447e4979de544`
- Working branch: `feat/experimental-toxicity-expansion`
- Existing unrelated classification edits remain untouched; only explicit task paths
  will be staged. Local commits are authorized; no push or merge.
- Frozen inputs/results and `notes/GOALS.md` are preserved; nothing in `notes/`
  will be staged.

## Progress

- [x] Read expansion guide and repository working/documentation instructions.
- [x] Inspect Git state and create dedicated branch.
- [ ] Verify model definitions, local inputs, baselines and protected splits.
- [ ] Process A01–A12 structured sources, one reviewable boundary at a time.
- [ ] Attempt B01–B10 and conditional C01–C07 without prolonged acquisition.
- [ ] Verify cumulative cohorts, features, duplicates and protected evaluations.
- [ ] Run required relevant checks and review local commits.

Local NICE workbooks, NPASS and ToxVal exports are already available. Inspect
those before requesting duplicate downloads. Counts remain unknown until inspected.

## Reproduction and evidence contract

Run from the repository root using the locked analysis environment:

```sh
RUN=experiments/data_acquisition/toxicity-expansion-2026-12-09
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --nice data_imports/NICE --output "$RUN/nice-v1"
uv run --project analysis --locked python analysis/toxicity_expansion_models.py \
  --cohorts "$RUN/nice-v1/cohorts.csv" --output "$RUN/nice-models-v1" --train
```

Use a fresh output directory for each rebuild. `observations.csv` contains exact
compatible evidence; `audit.csv` preserves censoring, incompatible units, mixtures,
invalid identities and suppressed copies. Source locators, original values/units,
conversion, references and source context remain available. Manifests hash inputs
and products. No raw data or generated cohorts are committed.

The six mammalian regressions use median distinct log10 native-unit values and
seven existing RDKit descriptors. Historical targets and memberships are loaded
from the accepted oral release and the archived endpoint result bundle. Expanded
training retains frozen target labels and excludes each test fold's complete
transitive scaffold/connectivity groups, including bridges introduced by new
chemistry. The 200-tree descriptor forest and training median are evaluated on
unchanged historical cases. This is chemical cross-validation, not independent
study validation. No performance gate or model promotion is applied.

## Verified initial inventory and NICE outcome

| Model ID | Target | Frozen compounds | NICE-expanded compounds |
| --- | --- | ---: | ---: |
| rat_oral_ld50 | Rat oral LD50, log10(mg/kg) | 4,234 | 5,415 |
| rat_inhalation_lc50_4h | Rat 4-hour LC50, log10(mg/L) | 591 | 591 |
| rat_dermal_ld50 | Rat dermal LD50, log10(mg/kg) | 381 | 381 |
| mouse_llna_ec3 | Mouse LLNA EC3, log10(%) | 315 | 315 |
| rat_fetal_malformation_loel | Oral fetal malformation LOEL, log10(mg/kg/day) | 180 | 180 |
| rabbit_fetal_malformation_loel | Oral fetal malformation LOEL, log10(mg/kg/day) | 89 | 89 |

The Daphnia workflow separately has 45 nominal study–compound series over 44
structures; measured concentrations and independent study holdouts remain separate.
No additional quantitative toxicity endpoints were found in the model registry;
binary toxicity and plant-response models are outside this task.

Baseline inputs: `experiments/import-expansion/other-toxicity-endpoints-v2/`
and `experiments/data_acquisition/2026-11-17-accepted-experiments/`.
The five non-oral mammalian definitions were recovered from
`02ede39:analysis/nice_endpoint_models.py`; the entire historical branch was not
restored. Original source composition, target distributions, historical metrics
and predictions remain in those immutable bundles. New inventory distributions,
reproduced baseline/expanded metrics, predictions and per-fold training support are
in `nice-models-v1/`. Input hash comparison passed after evaluation.

| Source | Status | Compatible rows | Exact retained | Outcome / limitation |
| --- | --- | ---: | ---: | --- |
| A01 NICE inhalation | redundant | 1,695 | 985 | Same 591 structures; compatible mass-unit variants inspected |
| A05 NICE sensitization | redundant | 750 | 583 | Same 315 EC3 structures; other assays excluded |
| A07 NICE dermal | incompatible | 895 | 0 | All 895 LD50 records explicitly marked mixtures |
| A09 NICE oral / CATMoS compilation | integrated | 13,509 | 7,198 | Recovers 1,181 structures beyond frozen A from existing local export |
| A12 NICE DART | redundant | 1,358 | 297 | Same 180 rat / 89 rabbit targets; malformation-specific critical fetal oral LOEL only |

Counts are normalized evidence records, not claims of independent studies. The
five NICE workbooks yielded 18,207 compatible candidates, 9,063 exact retained
records, 3,320 censored records, 4,973 exclusions and 851 suppressed copies.
Per-source counts are calculated from the exact and audit exports. Previously accepted broader oral
experiments already used some of these records; the gain is relative to frozen A,
not a claim that all 1,181 structures were newly discovered or downloaded.

The [official NICE directory](https://ice.ntp.niehs.nih.gov/downloads/DataonNICE/)
was inspected for alternate workbooks. Direct Python downloads returned an HTML
application instead of XLSX bytes, so those responses were not ingested. Existing
lowercase source workbooks are hashed in `nice-v1/manifest.json`.

Verification: four focused tests cover censoring, predictions, mixture exclusion,
unit mismatch, invalid values, salt handling, copied transformed values, distinct
studies, frozen targets and transitive evaluation leakage. All six mammalian
cohorts loaded, generated finite descriptor matrices and completed frozen-fold
median/forest evaluations. Broader suites remain pending.

## A08 TOXRIC 59-endpoint compilation

**Integrated** for rat oral and dermal LD50. Figshare article 27195339 metadata
provided the actual archive URL `https://ndownloader.figshare.com/files/49697235`.
Its documented `-log10(mol/kg)` values become `10**(-x) * RDKit MolWt * 1000`
in mg/kg. Only `rat_oral_LD50` and `rat_skin_LD50` are selected. No inhalation,
other species, LDLo or TDLo labels enter these models. The 564 MB descriptor file
was unnecessary: the 4.8 MB endpoint archive already contains SMILES and identities.
Source SHA-256: `c1f82c1908d4311d6e85b700ff61c12e9a7795d33992003e41dd2e63103187f7`.
Provider metadata does not establish a reusable license; raw data remain local.

11,025 candidate values yielded 11,015 usable records: 10,181 oral and 834 dermal,
with ten invalid/multicomponent identities excluded. Combining NICE first and
TOXRIC second suppressed 4,371 equivalent copied values. The combined evidence
has 11,002 oral structures; adding the preserved historical dermal cohort gives
894 dermal structures (513 above its 381 baseline). Oral gain above frozen A is
6,768 structures; TOXRIC's gain beyond NICE is 5,587. The expansion retains source
uncertainty and does not claim every source row is an independent study.

```sh
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --toxric "$RUN/raw/multiple_endpoint_acute_toxicity_dataset.zip" --output "$RUN/toxric-v1"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --evidence "$RUN/nice-v1/observations.csv" --evidence "$RUN/toxric-v1/observations.csv" \
  --output "$RUN/combined-v1"
uv run --project analysis --locked python analysis/toxicity_expansion_models.py \
  --cohorts "$RUN/combined-v1/cohorts.csv" --output "$RUN/toxric-models-v1" --train
```

All six frozen mammalian evaluations completed, including the enlarged oral and
dermal cohorts. Source conversion is tested against a synthetic archive, including
opposite toxicity direction and non-rat endpoint exclusion. The descriptor forest
is a reproduced fixed diagnostic; the historical descriptor-plus-Morgan dermal
winner and oral Morgan ridge have not been rerun in this boundary.
