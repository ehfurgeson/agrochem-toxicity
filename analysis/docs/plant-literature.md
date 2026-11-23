# Plant literature acquisition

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
