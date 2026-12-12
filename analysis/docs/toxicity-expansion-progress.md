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

## Tested-form review, 10 December 2026

The December 9 counts and scores below describe the saved run. The cached
PubChem importer attached five rat oral observations naming salts or an ester
to four parent structures. Frozen target precedence preserved those four
historical labels. Two additional observations of a diflufenzopyr manufacturing
use product supplied the only evidence for one new parent-structure target.
Its tested composition remains unresolved. Treat the 11,606 oral structures
as the run inventory and hold this target for source review. Of 22,822 retained
mammalian observations, 6,152 ToxValDB records have provider-undetermined
experimental status. See the [review and source trace](../../docs/repository-review-2026-12-10.md).

## Progress

- [x] Read expansion guide and repository working/documentation instructions.
- [x] Inspect Git state and create dedicated branch.
- [x] Verify model definitions, local inputs, baselines and protected splits.
- [x] Process A01–A12 structured sources; record partial and blocked outcomes.
- [x] Attempt B01–B10 and conditional C01–C07 without prolonged acquisition.
- [x] Verify cumulative cohorts, features, duplicates and protected evaluations.
- [x] Run required relevant checks and review local commits.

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
| A01 NICE inhalation | integrated | 1,695 | 985 | Same 591 structures; compatible mass-unit variants inspected |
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

## Final source outcomes and verification

The [machine-readable source inventory](../resources/toxicity_expansion_sources.json)
records all A01–A12, B01–B10 and C01–C07 outcomes, plus the additional D01 lead.
It retains source versions/URLs, artifact hashes, available license/retrieval
information, counts, standalone gains and material limitations. Null means unknown.
Standalone source gains overlap and must not be summed.

