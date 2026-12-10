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

## A02 full ECOTOX and A03 Xia 2026 aquatic expansion

**Integrated**, with concentration bases kept separate. The complete official
September 15, 2026 ASCII archive was already local at
`experiments/data/raw/ecotox/2026-09-15/source.zip` (SHA-256
`6aba4def7d6e405e8f9f44173e4fe132013f3657bb4b5491f1fcc660fd1454b1`).
The [official homepage](https://cfpub.epa.gov/ecotox/) confirms that release.
The importer joins species, chemicals, tests, results, references and provider code
dictionaries using existing `agrotox` readers/normalization. It selects D. magna,
48-hour EC50, `ITX/IMBL`, freshwater and static aqueous exposure. Explicit
formulations and incompatible concentration types remain excluded; unreported
formulation/type metadata is retained under the source's single-chemical scope.
Unknown analytical basis remains `unknown`. Publication DOI and date are optional;
missing DOI no longer prevents numerical evidence entering the expanded cohort.

The full archive yielded 5,190 candidate concentration slots, 345 exact retained
records and 78 censored records. These exact records form 234 study–compound–basis
series (the early source manifest's `compounds` field counted series; the combined
manifest and inventory explicitly distinguish unique structures from series).

The [Xia article](https://doi.org/10.1093/etojnl/vgag299) supplies the actual
`vgag299_Supplementary_Data` ZIP link. It contains Tables S1–S3 and a methods
supplement. Table S1 supplies PTX IDs/CAS; Table S2's `bmd50` is the experimentally
fitted 48-hour immobilization EC50 in µM, as defined by the article, despite the
column name. Table S3 comparison values and predicted baseline toxicity are not
imported. Nominal concentrations are explicitly unverified analytically; the
wild-type LRV_01 assay used four-day juveniles. Both facts remain in source context.
`µM * exact-form RDKit molecular weight / 1000` gives mg/L. Existing aquatic
single-organic-structure/stereochemistry rules retain 103 measurements. Of 200
source chemical slots, 53 lack finite quantitative results and 44 additional
values have unresolved/multicomponent or unsupported aquatic identities. The source
has 147 numerical results, not 200 exact training values. CC BY 4.0 applies.

```sh
uv run --project analysis --locked python analysis/toxicity_expansion_identity.py \
  --evidence "$RUN/nice-v1/observations.csv" --evidence "$RUN/nice-v1/audit.csv" \
  --table "$RUN/raw/Table S1.xlsx" --cache "$RUN/identity-cache.json"
uv run --project analysis --locked python analysis/toxicity_expansion_identity.py \
  --seed "$RUN/identity-cache.json" \
  --catalog analysis/outputs/separate-evidence-2026-11-12-v2/B_predictions.csv \
  --cache "$RUN/identity-cache-v3.json"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --xia "$RUN/raw" --identity-cache "$RUN/identity-cache.json" --output "$RUN/xia-v1"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --ecotox experiments/data/raw/ecotox/2026-09-15/source.zip \
  --identity-cache "$RUN/identity-cache-v3.json" --output "$RUN/ecotox-rebuild"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --evidence "$RUN/xia-v1/observations.csv" --evidence "$RUN/ecotox-v2/observations.csv" \
  --output "$RUN/aquatic-v1"
uv run --project analysis --locked python analysis/toxicity_expansion_aquatic.py \
  --cohorts "$RUN/aquatic-v1/cohorts.csv" --output "$RUN/aquatic-models-v1"
```

Identity lookups use local NICE/OPERA mappings first, then the existing paced
PubChem client. Successful properties, CIDs and failed CAS queries are cached.
The first cache has 83 PubChem resolutions and six failed/ambiguous CAS strings.
The enriched cache has 50,937 CAS and 50,392 DTXSID mappings. No desalted structure
is substituted for a tested salt. Each source manifest hashes the cache snapshot.

| Aquatic basis | Original series / structures | Expanded series / structures |
| --- | --- | --- |
| Nominal | 45 / 44 | 184 / 168 |
| Measured | 3 / 3 | 26 / 26 |
| Unknown | 0 / 0 | 128 / 128 |

Study–compound series use the median of distinct log10 concentrations within each
study and basis. Frozen targets/series IDs and existing joint-fold memberships are
preserved. `daphnia_transfer._fit` supplies the existing median, ridge, ridge+logP
and forest+logP models and inverse-compound weighting. Both study IDs and
transitive scaffold/connectivity groups are excluded for each frozen evaluation;
the external study is also protected from every fit. This adds external protection
to the internal baseline diagnostic, so label it newly reproduced rather than
asserting equality with historical metrics. Unknown basis is evidence-only and
is not silently pooled into nominal or measured training. Small historical
measured folds may remain no-fit; per-fold support records that explicitly.

Seven focused tests pass, including µM conversion, exact endpoint selection,
study-series/basis separation and joint study/chemical protection. All compatible
rows generated finite descriptors; nominal frozen-joint and external-study
comparisons completed. Full source/mammalian checks remain pending.

## A04 ToxRefDB v3 and A06 ToxValDB v9.7 mammalian expansion

**Integrated** for explicit compatible subsets; broader database coverage remains
partial. The official ToxRefDB README links the POD export, study summary and
PostgreSQL dump; all three downloaded successfully. The 42,435-row POD CSV avoids
restoring a database merely to obtain already curated effect levels. Select DEV,
rat/rabbit, Oral, fetal groups, provider-labeled developmental malformation and
LEL/LOAEL; NEL/NOAEL, maternal effects and other developmental effects are excluded.
794 compatible candidates yield 374 exact records after 267 repeated study/value
representations and 153 unresolved/invalid identities. Known NICE ToxRefDB study
IDs are aligned with v3 IDs during cumulative duplicate handling. The provider's
malformation categorization is accepted; no pathology re-adjudication is required.
No acute LD50, LC50 or EC3 values occur in this POD export.

ToxValDB reuses 197,857 already downloaded normalized source-stage records from
`toxval-public` and `toxval-more`, both v9.7.0. Explicit rat route/endpoint pairs,
acute context, exact positive values, compatible units and local exact-form DTXSID
mappings select 31,072 candidates. Experimental and provider-undetermined acute
measurements are accepted under the source sniff test; explicitly non-experimental
records and QC failures are excluded. Four-hour inhalation accepts the actual
source vocabulary `hours` as well as `h`/`hr`, converting mg/m³ to mg/L. Unknown
durations remain unresolved in the original normalized export. The result is
9,799 exact records, 5,687 censored records, 15,387 exclusions and 199 copies:
9,335 oral, 458 dermal and six inhalation records. The current harmonized package
was located through the official release metadata but not restored; these results
cover the available source families, not all 74 source tables.

```sh
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --toxref-pod "$RUN/raw/toxref-pod.csv" --identity-cache "$RUN/identity-cache-v3.json" \
  --output "$RUN/toxref-v2"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --toxval experiments/import-expansion/toxval-public \
  --toxval experiments/import-expansion/toxval-more \
  --identity-cache "$RUN/identity-cache-v3.json" --output "$RUN/toxval-v3"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --evidence "$RUN/nice-v1/observations.csv" --evidence "$RUN/toxric-v1/observations.csv" \
  --evidence "$RUN/toxref-v2/observations.csv" --evidence "$RUN/toxval-v3/observations.csv" \
  --output "$RUN/mammalian-v2"
uv run --project analysis --locked python analysis/toxicity_expansion_models.py \
  --cohorts "$RUN/mammalian-v2/cohorts.csv" --output "$RUN/mammalian-models-v2" --train
```

Cumulative mammalian structures are 11,602 oral, 922 dermal, 594 inhalation,
213 rat malformation, 108 rabbit malformation and 315 LLNA. Frozen target labels
and all historical test cases remain unchanged. The oral descriptor forest now
uses its original seed 20261117; other endpoints use their original seed 20261112.
The earlier NICE/TOXRIC runs used the latter seed for the oral diagnostic, so use
`mammalian-models-v2` for the final matched descriptor comparison.

Nine focused tests pass, including fetal/maternal effect separation, species,
NOAEL exclusion, censoring, source duration vocabulary and inhalation conversion.
Both full suites passed (742 analysis, 1,078 pipeline). Median and descriptor
forest comparisons completed for all six mammalian targets. Declines in dermal
and rabbit MAE do not remove evidence or replace accepted models. Conversion
samples, target domains and duplicate weighting were checked without finding an
obvious technical error. These comparisons do not rerun the historical Morgan
ridge or descriptor-plus-Morgan models.

## B01 EnviroTox evidence

The public Daphnia search/export returned 11,670 test rows. Of 702 explicitly
matching 48-hour immobilization EC50 candidates, 504 passed exact-form/value
checks; original-CAS mismatches and unresolved aquatic identities remain held.
The export does not report concentration basis, so these enter an explicit
unknown-basis evidence cohort. They are not pooled into nominal/measured fitting.
Canonical tested structures are used, never the separate desalted structures.

Reproduce with `analysis/toxicity_expansion.py --envirotox
"$RUN/raw/envirotox-daphnia.xlsx" --identity-cache "$RUN/identity-cache-v3.json"
--output "$RUN/envirotox-v1"` in the locked analysis environment, using a fresh
output directory. Cumulative aquatic construction holds 70 numerically
overlapping secondary records in its audit. Known ToxRefDB study identifiers
are also aligned across providers during cumulative duplicate handling.

Focused regressions cover effect selection, unit conversion, censoring, missing
basis, tested-form mismatch and secondary overlap. Source bytes and provenance
are retained locally; this export does not establish new independent studies.
