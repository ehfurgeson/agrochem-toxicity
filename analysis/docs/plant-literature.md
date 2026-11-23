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
`--reference-identities CACHE_RELATIVE_SNAPSHOT --reviewed-at YYYY-MM-DD`
using the cached PubChem response under the cache root. Its separate
`review_draft.json` and preview dispositions reproduce known evidence.
