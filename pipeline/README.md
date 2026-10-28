# Agrotox pipeline

Agrotox is a Python project for auditable agrochemical toxicity analysis.

The project currently provides curated CSV/TXT input loading, chemical query
validation, compound identity reconciliation, typed tables, atomic JSON storage,
Parquet persistence with dependency hashes, a PubChem source adapter, synthetic
test data, resumable batch retrieval, offline annotation flattening and snapshot
table assembly, numeric value parsing, unit/duration conversion, annotation
normalization, and test infrastructure. Endpoint matching, analysis, and a
command-line interface are planned.

## Setup and verification

Requires Python 3.12 or newer and `uv`. Run from this directory:

```bash
uv sync --locked
uv run pytest tests/test_setup.py -q
uv run pytest -q
uv run ruff check .
```

The lockfile pins runtime and development dependencies. Setup may download
dependencies; tests use local synthetic JSON and block Requests calls, including
explicit sessions. Generated test outputs should use pytest's `tmp_path`.
The test suite checks that `agrotox` imports from this project's `src/` directory
and that its version agrees with the installed distribution metadata.

Python code uses one space on each side of `=`, including keyword arguments
and parameter defaults (for example, `timeout = 1`). Ruff linting is enabled;
its formatter excludes Python files because it cannot preserve this spacing.

If the default uv cache is unavailable in a sandbox, prefix each uv command with
`UV_CACHE_DIR=.uv-cache`. This project-local cache is ignored by Git.

## Project layout

- `pyproject.toml`: package metadata, dependencies, and tool configuration.
- `uv.lock`: pinned dependencies.
- `src/agrotox/`: package source code.
- `examples/inspect_snapshots.py`: runnable offline ingestion, normalization, and source previews.
- `tests/conftest.py`: shared fixtures and Requests network blocking.
- `tests/test_setup.py`: package installation and offline infrastructure checks.
- `tests/fixtures/`: synthetic JSON and [fixture documentation](tests/fixtures/README.md).

Synthetic data is for testing only and must never be submitted as live chemical
queries or cited as measured toxicity.

## Chemical queries

`agrotox.inputs.classify_query` strips surrounding whitespace and returns a
`(kind, value)` pair. ASCII decimal strings represent positive PubChem CIDs:
`"009750"` and `"9750"` both return `("cid", "9750")`. Blank inputs and all-zero
CIDs raise `ValueError`. All other nonblank strings are names, including
`"1,8-cineole"` and strings containing non-ASCII digits.

`agrotox.inputs.query_key` returns the full SHA-256 hex digest of the query kind
and canonical text, separated by a colon. Names use stripped, casefolded text;
internal whitespace remains significant. Keys are safe filename components and
stable across processes. Different chemical synonyms retain distinct keys until
their compound identities are resolved.

The `Query` type in `agrotox.contracts` keeps the trimmed input spelling in
`query`, separately from its derived key, and allows optional curated group,
subgroup, HRAC group, and source-note fields. Merging equivalent records retains
the first spelling.

Run the focused query checks with `uv run pytest tests/test_inputs.py -q`.

## Curated input files

Use `agrotox.inputs.load_queries(Path("chemicals.csv"))` to load a CSV or TXT
file. Files use UTF-8, with an optional BOM. Empty files return an empty list;
missing files raise `FileNotFoundError`. Blank rows and comments beginning with
`#` in the first cell or at the start of a TXT line are ignored.

Headered CSV uses `query` and any of `chemical_group`, `subgroup`, `hrac_group`,
and `source_note`, in any order. Headers and values are trimmed. The first
noncomment row is treated as a header when any cell matches one of these field
names; it must include `query`. Duplicate or unsupported headers, missing or
extra cells, blank queries, and malformed quoting raise `ValueError` with the
input path. Quote names containing commas in CSV:

```csv
query,chemical_group,source_note
"1,8-cineole",natural_product,curated selection
009750,,numeric CID
```

Headerless CSV uses its first column and ignores subsequent columns. TXT uses
one whole query per line, so `1,8-cineole` needs no quoting. Only `.csv` and
`.txt` extensions are supported, case-insensitively.

`agrotox.inputs.merge_queries` accepts an iterable of `Query` records, including
combined file inputs and manually supplied queries. Both loading and merging
return one record per canonical key in first-seen order, keeping the first
trimmed spelling. Blank or absent metadata can be enriched by a nonempty value;
conflicting nonempty values in any curated field raise `ValueError` naming the
query and field. Metadata comparisons are case-sensitive after trimming. Input
records are not mutated, and unsupported fields or nonstring values are rejected.

## Compound identities

`agrotox.identity.reconcile_compounds(queries, snapshots)` combines selected
queries with hand-built or retrieved identity snapshots. Each snapshot is keyed
by its input query spelling and contains a positive integer `cid`, a single
`properties` record, and a `metadata` mapping. The properties record is not a
REST response envelope. This function performs no disk or network operations.

Aliases resolving to the same CID share one `PUBCHEM:<CID>` compound row.
Queries without snapshots remain unresolved as `QUERY:<query_key>`, preserving
their place in the selected compound universe. Rows retain `input_queries` and
distinct `source_notes` as lists in first-seen order. Blank classifications can
be enriched; conflicting nonempty group, subgroup, or HRAC labels raise errors.
Distinct CIDs remain distinct, including salts and esters.

Missing structures remain null. Stereochemical and connectivity SMILES occupy
separate fields. Molecular weight is a positive finite float when supplied.
Retrieval status comes from snapshot metadata, independently of identity status;
a resolved compound can have pending or missing toxicity data.

`agrotox.tables.compound_table(rows)` constructs a Polars DataFrame with an
explicit nullable schema, including typed lists, integer CIDs, and Float64
molecular weights. Empty inputs retain the same schema.

