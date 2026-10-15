# Design decisions

## Queries and resolved compounds

Query equivalence uses stripped casefolded names or canonical positive ASCII
CIDs. It does not infer synonyms. Compound identity requires a resolved positive
integer CID; even a numeric query remains unresolved without a snapshot. Resolved
aliases share one compound row. Distinct CIDs are never merged on the basis of
similar names or structures.

Reconciliation reads only selected queries and their supplied snapshots. Missing
snapshots retain unresolved rows. Equivalent unresolved queries share one row.
Compound rows, distinct alias spellings, and distinct source notes retain
first-seen order. Inputs are not mutated.

## Curated metadata and evidence

Blank group, subgroup, and HRAC labels become null and can be enriched by
nonempty values. Conflicting nonempty values raise `ValueError`. Comparisons are
case-sensitive after trimming. Source notes are collected without discarding
distinct notes, including notes attached to equivalent query spellings.

Input-file loading rejects conflicting notes on duplicate query records; compound
reconciliation can receive separately curated alias records and preserves all of
their distinct notes.

Snapshots for one CID may enrich missing property fields, but conflicting
nonempty properties or toxicity statuses raise `ValueError`. No alias is chosen
as authoritative based on traversal order. Reconciliation does not decide which
of two inconsistent snapshots is newer. Property and metadata CIDs, when supplied,
must agree with the snapshot CID.

## Structures and status

`smiles` uses `SMILES`, falling back to `IsomericSMILES`. `connectivity_smiles`
uses `ConnectivitySMILES`, falling back to `CanonicalSMILES`. Connectivity-only
data never fills the stereochemical field. Missing or blank text properties
remain null; nontext values raise `TypeError`. Molecular weight accepts numeric
values or numeric strings, produces a float, and rejects nonpositive, nonfinite,
Boolean, or malformed values.

Resolved identity is independent of toxicity retrieval. Metadata may explicitly
report `found`, `missing`, `pending`, or `not_retrieved`; an absent status defaults
to `not_retrieved`. Reconciliation does not infer retrieval success from supplied
toxicity content. Unresolved queries always report `not_retrieved`.

## Compound table schema

Compound tables use explicit Polars types, including nullable Int64
`pubchem_cid`, Float64 `molecular_weight`, and List(String) `input_queries` and
`source_notes`. Other fields are strings. Empty and all-null tables retain these
types. Table construction uses strict conversion; identity reconciliation
validates scientific property values before table construction.

## JSON storage

All raw storage paths take a caller-supplied data root. Path helpers perform no
I/O, use canonical query keys, require positive integer CIDs for compound paths,
and restrict bundle components to properties, toxicity, and metadata. They do
not select a default directory from the process working directory.

JSON is UTF-8 with readable Unicode, indentation, and a trailing newline.
Nonfinite floats are rejected. Each write creates a unique temporary file in
the destination's parent directory, ensuring replacement stays on the same
filesystem. The temporary file is flushed, synchronized, and closed before
`os.replace` publishes it. Serialization, write, and replacement failures leave
any prior destination intact and clean up the temporary file during exception
handling.

Atomic replacement protects one file from partial writes. It does not make a
properties/toxicity/metadata bundle transactional or serialize concurrent
writers; the last successful replacement wins. The parent directory is not
synchronized, so this is not a guarantee of durability across power loss.
Abrupt process termination can leave an unpublished temporary file behind;
consumers use the named JSON destination, not temporary files.
