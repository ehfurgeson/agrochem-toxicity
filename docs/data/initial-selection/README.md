# Initial compound selection and provenance

These files preserve the original local retrieval selection: [compounds.csv](compounds.csv)
and [compound_classes.csv](compound_classes.csv). They contain 178 rows each,
including 62 herbicide and 116 natural-product/response-marker input rows.
Two queries occur twice with different capitalization, so the maintained input
loader merges them into 176 case-insensitive queries. The files are copies of
`experiments/data/compounds.csv` and `compound_classes.csv` with CRLF changed to
LF; the values and row order have not been changed. They are a historical input,
not the larger December Model 1 cohort and not independently verified activity
or safety labels.

The original 2026-10-21 curation and its 188-candidate denominator predate this
178-row retrieval selection:

- [Herbicide candidates and source lines](provenance/herbicides.md)
- [Natural-product candidates and source lines](provenance/natural-products.md)
- [Exclusions, identity ambiguities and spelling changes](provenance/ambiguities.md)
- [Original source keys and counts](provenance/sources-and-counts.md)

`ALLEL` and the named target-table paths refer to the files at the repository
root. Source line numbers identify the files as read in 2026; the table exports
have unknown original authorship and version history. References to `NOTES` or
`notes/notes.md` are historical line locators for an untracked pre-split research
notes file, not independent literature citations. The relevant selection from
those notes was the four requested comparison names citrulline, solanine,
tricolorin A and azadirachtin. The original notes remain local; their historical
line references cannot be checked from a clone. Those four names are selection
context, not evidence of allelopathic activity. See the [source catalog](../sources.md)
and [compound evidence guide](../../../analysis/docs/compound_sources.md) for
subsequent sources and decisions. The historical `source_note` values in the
selection still name `notes/CURATED_COMPOUNDS.md`; the provenance tables linked
above are the tracked counterpart of that local index.

The [reproduction guide](../../reproducibility.md#start-a-new-pubchem-acquisition)
shows how to use these exact input rows for a new retrieval. API responses may
change, and the two CSVs alone do not reproduce historical snapshots or results.