See [identity decisions](docs/decisions.md) for field precedence and conflict
policies. Run the focused checks with `uv run pytest tests/test_identity.py -q`.

## Raw JSON storage

`agrotox.storage.write_json(path, payload)` creates missing parent directories
and writes UTF-8 JSON with readable Unicode. It flushes a unique temporary file
beside the destination, then atomically replaces the destination. A failed write
or replacement leaves any prior destination intact and removes the temporary
file. Nonfinite numbers such as NaN or infinity are rejected.

Paths are always derived from an explicit data root:

- `query_path(root, query)`: `raw/pubchem/queries/<query_key>.json`.
- `compound_path(root, cid, component)`: `raw/pubchem/<CID>/<component>.json`,
  where `component` is `properties`, `toxicity`, or `metadata`.

These path helpers validate identifiers and do not create directories. Each JSON
write is atomic on its own; writing a multi-file snapshot is not a transaction.
See [storage guarantees](docs/decisions.md#json-storage) for details. Run the
focused checks with `uv run pytest tests/test_storage.py -q`.

## Cache validation

`agrotox.storage.read_snapshot(root, query)` reads the selected query alias and
validates its CID, raw property envelope, metadata, and toxicity envelope. A
missing alias returns `None`; a present alias referencing missing or corrupt
bundle files raises `ValueError`. Filesystem permission errors propagate.
The returned snapshot contains the single property record while saved raw JSON
remains unchanged.

`complete_record(root, cid)` checks a bundle independently of aliases. Valid
`found` and `missing` records are complete; absent, corrupt, and `pending` records
are not. Pending snapshots expose identity properties with `toxicity = None`,
without reading an older toxicity file. Missing sections require the explicit
`{"missing_section": "Toxicity"}` payload; malformed responses are errors.

Metadata must identify PubChem and the matching CID, supply a timezone-aware UTC
`retrieved_at`, and declare `found`, `missing`, or `pending`. Property responses
must contain exactly one matching CID. Found toxicity responses require a
PUG-View `Record` with the matching `RecordNumber`, `RecordType` of `CID`, and a
`Section` list or null.

The [cache recovery table](docs/decisions.md#cache-state-and-recovery) describes
interrupted writes and the required refresh ordering.

## Typed tables and provenance

`agrotox.tables.frame_from_rows(rows, schema)` builds a Polars table against an
explicit schema. Empty and all-null columns retain their specified types;
invalid numeric text raises rather than becoming null. Stage schemas are
defined as their corresponding data products are introduced.

`agrotox.storage.save_table(path, frame, sources, code_version = "0.1.0")` writes
native Parquet using the frame's own column order and types, including nested
lists and structs. No pandas or PyArrow installation is required. It also writes
a sibling sidecar: `compounds.parquet` produces `compounds.metadata.json`.
The sidecar contains a UTC generation timestamp, code version, row count, and
SHA-256 hashes keyed by the supplied dependency paths.

Supply every file consumed by the stage, including query aliases, metadata, raw
and processed inputs, configuration, and implementation files. Hashes are
computed before outputs change. Missing dependencies raise; output paths may not
overwrite dependencies. Callers keep dependencies stable during computation and
saving so the hashes describe the inputs actually used.

`agrotox.tables.read_table(path, schema)` reads a required Parquet file and checks
exact column names, order, and types without casting. Missing or corrupt files
raise; a valid typed empty table succeeds. Omit `schema` to read the file's own
schema without an expected-schema check. This reader does not validate sidecars.

Table and sidecar files are replaced individually, not as a transaction. See
[table persistence decisions](docs/decisions.md#typed-table-persistence) for the
failure boundary. Run the focused checks with `uv run pytest tests/test_tables.py -q`.

## PubChem source adapter

`agrotox.sources.pubchem.PubChemClient` provides three operations:

- `resolve(query)`: return a positive integer CID. Numeric queries bypass HTTP;
  name lookup requires exactly one CID. Empty results raise `LookupError`, while
  ambiguous or malformed results raise `ValueError`.
- `properties(cid)`: request Title, MolecularFormula, MolecularWeight, SMILES,
  ConnectivitySMILES, InChI, InChIKey, and IUPACName, returning the validated
  original REST envelope.
- `toxicity(cid)`: retrieve the PUG-View Toxicity section. Its HTTP 404 returns
  `None`; successful responses return the validated original envelope.

The adapter accepts an injected HTTP client, and `agrotox.contracts.Source`
defines the smaller resolve/properties/toxicity boundary for orchestration and
fake sources. Construction performs no network request. Requests use a finite
connect/read timeout of `(10, 40)` seconds. Names are trimmed and URL-encoded as
one path segment, preserving punctuation and Unicode.

Only the Toxicity section's 404 means observed absence. Identity 404s and other
HTTP failures propagate as errors, as do transport failures and malformed JSON.
Successful property and toxicity responses use the same envelope validators as
the cache reader. The adapter performs no storage writes or toxicity-value
interpretation.

Redirects are disabled. HTTP 200 is accepted as successful; redirects and
asynchronous responses raise errors.

The default retry policy allows four retries after the first attempt, with
backoff delays of 1, 2, 4, and 8 seconds. It retries HTTP 429/500/502/503/504,
timeouts, and connection failures. SSL errors, permanent HTTP failures, malformed
JSON, and invalid envelopes do not retry. Exhaustion raises the final error.
`retries = 0` disables retries.

Request starts are paced at least 0.25 seconds apart, including failed attempts
and successive operations on the same client. The first request starts
immediately. A valid `Retry-After` integer-seconds or HTTP-date value can extend
backoff; malformed or expired values never shorten backoff. Pacing and retry
delays overlap, rather than being added together.

The constructor accepts `interval`, `retries`, and injected `clock`, `wall_clock`,
and `sleep` callables. The clock returns monotonic seconds; the wall clock returns
Unix epoch seconds for date headers. Production defaults use Python's time
functions. Requests session adapter retries are explicitly disabled, including
when a configured session is supplied. Other injected transports must perform
one attempt per `get` call. A client coordinates sequential calls; it is not a
shared concurrent rate limiter.

Run offline checks with `uv run pytest tests/test_pubchem.py -q`. Tests use fake
HTTP responses and fake clocks, forbid real sleeping, and make no live PubChem
requests.

## Resumable retrieval

`agrotox.retrieval.fetch_one(source, root, query, force = False)` retrieves one
curated query. `fetch_batch(source, root, queries, force = False)` validates and
merges the full selection before any requests, then continues independent queries
after remote or storage failures. Empty batches return an empty list; invalid or
conflicting batch inputs raise before writing files.

Each result contains `query`, nullable `cid`, `status` (`fetched`, `skipped`, or
`error`), `stage`, `error_type`, and `message`. Successful results have null error
fields. Error stages identify validation, cache access, resolution, property
retrieval, or the specific bundle write/request that failed.

Complete found/missing bundles are reused. Aliases that resolve to the same CID
share a bundle, and a new alias can reuse a complete bundle after resolution.
Alias files retain their first spelling and save the current curated input in
`input_metadata`. Corrupt cache content is repaired; filesystem access failures
are reported as errors. Pending snapshots reuse valid identity properties and
retry toxicity without another name or properties request.

`force = True` re-resolves the query and refreshes its evidence. Pending metadata
is committed before properties are replaced, followed by the alias, toxicity,
and terminal found/missing metadata. A failed toxicity request leaves readable
identity and hides any older toxicity file. Archive the selected data root before
force refresh when retaining evidence for a publication or report. Serialize
access to the data root; multi-file bundles are not transactions.

Run offline checks with `uv run pytest tests/test_retrieval.py -q`. A separate
[live checkpoint record](docs/live_retrieval_check.md) describes reviewed real
queries, snapshots, and cache reuse; live data is not a test fixture.

## Source annotations

`agrotox.parsers.pubchem.flatten_sections(payload, cid = 101, raw_file = "saved.json",
retrieved_at = "2026-01-01T00:00:00Z")` walks nested PUG-View sections without
reading files or making requests. It returns annotation records with section
paths, record title, Information name/description, raw value and representation
kind, references, source URLs, Information URL, file location, and retrieval time.
Missing or null child sections and Information lists are empty.

`extract_values(value)` preserves StringWithMarkup text and numeric units.
Singleton numeric lists produce one scalar representation; lists with multiple
numbers stay together as `NumberArray`. Unknown representations remain
JSON-serialized for review. The full original Information object is also retained
in `information_json`, including markup and unfamiliar fields.

Each referenced source has its number, name, URL, and original `reference_json`.
Dangling reference numbers retain null source metadata. Distinct source records
sharing a reference number are all retained. Reference lists and source ordering
are canonicalized for stable identities, independently of traversal order.

Annotation IDs hash the compound, source context, full Information/value content,
and references. They exclude query aliases, file paths, timestamps, and traversal
positions. Reordering sections, Information entries, or reference declarations
does not change IDs for unchanged annotations. Repeated content keeps its rows
and can share an ID. Flattening does not identify independent studies or extract
standardized toxicity measurements.

See [annotation decisions](docs/decisions.md#annotation-content-and-provenance).
Run focused checks with `uv run pytest tests/test_flatten.py -q`.

## Selected snapshot tables

`agrotox.workflow.parse_snapshots(root, queries)` returns `(annotations, compounds)`
as typed Polars DataFrames. It validates the selection, reads its query aliases,
loads each referenced CID bundle once, reconciles identities, and flattens each
found toxicity payload once. It performs no requests or writes.

Only selected queries contribute rows. Aliases resolving to the same CID share
one compound row and do not multiply annotations. Missing aliases remain
unresolved, even when an unrelated CID directory exists. Pending and missing
toxicity retain compound identities and explicit statuses without annotations.
Classification comes from the current curated selection, rather than saved alias
input metadata. Corrupt selected evidence raises; unrelated caches are not read.

The annotation schema retains typed section/reference lists and a List(Struct)
`sources` column, including complete reference JSON. Empty selections and found
records without annotations produce typed empty annotation tables. Compound
denominators include unresolved queries and compounds with no annotation data.

Run the synthetic integration checks with `uv run pytest tests/test_parse.py -q`.
They establish four compounds and seven annotations under a blocked network,
including alias invariance, nested Parquet round-trips, and unchanged raw hashes.

The runnable example accepts a curated input file and/or positional names/CIDs:

```bash
uv run python examples/inspect_snapshots.py --data .live-smoke/2026-10-15 caffeine "citric acid" 2244
uv run python examples/inspect_snapshots.py --data data --input chemicals.csv
```

Use the first command with the locally saved checkpoint cache; the second
illustrates supplying your own files. The example prints compound/status tables,
normalization counts, and source-linked exact, threshold, range, and review
previews when available. Check each preview's parse status: a parsed range or
threshold can still require review. The example does not fetch missing queries
or save products. The [checkpoint record](docs/live_retrieval_check.md#offline-ingestion-tables)
lists the separately verified Parquet outputs from the saved real cache.

## Study and benchmark context

Normalized measurements, EPA comparison inputs, and consolidated comparison
records retain nullable string fields for `study_type`, `duration_class`,
`effect`, `evidence_basis`, `benchmark_response`, `benchmark_response_type`,
`model_name`, `model_id`, `confidence_level`, and `study_id`. Definition fields
with these names require exact matching values; missing values fail configured
equalities. Numeric response and confidence text retains the source's spelling
and scale rather than assuming percentages or fractions.

Consolidation keeps differing study or benchmark context in separate records.
PubChem extraction currently leaves these fields null. Tables saved under an
older schema must be regenerated before reading with the expanded measurement
or comparison-record schema; acute coverage still accepts the original minimal
comparison input when no extra context is configured.

Run the focused checks with `uv run pytest tests/test_comparisons.py -q`.

## Shared endpoint policy

`agrotox.endpoints.ENDPOINT_UNITS` maps acute endpoints to their standard
units: LD50 uses `mg/kg`, while LC50 and EC50 use `mg/L`.
`POINT_OF_DEPARTURE_UNITS` maps NOAEL, LOAEL, BMD, and BMDL to their allowed
`mg/kg` and `mg/kg-day` units. Both mappings are read-only. Definition matching,
EPA hazard eligibility, and unit conversion share these policies; PubChem
annotation extraction consults the acute policy only.

An entry describes endpoint/unit support, not study comparability. Source label
recognition, explicit context requirements, and conversion rules still apply;
adding an entry alone does not implement a new endpoint end to end. Unsupported
definitions raise `ValueError`; unsupported unit conversions return
`(None, None)`.

Run the focused checks with `uv run pytest tests/test_units.py tests/test_definitions.py tests/test_matching.py tests/test_normalize.py tests/test_epa_hazard.py -q`.

## Units and durations

`agrotox.units.normalize_unit(unit, endpoint, medium = None)` returns a standard
unit and multiplier. It does not extract numbers from text or infer context.

For NOAEL, LOAEL, BMD, and BMDL, mass doses convert to `mg/kg`; explicitly
daily doses convert to `mg/kg-day`. Supported daily spellings include
`mg/kg-day`, `mg/kg/day`, `mg/kg/d`, `mg kg-1 day-1`, and `mg/kg bw/day`,
with g/mg/ug and Unicode microgram variants. A daily dose is never converted
to a total dose. Concentrations, ppm, and weekly doses remain unsupported
for these endpoints and return `(None, None)`. Source extraction requires its
own endpoint recognition rules.

| Endpoint | Accepted mass/denominator | Standard unit | Multipliers for g / mg / ug |
| --- | --- | --- | --- |
| LD50 | g/kg, mg/kg, ug/kg | mg/kg | 1000 / 1 / 0.001 |
| LC50, EC50 | g/L, mg/L, ug/L | mg/L | 1000 / 1 / 0.001 |

Both `µg` and `μg` mean micrograms. Case and whitespace variants and equivalent
inverse-denominator spellings such as `mg kg-1` and `mg L-1` are accepted. Explicit
trailing `bw` or `body weight` is accepted for dose units. Dose/concentration
mismatches and unsupported units return `(None, None)`.

Ppm converts to mg/L only for LC50/EC50 with an explicit `water` or `aqueous`
medium. This is an approximation for a dilute solution with density near 1 kg/L,
not a general ppm conversion. Air, seawater, unknown media, and organism labels
do not enable it. No molecular-weight-based or gas conversions are implemented.

`duration_hours(value, unit)` converts numeric hours (`h`, `hr`, `hrs`, `hour`,
`hours`) or days (`d`, `day`, `days`) into Float64-compatible hours. Missing values
and unsupported units return `None`. Negative, nonfinite, or overflowing durations
raise `ValueError`; Boolean and nonnumeric values raise `TypeError`. Zero remains
zero at this conversion boundary; missing never becomes zero.

Examples: `normalize_unit("μg / L", "EC50")` returns `("mg/L", 0.001)`, and
`duration_hours(4, "days")` returns `96.0`. Run the focused checks with
`uv run pytest tests/test_units.py -q`.

## Numeric values and uncertainty

`agrotox.normalize.parse_value(text)` returns a `ParsedValue` record for one
positive finite numeric result with a supported unit, or `None` when extraction
is invalid or ambiguous. It retains the raw unit and does not convert values.

| Text | Qualifier | Scalar | Lower bound | Upper bound |
| --- | --- | --- | --- | --- |
| `560 mg/kg` | `=` | 560 | null | null |
| `≥1e3 mg/kg` | `>=` | 1000 | null | null |
| `3–5 mg/L` | `range` | null | 3 | 5 |

The record fields are `value_numeric`, `value_lower`, `value_upper`, `qualifier`,
and `unit_raw`. ASCII inequalities and Unicode `≤`/`≥` retain their thresholds.
Ranges use a shared trailing unit and an ascending pair separated by a hyphen,
en dash, em dash, or `to`. No midpoint or bound becomes an exact scalar.

Supported numeric notation includes properly grouped thousands commas, decimal
points (including `.5`), and scientific exponents. Endpoint labels and explicit
hour/day durations can accompany a result; other unconsumed numbers cause
rejection. Numeric boundaries prevent unsigned substrings of negative or
malformed values from being selected.

Zero, negative/nonfinite values, overflow/underflow to zero, reversed/equal ranges,
competing values, approximation prose, and error-bar notation return `None`.
Unsupported verbal comparisons such as `less than` also return `None`, rather
than becoming exact values. Unary plus signs and inequality-prefixed ranges are
unsupported. Missing text returns `None`; nontext inputs raise `TypeError`.

Run focused checks with `uv run pytest tests/test_values.py -q`. This helper
extracts numeric expressions; annotation context and parse-status assignment
are handled separately by `normalize_annotation`.

## Annotation normalization

`agrotox.normalize.normalize_annotation(annotation)` returns one row retaining
all source fields, with endpoint, species/group, exposure route, duration,
medium, numeric values, standardized units/values, formulation flag, status,
and review notes. It does not modify the input or consult comparison definitions.

- `complete`: one supported endpoint and a valid compatible conversion, with no
  detected ambiguity or formulation context. Optional context may remain null.
- `partial`: a supported endpoint is present, but the value, conversion,
  attribution, or context requires review.
- `failed`: no supported endpoint can be identified. The annotation remains
  available, with its source evidence and review reason.

Context comes from section headings, Information name/description, and raw value
text. Chemical titles, compound metadata, reference names, and serialized metadata
do not supply context. Specific trout/minnow/Daphnia aliases override generic
names. Conflicting species, routes, durations, endpoints, or media remain partial,
with ambiguous fields left null. Missing or unrecognized species/route alone can
still accompany a complete numeric extraction; nothing defaults to rat, oral,
96 hours, or water.

A single `Concentration:` field isolates the value and duration until the next
semicolon or opening parenthesis, excluding age, hardness, and confidence-interval
numbers. Multiple or empty concentration fields cannot fall back to ancillary
values. Explicit age and follow-up/observation periods are not exposure durations.
Equivalent explicit durations such as four days and 96 hours agree; conflicting,
nonpositive, nonfinite, or unsupported exposure durations require review.

Numeric arrays, unfamiliar value shapes, formulations/mixtures/extracts, and
unstructured multi-sentence or interaction evidence cannot become complete
measurements. Scalar thresholds and both range bounds use the same conversion
factor. Conversion overflow or underflow leaves standardized quantities null.
`complete` describes extraction, not study quality, safety, or independent studies.

`normalize_rows(annotations, compounds)` applies the same rules and joins selected
compound metadata by ID, returning one typed row per annotation in source order.
It preserves structured provenance and noncolliding extra annotation columns.
Missing compound identities, duplicate compound rows, malformed schemas, and
columns colliding with derived fields raise errors. Empty inputs retain the
measurement schema, including Float64 values and Boolean formulation flags.

Run focused checks with `uv run pytest tests/test_normalize.py -q`. The synthetic
integration produces seven rows: five complete, one partial array, and one failed
narrative. Saved real-cache observations are recorded in the
[normalization checkpoint](docs/live_retrieval_check.md#offline-annotation-normalization).

## Point of departure comparisons

NOAEL, LOAEL, BMD, and BMDL definitions require an explicit `standard_unit`
(`mg/kg` or `mg/kg-day`). Matching also requires `evidence_basis` to be
`observed` for NOAEL/LOAEL or `model_derived` for BMD/BMDL. Reported qualifiers
are preserved: an exact NOAEL or BMDL is not rewritten as an inequality.

These definitions default to `summary_mode: availability`: comparison records
and exact/censored/range counts remain available, while medians/minima/maxima
stay null. Records expose this choice as `summary_eligible`. Acute definitions
retain their default `summary_mode: potency`; either mode can be set explicitly.

A point of departure definition requesting `summary_mode: potency` must specify
`species`, `preferred_route`, `preferred_duration_hours`, `study_type`, and
`effect`. BMD/BMDL also require `benchmark_response`, `benchmark_response_type`,
and `model_name`; BMDL additionally requires `confidence_level`. Invalid or
incomplete policies raise `ValueError`. Every configured field must match the
observation, so a missing duration or unknown benchmark interpretation cannot
silently enter a potency summary. These requirements constrain comparisons;
they do not establish study quality or justify a safety conclusion. A BMDL
summary describes reported lower bounds, not BMD point estimates.

Run the focused checks with `uv run pytest tests/test_pod_comparisons.py -q`.

## Endpoint definitions and matching

`agrotox.coverage.load_definitions(path)` loads a nonempty YAML mapping of named
policies. `validate_definitions(mapping)` validates an in-memory mapping and
returns an independent copy. Invalid YAML, duplicate keys, unknown fields, and
invalid policy values raise `ValueError`; file I/O errors propagate.

Every policy requires `endpoint` (`LD50`, `LC50`, `EC50`, `NOAEL`, `LOAEL`,
`BMD`, or `BMDL`). Optional matching
fields are `organism_group`, `species`, `preferred_route`,
`preferred_duration_hours`, and `standard_unit`. Durations must be positive finite
numeric hours; units must be canonical and endpoint-compatible (`mg/kg` for LD50,
`mg/L` for LC50/EC50). String fields must be nonempty. `endpoint_family`, `label`,
and `context_note` are display metadata and do not affect matching. Context names
use the canonical normalized spelling; definitions do not normalize aliases.

`matches(record, definition)` checks one row. `matching_expr(definition)` builds
the same predicate for a normalized Polars measurement table:

```python
from agrotox.coverage import load_definitions, matching_expr

rules = load_definitions("tests/fixtures/comparisons.yaml")
selected = measurements.filter(matching_expr(rules["trout_96h"]))
```

Matching requires a complete, explicitly non-formulation row with a compatible
standardized unit and a positive finite scalar/threshold or ascending pair of
range bounds. Ranges must have a null scalar; scalar results must have null range
bounds. Qualifiers retain their meaning. Missing values and invalid numeric
shapes are ineligible. The row helper rejects malformed field types; the
expression expects normalized measurement columns and their declared types.

Every configured context is a required equality. In particular, `preferred_*`
does not supply a default: absent route or duration fails a rule that requires
it. Unconfigured context can remain missing. Thus a fish LC50 row can satisfy a
broad fish rule while failing a rainbow-trout 96-hour comparison. Neither API
changes rows or fills context from policy metadata.

Small synthetic policies are in `tests/fixtures/endpoints.yaml` and
`tests/fixtures/comparisons.yaml`. Run focused checks with
`uv run pytest tests/test_definitions.py tests/test_matching.py -q`.

## Compound endpoint coverage

`agrotox.coverage.coverage_tables(compounds, measurements, definitions)` returns
two Polars tables. The matrix retains `compound_id`, `input_queries`, and
`chemical_group`, followed by one Int64 binary column per named policy. A one
means at least one eligible annotation, including valid thresholds and ranges.
Repeated annotations and aliases cannot increase a compound's availability.

The group table contains `chemical_group`, `endpoint` (the policy name),
`compounds_with_data`, and `total_compounds`. Denominators come from the selected
compound universe, including unresolved queries and resolved compounds with no
matching evidence. Null groups and groups with zero matches remain present.
Identical duplicate compound rows collapse; conflicting duplicate identities,
null IDs, invalid schemas, orphan measurements, and policy names colliding with
matrix identity columns raise `ValueError`. Reconcile aliases before counting.
Empty inputs retain typed columns, and neither input table is modified.

For a hands-on demonstration, run the scripts in `examples/`. They cover
retrieval, offline inspection, and matching evidence, with reproducible
commands.

## Comparison records

`agrotox.analysis.comparison_records(measurements, definitions)` returns one
Polars table of comparable records. Eligibility is shared with
`agrotox.coverage.matching_expr`, so a record exists only where a configured
comparison applies.

Records consolidate by comparison, compound, endpoint, species, exposure route,
duration, standardized unit, qualifier, and the standardized value or bounds.
Equal values from different studies collapse into one record that keeps
`support_ids` (unique annotation identifiers), `support_count`, and `supports`,
a nested list of the original value text and source reference for every
supporter. Thresholds and ranges keep their own qualifiers and are never
reclassified as exact values. `organism_group` is not part of the consolidation
key, because a definition that constrains it already fixes that value.

Consolidation is equal-value consolidation. It is not evidence of independent
studies, and repeated observations are not removed. Records are ordered by
definition order and then by the consolidation fields, so the same inputs always
produce the same rows. Missing required measurement columns and null compound
identities raise `ValueError`.

Run the focused checks with `uv run pytest tests/test_comparisons.py -q`.

## Compound and group summaries

`agrotox.analysis.compound_summaries(records)` returns one row per compound
and comparison: `n_records`, `n_exact`, `n_censored`, `n_ranges`, and the
`exact_median`, `exact_min`, and `exact_max` of the consolidated exact
results. Thresholds and ranges are counted separately and never enter the
median. A compound with many studies contributes one summary row.

`agrotox.analysis.group_summaries(summaries, compounds, definitions)` describes
each comparison and chemical group: `total_compounds`,
`compounds_with_data`, `compounds_with_exact`, `compounds_with_censoring`,
`compounds_with_ranges`, and the `median_of_compound_exact_medians` with its
minimum and maximum. Every observed group appears for every comparison,
including unexpected groups and groups with no matching evidence, and the
denominators come from the selected compound universe. The group median is the
median of compound medians, so a heavily studied compound cannot dominate the
group description. A group with no exact values keeps a typed null median.

`agrotox.analysis.comparison_tables(compounds, measurements, definitions)`
returns the records, compound summaries, and group summaries together.
Conflicting duplicate compound identities raise `ValueError`.

Run the focused checks with `uv run pytest tests/test_comparisons.py -q`.

## Extraction audit and review queue

`agrotox.analysis.extraction_audit(compounds, annotations, measurements, records)`
returns one row per selected compound with the counts of saved annotations,
complete, partial, and failed measurements, the number of comparison records,
and an `availability_reason`. The reasons are applied in a fixed order: an
unresolved query, an unfinished or failed toxicity request, an absent toxicity
section, an empty saved section, no supported complete measurement, complete
measurements outside every comparison context, and finally comparable data.
The first applicable reason explains the compound, so a compound that is both
unresolved and pending is reported as unresolved.

These states describe PubChem retrieval. They are not a general statement
about a chemical, and "no comparable data" never means "no hazard".

`agrotox.analysis.review_queue(measurements)` returns the partial and failed
measurement rows with their parse notes and full source provenance, so a
reviewer can read the original evidence beside the reason extraction did not
succeed. Complete rows are excluded.

Run the focused checks with `uv run pytest tests/test_audit.py -q`.

## Offline workflow

`agrotox.workflow.build_offline(root, queries, definitions)` composes every
analysis table from the selected snapshots and returns an `OfflineAnalysis` with
the named tables and the raw files they were built from.

The tables are `compounds`, `annotations`, `measurements`, `coverage`,
`coverage_by_group`, `comparison_records`, `compound_summary`, `group_summary`,
`audit`, and `review_queue`. The same selection, evidence, and definitions
always produce the same rows, and the composition makes no network request.

`analysis.dependencies` maps every consumed raw file to its SHA-256 digest, so a
manifest can record exactly which evidence produced a result. The workflow only
reads: it never writes to, moves, or refreshes the raw cache. A pending bundle
contributes its identity and its properties, but its toxicity file is not read
and is not listed as a dependency.

A selected query without a saved alias still belongs to the compound universe
as an unresolved identity, so the denominators keep it while the evidence
tables stay empty for it. Unselected cached records never enter the output.

Run the focused checks with `uv run pytest tests/test_workflow.py -q`.

## EPA compound identity

`agrotox.sources.comptox.ComptoxClient` reads EPA CompTox chemical records.
It sends the API key in a request header only, so the key never appears in a
URL, a cached snapshot, or an error message. Construction performs no request,
and the client needs `COMPTOX_API_KEY` in the environment or an explicit
`api_key` argument before it can be used. The exact-search endpoint documents
its 400 response as "data not found", so a term with no match is an empty
result and not an error; the near-miss identifiers the provider offers with it
are returned alongside the result.

`agrotox.epa_identity.resolve_identities(root, compounds, client)` searches EPA
for every selected compound, reusing any cached search, and returns the
candidate table and the crosswalk. A compound is searched by its full InChIKey
first and by its preferred name afterwards.

`agrotox.epa_identity.identity_candidates(compounds, evidence)` keeps every
candidate with its identifiers and the strength of its match: `exact_structure`,
`connectivity_only`, `name_only`, or `none`. The strength compares the
compound's InChIKey with the candidate's own chemical record, because the
search response does not carry a structure. The candidate row keeps that
record's formula, structure, and assay counts, and the provider's near-miss
suggestions are kept for a search that found nothing.
`agrotox.epa_identity.identity_crosswalk(compounds, candidates)` gives each
compound one status: `approved`, `unresolved`, or `needs_review`, with the
reason and the number of candidates. Only a single candidate with the same
full InChIKey is approved. `agrotox.epa_identity.identity_review_queue` returns
the rows that need a human decision.

The PubChem CID stays the internal compound key. A DTXSID is an external
resolved identifier, and an unresolved or ambiguous mapping never triggers
downstream retrieval. The raw EPA responses are cached under
`raw/comptox/chemical/search/` and can rebuild the crosswalk offline.

Run the focused checks with `uv run pytest tests/test_epa_identity.py -q`.

## ToxCast assay evidence

`agrotox.toxcast.fetch_toxcast(root, crosswalk, client)` retrieves the in-vitro
bioactivity records of every approved compound and returns the assay evidence
table and its coverage table. Only a compound with an approved DTXSID is
requested, so an ambiguous identity never attaches the wrong evidence to the
wrong chemical. Cached responses are reused, and the same cached response
always reparses to the same rows.

`agrotox.toxcast.parse_bioactivity(records, compound_id, dtxsid, annotations,
retrieved_at)` reads the source records into typed evidence. Each row keeps the
assay endpoint, its function, target, technology, organism, tissue, cell
format, and timepoint, together with the hit call, activity value, benchmark
dose, concentration range and unit, response range, model, and fit category.

A substance that was never tested in an assay has no row for it. A substance
that was tested and showed no activity keeps its row and is marked `inactive`,
so the two are never confused. The hit call is a continuous value: a positive
call is an active curve, a negative call is an inactive one, and a call of
exactly zero is neither, and the coverage table counts the three states
separately. `measurement_kind` distinguishes a fitted assay metric from a
directly observed endpoint, and `evidence_class` records that the evidence is
experimental. An assay result is never converted into an LD50, an LC50, or any
other acute toxicity endpoint, and the assays are never merged into a single
toxicity number.

`agrotox.toxcast.toxcast_coverage(assays)` reports the number of assays with a
result, the number with a hit, the number inactive, the number whose call is
exactly zero, and the number of distinct target families, for each compound.

Run the focused checks with `uv run pytest tests/test_toxcast.py -q`.

## EPA experimental hazard

`agrotox.epa_hazard.fetch_hazard(root, crosswalk, client)` retrieves the hazard
observations of every approved compound and returns three tables: the hazard
evidence, its coverage, and the comparison input the existing matching rules
use. Only an approved DTXSID is requested, and a cached response is reused.

`agrotox.epa_hazard.parse_toxval(records, compound_id, retrieved_at)` keeps
the source fields of each observation: the endpoint and its definition, the
value and its unit, the qualifier, the species, the exposure route, method,
form, and medium, the study duration, the study type, the effect, the
guideline, the quality flags, the bibliographic reference, and whether the
record is experimental or predicted. That classification comes from the record
itself.

`agrotox.epa_hazard.as_comparison_input(hazards)` maps the records onto the
pipeline's comparison contract. Only records explicitly marked `experimental`
are eligible; nonexperimental, undetermined, and unmarked records remain in the
hazard evidence table but are excluded from comparisons.
LD50, LC50, EC50, NOAEL, LOAEL, BMD, and BMDL are mapped when the unit
converts cleanly through the endpoint unit rules. A record with
an incompatible unit or an unsupported endpoint stays outside the comparison,
where it remains inspectable in the hazard table. The source marks a record as
`experimental`, `not experimental`, or `undetermined`, and the duration is
often absent: a negative sentinel or a unit the pipeline does not convert
leaves the duration unknown rather than failing.

`agrotox.epa_hazard.normalize_hazards(hazards)` returns one normalized annotation
per source record, including partial/failed rows with `parse_note` review reasons.
`source_record_json` in the hazard table preserves every source field, including
unrecognized metadata; normalized `information_json` and source provenance keep
that original record. Stable annotation IDs include compound identity and source
content, excluding retrieval time. Older hazard tables without this JSON field
can still normalize using their retained typed fields; rebuilding from raw caches
recovers the full original record.

Study type, duration class, and effect use trimmed lowercase source text;
placeholder values stay null. Species use lowercase Latin names when supplied,
otherwise common names, so EPA-specific species definitions must use that
spelling. BMD/BMDL are tagged `evidence_basis: model_derived` even when the source
marks them experimental. A label such as `BMDL (10)` retains the response token
`"10"` and the original label, without assuming its risk interpretation. The
current adapter leaves model, confidence, response interpretation, and study
link fields null because the source contract does not supply them explicitly.
It never fabricates a BMD to accompany a BMDL.

`agrotox.epa_hazard.hazard_coverage(hazards)` reports the number of records,
experimental records, distinct endpoints, distinct species, and distinct
references for each compound.

Run the focused checks with `uv run pytest tests/test_epa_hazard.py -q`.

## Offline EPA hazard analysis

`agrotox.epa_workflow.build_epa_hazard_offline(root, queries, definitions)`
returns an `OfflineAnalysis` from selected PubChem identities, the required
`epa_identity_crosswalk.parquet`, and the raw hazard JSON of selected approved
DTXSIDs. It makes no requests and changes no input files. It rebuilds normalized
rows from raw evidence instead of trusting previously saved comparison inputs.
Selected approved identities require a cached response; missing files raise
`FileNotFoundError`, and invalid envelopes or mismatched substance identifiers
raise `ValueError`. Unapproved and unselected hazard caches are not read.

The eleven tables are `compounds`, `hazards`, `annotations`, `measurements`,
`coverage`, `coverage_by_group`, `comparison_records`, `compound_summary`,
`group_summary`, `audit`, and `review_queue`. Coverage denominators include
every selected compound. The EPA-specific audit distinguishes unapproved or
absent crosswalk identities, empty saved responses, reviewable extraction,
context mismatches, and matching evidence. It does not reuse PubChem retrieval
states. Raw-file paths and source JSON accompany review rows; dependency hashes
cover the selected evidence and crosswalk.

`examples/endpoints.yaml` includes the existing acute policies plus four
oral mammalian daily-dose point of departure availability policies, covering
all seven endpoint types. It does not include an algal policy. Run the offline
example from the repository root:

```bash
uv run --project pipeline python pipeline/examples/analyze_epa_hazards.py \
  --data experiments/data --input experiments/data/compounds.csv \
  --output pipeline/.live-smoke/chronic-endpoints
```

Omit `--output` to inspect without writing. With an output directory, each table
is written as Parquet with a dependency-hash metadata sidecar, including input
selection, policies, and implementation files. These products are separate from
existing experimental results; regenerate older comparison products before
using them with the expanded schema.

The [cached evidence checkpoint](docs/point_of_departure_check.md) records
verified coverage, source limitations, and the distinction between rebuilt
outputs and stale experiment comparison tables.

Run the focused checks with `uv run pytest tests/test_epa_workflow.py -q`.

## EPA chemical properties

`agrotox.epa_properties.fetch_properties(root, crosswalk, client)` retrieves the
experimental and the predicted property records of every approved compound and
returns the long-form property table and its coverage. Only an approved DTXSID
is requested, the two responses are cached separately, and a rerun makes no
request for a response that was already retrieved.

`agrotox.epa_properties.parse_properties(records, compound_id, origin,
retrieved_at)` keeps one row per property per source. A row holds the property
name, the value and its unit, the original text, the source name and
description, the public source URL, the dataset, the model name and identifier,
and the applicability domain fields when the source supplies them.

`property_origin` is `measured` for a record from the experimental property
endpoint and `calculated` for a record from the predicted property endpoint.
The endpoint each row came from is kept in `source_endpoint`, so the basis of
every value is visible. A missing optional trait is null; a value is never
replaced by zero.

The PubChem property values are not touched. The EPA and the PubChem values
for the same compound both exist, each in its own row with its own source, and
neither overwrites the other.

`agrotox.epa_properties.property_coverage(properties)` reports the number of
properties, measured properties, calculated properties, and distinct sources
for each compound.

Run the focused checks with `uv run pytest tests/test_epa_properties.py -q`.

## EPA TEST predictions

`agrotox.epa_test.fetch_test_predictions(root, crosswalk, client)` reads the
TEST predictions the provider has already stored for the approved identities,
and returns the prediction table and its coverage.

This stage never predicts a new molecule. It does not post a SMILES or an
InChIKey anywhere, and there is no function that runs a model on a novel
structure. The only input is a stored prediction for a compound whose EPA
identity is already approved, and the cached predicted-property response is
reused when there is one.

`agrotox.epa_test.parse_test_predictions(records, compound_id, retrieved_at)`
keeps only the records the source attributes to a TEST model, and keeps the
model name and identifier, the endpoint, the predicted value and its unit, the
applicability domain method, value, conclusion, and reasoning, and the quality
reference. Every row records `evidence_class` as `predicted`.

`agrotox.epa_test.prediction_coverage(predictions)` reports the number of
predictions, the number of distinct models, and the number of predictions the
source places outside the model's applicability domain.

A prediction is never included in a measured endpoint median or in the
experimental coverage. A compound with no stored prediction has none, and that
absence is never recorded as a value of zero.

Run the focused checks with `uv run pytest tests/test_epa_test.py -q`.

## Bounded ChEMBL assay snapshots

`agrotox.chembl.fetch_assay(root, assay_id, http = None, page_size = 1000,
max_activities = 10000, sleep = None)` freezes one explicit ChEMBL assay into
`root/raw/chembl/<assay_id>.json`. The bundle preserves the API database version,
retrieval time, requested URLs/parameters, assay description, source publication,
and every raw activity page, including structures, source values, qualifiers,
validity comments and unrecognized fields. It does not assign activity labels.

Identifiers must be positive `CHEMBL` IDs. Page size is 1–1000; the positive
activity bound rejects oversized assays before downloading further pages.
Pagination uses a fixed endpoint, explicit offsets and activity-ID ordering;
server-provided next links are preserved but never followed. Invalid shapes,
duplicate activity IDs, mismatched assay/document identities, changing counts,
and incomplete pages raise `ValueError` without publishing a snapshot. Network
and HTTP errors propagate. Requests have connection/read timeouts and a minimum
250 ms pause between calls; there is no automatic retry.

Publication uses the atomic JSON writer only after every page passes validation.
An existing snapshot raises `FileExistsError`; choose a new root to refresh it.
Serialize writers to a root. Count/identity checks cannot guarantee an upstream
API transaction or detect equal-count edits during retrieval. Missing structures
and ambiguous measurements remain source records for explicit review.

From the repository root:

```bash
uv run --project pipeline python pipeline/examples/fetch_chembl_assay.py CHEMBL3079324 --data analysis/outputs/chembl-example --max-activities 500
```

Run the focused checks from `pipeline/` with
`uv run pytest tests/test_chembl.py -q`.