| Dataset IDs | Outcome | Main limitation |
| --- | --- | --- |
| A01 NICE acute inhalation | `integrated` | Same 591 structures; compatible mass-unit variants retained. Alternate downloads returned HTML. |
| A02 Full EPA ECOTOX | `partially_integrated` | Static aqueous model context. Unknown analytical basis separated; missing identities and incompatible contexts retained in audit. |
| A03 Xia et al. 2026 | `partially_integrated` | 147 finite experimental results; 103 meet existing aquatic identity policy. Four-day juveniles; nominal unverified concentrations; comparisons/predictions excluded. |
| A04 EPA ToxRefDB | `partially_integrated` | POD-level fetal malformation LEL/LOAEL only; unresolved identities remain in audit. No acute or EC3 values in the POD export. |
| A05 NICE sensitization | `redundant` | Same 315 structures; finite mouse LLNA EC3 only. |
| A06 EPA ToxValDB | `partially_integrated` | Existing source-stage families reused; full harmonized package not restored. Missing inhalation duration unresolved. Provider-undetermined acute measurements admitted; predictions/QC failures excluded. |
| A07 NICE acute dermal | `incompatible` | All 895 LD50 rows explicitly marked mixtures. |
| A08 TOXRIC-derived 59-endpoint matrix | `integrated` | Secondary compilation, overlapping original studies and incomplete lineage. Explicit -log10(mol/kg) converted with exact-form molecular weight. License unspecified; raw data local. |
| A09 NICE oral / CATMoS experimental compilation | `integrated` | Recovers existing local source evidence beyond frozen A; some broader historical experiments already used it. Predictions excluded. |
| A10 NPASS quantitative toxicity | `blocked_schema` | All 34,975 normalized records lack route. No new oral/dermal labels inferred. Earlier route-assumed sensitivity bundle preserved. |
| A11 EFSA OpenFoodTox | `deferred` | 22.6 MB structured export acquired. UUID-linked IUCLID tables with unheaded index columns and mixed effect/reference-point types need a dedicated mapping. No regulatory reference values substituted. |
| A12 NICE DART | `redundant` | Same 180 rat / 89 rabbit malformation structures. |
| B01 EnviroTox | `partially_integrated` | 702 explicitly immobilization 48h EC50 candidates, 504 accepted. All basis unknown; not pooled with nominal/measured models. Canonical, not desalted structures; mismatched original CAS held. |
| B02 USGS CERC acute database | `blocked_schema` | ID and result CSVs acquired; 112 Daphnia rows, 109 EC. Metadata supports nominal no-movement response. MG/UG/NG fields lack explicit denominator in accessible metadata; formulation rows also require separation. No dimensional conversion guessed. |
| B03 Japan MOE / KATE experimental references | `deferred` | Official QSAR interface/documentation inspected; no straightforward bulk experimental reference export located. KATE predictions excluded. |
| B04 SkinSensDB | `blocked_access` | Original cwtung.kmu.edu.tw server timed out; publication offers no direct bulk supplement. LLNA lineage is NICEATM, already represented locally. |
| B05 Gerberick historical LLNA | `redundant` | 150 exact local NICE records explicitly cite Gerberick 2005. Historical source already integrated; no new independent table transcribed. Full row-level equivalence not re-adjudicated. |
| B06 Cosmetics Europe reference collection | `blocked_access` | Original publication located; publisher DOI/supplement route inaccessible to tool. No binary/non-animal endpoints substituted. |
| B07 OECD TG497 supporting references | `deferred` | Supporting Annex 12 routes located; spreadsheet mixes experimental references and defined-approach PoD predictions, requiring separate reference-table mapping. |
| B08 NTP CEBS prenatal studies | `deferred` | Rat/rabbit dose-group and individual-animal exports located. Deriving treatment-related malformation LOEL needs study interpretation; source-reported ToxRefDB levels used first. Historical controls excluded. |
| B09 Cached PubChem toxicity annotations | `integrated` | Bounded existing cache only; existing flatten/context/normalization reused. Original depositor retained. Ambiguous prose, mixtures and explicit predictions excluded. |
| B10 Experimental datasets underlying TEST / QSAR | `deferred` | Existing LD50_PublicCollectedData workbook and official author landing inspected. pLD50 scale/lineage remains unresolved, so no conversion guessed; other TEST model predictions excluded. |
| C01 ECHA CHEM / REACH studies | `blocked_access` | Official portal inaccessible to web tool; no additional local authorized bulk export found. Existing ECHA ToxVal source-stage records reused. |
| C02 OECD eChemPortal | `deferred` | Provider-discovery portal, not independent observations. Original-provider structured sources prioritized; no bulk study payload located. |
| C03 Japan NITE J-CHECK | `deferred` | Public search and per-chemical Japanese study reports located; no practical structured bulk route established. |
| C04 PPDB | `blocked_licensing` | Offline structured database requires license; website terms restrict copying/downloads. No authorized local PPDB bundle found. |
| C05 Agroscope TPPT | `blocked_schema` | Local SQLite Toxicity_data inspected: 37 rat p.o. rows. Generic Dose lacks endpoint/units in the native table. ProTox/ECOSAR predictions excluded; no unverified LD50 conversion. |
| C06 Additional pesticide registration studies | `deferred` | Structured regulatory compilations handled through ToxRefDB/ToxValDB. Additional dossier-by-dossier manual extraction deferred. |
| C07 Other endpoint-specific publications | `deferred` | Bounded endpoint searches completed. Generic developmental LOEL, historical controls and predictions excluded. One additional inhalation archive queued as D01. |
| D01 Bhhatarai / Gramatica fluorinated inhalation dataset | `deferred` | Experimental pLC50rat endpoint located, but four-hour exposure compatibility not established in the landing metadata. No arbitrary duration normalization. |

The A01 final audit found one additional numerical inhalation value after unit
normalization, despite no new structures; its final status is `integrated`.
Earlier stage structure counts and immutable result manifests remain unchanged.

