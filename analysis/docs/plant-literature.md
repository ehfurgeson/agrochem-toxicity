# Plant literature acquisition

The [1 December eugenol reconstruction](plant-response-modeling.md#eugenol-source-reconstruction--1-december-2026)
recovers the complete S4–S5 paper-plate series with explicit timing and
published-comparator assumptions. It preserves the distinct cultivated and
weedy-rice panels and leaves the inaccessible Ailanthus lead queued.

## Pulegone potency recovery, 1 December 2026

The bounded profile `analysis/resources/plant_literature_pulegone_v1.json`
retrieves DOI `10.3390/plants11101296`. The new local acquisition at
`experiments/data_acquisition/2026-12-01-evidence-expansion/pulegone-acquisition-v1/`
contains four logged network requests and the CC BY primary snapshot
`PMC9143748.1` (SHA-256
`3c26edb30056c3c1e0809addf903d231098b86dafdeb0f9636114908d4b9d1a6`).
[Primary source](https://pmc.ncbi.nlm.nih.gov/articles/PMC9143748/)

`plant_pulegone.py` recovers the complete Table 2 grid offline, checking the
pinned DOI/version, species, endpoint/enantiomer headers, units, spans and
source methods. It writes `potency_audit.csv` and a completion `manifest.json`
with source/input/product hashes. Use fresh destinations; existing releases
are never overwritten. Acquisition products and source bytes are verified
before extraction, and inputs are checked again before completion.

```text
uv run --project analysis --locked python analysis/plant_literature.py --cache experiments/data_acquisition/2026-12-01-evidence-expansion/cache --output ACQUISITION --queries analysis/resources/plant_literature_pulegone_v1.json --limit 3 --fulltext-limit 1
uv run --project analysis --locked --offline python analysis/plant_pulegone.py ACQUISITION CACHE OUTPUT --reviewed-at 2026-12-01
```

To resolve the source-named enantiomers, add `--identities IDENTITY_SNAPSHOTS`.
That directory contains `sources.json` with exactly two entries naming
`(R)-pulegone` and `(S)-pulegone`, each with its relative `path`, `sha256`,
`status_code` (200), source URL and acquisition time. Each snapshot is the
PubChem PUG REST `PropertyTable` response for IUPAC name, InChIKey and
isomeric SMILES. The adapter requires a single result, the matching `(5R)` or
`(5S)` IUPAC name, pulegone connectivity, a matching recomputed full key and
one correctly assigned absolute stereocenter. Missing stereo, the opposite
enantiomer and a mismatched key fail closed.

The initial `pulegone-potency-v2/` sibling release contains **18 native slots**:
16 author-fitted IC50 values in mg/L with source-reported errors, and two
explicitly missing *Eruca sativa* root IC50s. It covers two named enantiomers,
three species and one paper. The experiments use water, sealed filter-paper
Petri dishes, triplicate dishes and five days of exposure. The paper describes
standard errors but not the computation of the tabulated fit errors; these
are not reconstructed dish-level uncertainties. Values are fitted summaries
of experimental curves, never percent inhibition at an administered dose.

This AI-reviewed source inventory adds **zero dose-response training rows**.
Full exact structures remain held for a separate identity review; occurrence
is unknown. One study cannot support a study-transfer model. The paper reports
*Eruca* root stimulation near 100 mg/L; the missing IC50 cells are neither zero
nor evidence of inactivity. Supplemental curves and soil arms remain separate,
unextracted evidence. The DOI is absent from the hash-verified plant-v5 training
table, but novelty against all native provider holdings remains unverified.
No prospective test was examined and no model was refitted.

The successor **`pulegone-potency-v3/`** resolves both source-named enantiomers
using the hash-pinned responses in `pulegone-identities-v1/`: PubChem CID 442495,
R-pulegone `NZGWDASTMWDZIW-MRVPVSSYSA-N`, and CID 638012, S-pulegone
`NZGWDASTMWDZIW-QMMMGPOBSA-N`. This is identity at the primary source's named
commercial-standard resolution (>98% purity), without a vendor-lot or independent
analytical check. All 18 slots retain their original values, errors and
missingness; the 16 fitted potencies remain separate from dose-response training.
Neither full key occurs in plant-v5 or the 740-row `experiments-v3` combined
response table. This bounded overlap check does not establish novelty across
all native provider holdings. [R identity](https://pubchem.ncbi.nlm.nih.gov/compound/442495)
[S identity](https://pubchem.ncbi.nlm.nih.gov/compound/638012)

The versioned PMC ZIP was recovered separately in `pulegone-supplement-v1/`.
Its single PDF contains Text S1, Tables S1–S2 and Figures S1–S5. The tracked
`analysis/resources/plant_pulegone_supplement_review_v1.json` pins both ZIP and
PDF hashes and records the complete inventory. Visual inspection of page S6
confirms that Figure S2 consists of nine plotted panels (three species by three
endpoints), each with R/S symbols and separate fitted lines. It supplies no
exact numeric dose-response table. The *Eruca* root panel preserves stimulation;
no monotone root fit or exact points were reconstructed. Recovery of author
numeric data or separately calibrated approximate digitization remains pending.
The initial PMC article-bin request returned HTML despite HTTP 200; the successful
versioned archive request and both response metadata are retained.

The supplement also exposes an unresolved soil-treatment discrepancy: main
section 3.3 lists 2/9/40 mg/kg, whereas Text S1(i), page S2, lists 2/9/45 mg/kg.
Both source statements are preserved. This concerns a separate environmental-fate
arm and does not change Table 2 Petri potency values.

The [23 November allelopathy follow-up](plant-allelopathy-review-2026-11-23.md)
compares named compounds across measured root-growth assays and reports
source holds for figures, fitted endpoints, and conflicting dose headers.

The [radish and garden cress pilot review](plant-pilot-literature-2026-11-23.md)
records the expanded evidence release and evaluates protected split support
for the two target species.

Run the acquisition command from the repository root. A run selects from
bounded PubMed E-utilities and Europe PMC searches. Each profile can set
provider-specific search syntax. The run uses ESearch, batched ESummary and
Europe PMC cursor paging. Provider totals count appearances within each query
and can overlap. The manifest counts reconciled documents actually screened.
[E-utilities documentation](https://www.ncbi.nlm.nih.gov/sites/books/NBK25499/) [Europe PMC API](https://www.ebi.ac.uk/Tools/webservices/services/literature/europepmc)

```text
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py --cache experiments/LITERATURE/cache --output experiments/LITERATURE/RUN --limit 18 --fulltext-limit 18
```

The repository-local `.env` can supply `NCBI_EMAIL` and `NCBI_API_KEY`.
Process environment values take precedence. Both are sent only to the
E-utilities host. Request manifests retain the public endpoint and
noncredential parameters. Failed response bodies and credential echoes
are excluded from the cache. Rate limits include retry attempts. The
client honors retry delays within its bounded retry window. Run one live
acquisition process per provider credential to preserve its pacing.
[NCBI rate guidance](https://eutilities.github.io/site/API_Key/usageandkey/)

Use a fresh output directory each time. Digest-checked raw objects and
atomic request indexes support `--offline` replay and explicit `--refresh`.
Raw objects are keyed by content, so later refreshes preserve the bytes
named in earlier manifests. Provider failures and skipped papers appear
in the request, search, and publication ledgers. An incomplete run
without a manifest can be reissued using its cache and a fresh output.

The full-text step selects the newest available PMC Cloud article version
and checks its archive checksum, open license, identifiers and retraction
metadata. Europe PMC is a fallback for open records with verified JATS
identifiers and an explicit Creative Commons license. The extractor handles
native inline grids, JATS floating tables, table alternatives, and inline
appendices. It records methods, figures and supplements with their source
locators. Versioned open PMC CSV, TSV and consistently tab-separated text
supplements can be preserved as raw tables. Image-only grids, PDFs,
spreadsheets, and unsupported layouts remain review inputs. [PMC archive documentation](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/)

Each output has `searches.jsonl`, `requests.jsonl`, `publications.jsonl`,
`source_registry.jsonl`, `extracted_evidence.jsonl` and a final
`manifest.json`. Acquisition outputs are for review. Cells retain
their native text, positions, spans and footnotes. No fitted dose,
missing value or figure height is used as a measured result. The known
monoterpene adapter can be exercised with
`--reference-identities REFERENCE_SNAPSHOT_PATH --reviewed-at YYYY-MM-DD`
using the cached PubChem response under the cache root. Its separate
`review_draft.json` and preview dispositions reproduce known evidence.

## Source-cell review

Pass a decision JSON file to `plant_literature_review.py`. Its top level
provides `reviewer`, `reviewed_at` and `observations`. Each decision
names the `publication_id`, `table`, `response_cell`, a `decision`
of `accept`, `reject` or `quarantine`, a `reason` and reviewed
assay metadata under `fields`. Acceptance requires a located methods
section. A possible shared lineage also needs a documented resolution.
An optional `control_cell` or `control_cells` specifies source-local
control observations. The arithmetic mean of multiple exact controls
retains the list of source cells and their original reported values.

The bridge reads values and qualifiers from the source cells, preserves
the original text, and runs the existing identity, context and response
gates. A requested acceptance can still enter quarantine. Ranges, blanks,
and unquantified response codes stay unresolved. A separate publisher
can turn the reviewed draft into a versioned evidence bundle.

```text
uv run --project analysis --locked python -X utf8 analysis/plant_literature_review.py ACQUISITION DECISIONS REVIEW
uv run --project analysis --locked python -X utf8 analysis/plant_evidence_release.py REVIEW SNAPSHOT_ROOT RELEASE
```

`plant_literature_biochar.py` prepares all dish-level decisions for the
2024 biochar assay. It uses the two delimited experiment supplements from
`plant_literature_followup_v1.json`, a separately saved PubChem property
response for CIDs 241, 1140, 4133 and 6569, and its checksum metadata
with `url`, `sha256` and `retrieved_at`. Keep the response under the
cache root. The resulting decision file is the input to the review bridge.

```text
uv run --project analysis --locked python -X utf8 analysis/plant_literature_biochar.py ACQUISITION IDENTITY_JSON IDENTITY_METADATA DECISIONS --reviewed-at YYYY-MM-DD
```

## Verified acquisition and review, 23 November 2026

The general profiles retrieved 74 provider records and screened 61
unique publications. The 18-paper full-text budget yielded 18 verified
open texts. A follow-up prioritized sources with complete numeric
experimental series. It retrieved six texts, five outside the general
run. Across both runs, **66 distinct publications were screened and
23 full texts were retrieved**. The final replay used the verified
local cache without network calls. The credentialed E-utilities check
returned the expected PubMed record. The ignored bundles are in
`experiments/plant-literature-2026-11-22/`, with `discovery-v3` and
`targeted-v3` discovery manifests. Of the remaining 43 publications,
31 exceeded the full-text budget and 12 lacked a reconciled PMCID.

The follow-up recovered three checksum-matched text supplements from
the biochar study. They include a codebook and two complete dish-level
tables. The reviewed bundle `biochar-evidence-v2` accounts for **2,049
records**, with 212 admitted, 216 control references excluded, and
1,621 quarantined. The admitted cohort has four full InChIKeys absent
from the imported plant-v5 and monoterpene cohorts. The descriptive
counts are 147 low, 44 intermediate, and 21 high. Seventy-two of the
low responses show stimulation. These are dish-level measurements
from one publication, with common controls in each admitted group.
[Primary biochar study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11111554/)

The review uses three positive, exactly measured water-control dish
means from the same batch, species and chemical series. A treated dish
needs three measured radicles consistent with the reported dish mean.
Zero-germination dishes retain the recorded zero but cannot establish
measured root length. The source's radish species is recorded as
*Raphanus raphanistrum* after correcting the genus spelling. The
first experiment reports three days for radish and seven for the other
species. The second experiment remains on hold for duration and seed
denominator review. Chemistry is restricted to the audited commercial
standard records. An additional check against archived Supplementary
Table S1 confirmed the reported concentrations for all 212 admitted
dishes. [Taxonomic reference](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:217826-2)

The follow-up preserved 27 signed Rehmannia responses in quarantine.
Table 5 repeats a single dose header for all three columns, while the
methods give three distinct doses. No column assignment was inferred.
The targeted batch also preserved figure-only or endpoint-incompatible
evidence and the existing flavonoid reference. The known monoterpene
replay reproduced 64 eligible observations as a reference check.
The literature outputs and reviewed releases remain separate from
the frozen training cohorts. [Primary Rehmannia study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3250401/)

The full locked suites passed 1,078 pipeline tests and 436 analysis tests.
The focused acquisition and review checks passed 22 tests. Both Ruff
checks passed. The final discovery manifests reproduced from cache, and
the reviewed release verified against its source and product checksums.