B01 EnviroTox was acquired through its published public search/download form
for Daphnia magna. Of 11,670 test rows, 702 explicitly match 48-hour immobilization
EC50; 504 pass identity/value checks. Use canonical tested forms, never the
separate desalted structures. Unknown concentration basis remains unknown. The
cumulative aquatic builder conservatively holds 70 numerically overlapping
secondary records in its audit, leaving 434 EnviroTox records in the evidence
store. These are not asserted to be new independent experiments.

B09 reuses the bounded existing PubChem cache and existing pipeline flattening,
context and normalization. 139 compatible annotations yield 63 exact records,
38 censored, 37 unresolved/incompatible and one duplicate. Depositor/reference
JSON remains attached; explicit predictions and mixtures are excluded. This adds
four oral structures and one inhalation structure beyond the preceding pass.

Final mammalian source priority is ToxRefDB, NICE, cached PubChem, ToxValDB, then
TOXRIC. Known ToxRefDB study IDs are aligned across providers. Equivalent
TOXRIC labels are suppressed regardless of import direction. No accepted model
or frozen target is replaced.

```sh
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --envirotox "$RUN/raw/envirotox-daphnia.xlsx" \
  --identity-cache "$RUN/identity-cache-v3.json" --output "$RUN/envirotox-v1"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --pubchem-cache experiments/data/raw/pubchem --output "$RUN/pubchem-v1"
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --evidence "$RUN/toxref-v2/observations.csv" --evidence "$RUN/nice-v1/observations.csv" \
  --evidence "$RUN/pubchem-v1/observations.csv" --evidence "$RUN/toxval-v3/observations.csv" \
  --evidence "$RUN/toxric-v1/observations.csv" --output "$RUN/mammalian-final-v1"
uv run --project analysis --locked python analysis/toxicity_expansion_models.py \
  --cohorts "$RUN/mammalian-final-v1/cohorts.csv" \
  --output "$RUN/mammalian-final-models-v1" --train
uv run --project analysis --locked python analysis/toxicity_expansion.py \
  --evidence "$RUN/xia-v1/observations.csv" --evidence "$RUN/ecotox-v2/observations.csv" \
  --evidence "$RUN/envirotox-v1/observations.csv" --output "$RUN/aquatic-v2"
uv run --project analysis --locked python analysis/toxicity_expansion_aquatic.py \
  --cohorts "$RUN/aquatic-v2/cohorts.csv" --output "$RUN/aquatic-models-v2"
```

Final model coverage, compared with immutable original targets:

| Model | Original compounds | Expanded compounds | New compounds | New numerical values | Training |
| --- | ---: | ---: | ---: | ---: | --- |
| Mouse LLNA EC3 | 315 | 315 | 0 | 0 | Frozen-fold evaluated |
| Rabbit malformation LOEL | 89 | 108 | 19 | 29 | Frozen-fold evaluated |
| Rat dermal LD50 | 381 | 922 | 541 | 551 | Frozen-fold evaluated |
| Rat malformation LOEL | 180 | 213 | 33 | 76 | Frozen-fold evaluated |
| Rat inhalation LC50, 4 h | 591 | 595 | 4 | 7 | Frozen-fold evaluated |
| Rat oral LD50 | 4,234 | 11,606 | 7,372 | 8,987 | Frozen-fold evaluated |
| Daphnia nominal immobilization EC50 | 44 | 168 | 124 | 172 | Frozen joint / external study evaluated |
| Daphnia measured immobilization EC50 | 3 | 26 | 23 | 57 | Cohort/features loaded; insufficient original folds |

“New numerical values” counts distinct exact-form/value pairs beyond original
observations (basis-separated for Daphnia), conservatively ignoring independence
where lineage is incomplete. It is not the number of independent new studies.
Nominal Daphnia has 184 series versus 45 originally; measured has 26 versus 3.
A further 560 unknown-basis series span 422 structures and 596 new numerical
values; they remain evidence-only. Across all aquatic bases the evidence store
covers 554 structures, which must not be presented as nominal training coverage.

Newly reproduced fixed descriptor forest comparisons (MAE/RMSE in log10 native
units; identical historical test targets/cases for each comparison):

| Model | Baseline MAE | Expanded MAE | Baseline RMSE | Expanded RMSE |
| --- | ---: | ---: | ---: | ---: |
| Mouse LLNA EC3 | 0.7133 | 0.7133 | 0.9807 | 0.9807 |
| Rabbit malformation LOEL | 0.5600 | 0.5665 | 0.7323 | 0.7394 |
| Rat dermal LD50 | 0.6406 | 0.6610 | 0.8570 | 0.9105 |
| Rat malformation LOEL | 0.6162 | 0.5951 | 0.8346 | 0.8096 |
| Rat inhalation LC50, 4 h | 0.8395 | 0.8379 | 1.0664 | 1.0651 |
| Rat oral LD50 | 0.6336 | 0.6139 | 0.8312 | 0.8239 |
| Daphnia nominal frozen joint | 2.5062 | 0.9547 | 2.8053 | 1.2952 |
| Daphnia external study (5 cases) | 1.1140 | 2.0042 | 1.2094 | 2.2911 |

These are current-run results, not claims that every historical profile was
reproduced. Mammalian R² and Spearman, median references, predictions and training
support remain in the CSV outputs. The stricter aquatic baseline reserves the
external chemistry in every internal fold, leaving only 5–9 original training
series per fold versus 81–87 expanded series. Its internal MAE therefore differs
from the historical 1.0691. The unchanged external-study baseline reproduces
1.1140; expanded MAE worsens to 2.0042 on only five observations. Unit-conversion
samples at low/middle/high values and inverse-compound weights were checked; no
obvious parsing or dimensional error was found. The new study/chemical composition
changes training support substantially. All compatible evidence is retained.

Final checks: 12 focused importer/protection tests, 745 analysis tests, 1,078
pipeline tests, and both complete Ruff checks passed. Final input/product hash
verification, schema/finite-value checks, frozen-label comparison, protected-group
checks and Git review are recorded below. Accepted models, original folds,
source exports and historical result manifests were not changed. Raw bundles are
local; a fresh clone still needs the referenced input artifacts.

The filesystem briefly ran out of space while writing the final inventory. Only
unreferenced disposable intermediate outputs from this run were removed; raw
downloads, source snapshots consumed by the final builds, final results and
historical evidence were preserved. Approximately 420 MiB was available after
cleanup. Chunk future acquisitions to avoid this local storage constraint.

An unrelated classification commit, `9551816`, appeared concurrently in this shared
checkout. It is preserved and excluded from the toxicity work/commit summary.
Unrelated working-tree edits remain untouched. No push, merge or history rewrite
was performed.

Final artifact audit passed for 446 hashed files across source and result bundles:
12,146 unique structures regenerate their exact InChIKeys and finite features;
all 5,790 original mammalian labels remain identical; source locators are unique;
protected overlap is zero and unknown aquatic basis never enters nominal/measured
evaluation. The user subsequently freed more disk space; the final check showed
5.3 GiB available. The original cohort inventory was also cross-checked against
all target/unit pairs in `docs/data/models.csv`; no additional quantitative
toxicity endpoint was omitted.

Local toxicity commits before the final source/verification commit:
`e617724` (NICE), `2deb6bc` (TOXRIC), `37c8194` (Xia/ECOTOX),
`b5f0162` (ToxRefDB/ToxValDB), and `0d52b5a` (EnviroTox).
The final commit adds bounded PubChem ingestion, the complete source ledger and
final verification documentation. `9551816` is unrelated concurrent work and is
not included in these toxicity changes. Remaining uncommitted classification work
was not staged by this task. Nothing under `notes/` or `GOALS.md` was committed.
