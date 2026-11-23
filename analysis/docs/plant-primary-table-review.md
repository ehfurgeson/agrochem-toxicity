# Primary monoterpene table review

The targeted source is De Martino and colleagues, DOI
`10.3390/molecules15096630`, archived as PMC6257799.1. Tables 1 and 2 report
germination counts and radicle lengths for radish and garden cress. Section
3.2 describes 120-hour filter-paper measurements, the published water control
and a separate comparison with the acetone vehicle. NCBI's versioned CC BY
XML is retained in the local ignored source snapshot directory. [Primary study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6257799/)

The importer checks the DOI, archive version, columns, and complete
27-treatment by four-concentration grid for each species and table. It
retains source cell locators, reported means and standard errors. Repeated
control cells remain audit references. The eight mapped standards have
unambiguous achiral names in the paper and matching PubChem titles and
structure-derived full keys. The tested-form decision establishes a
chemical identity at the name resolution provided in the paper. Vendor
lot or raw chromatogram evidence was unavailable. All natural-occurrence
fields remain unknown. [Archived paper](https://pmc-oa-opendata.s3.amazonaws.com/PMC6257799.1/PMC6257799.1.xml)

The old flavonoid pilot's versioned PMC3382788.1 XML was recovered as a
reference snapshot. Its DOI is already represented in plant-v5. The 2019
ailanthone data article is a separate source lead. Its root-length results
include plotted observations and fitted effective doses under distinct
time and media conditions. A 2025 radish study is another source lead.
It reports selected exact values in the text, and its public supplements
contain correlation tables. Neither lead contributes reconstructed
dose-level measurements to this release. [2012 flavonoids](https://pmc.ncbi.nlm.nih.gov/articles/PMC3382788/) [2019 data article](https://pmc.ncbi.nlm.nih.gov/articles/PMC6811969/) [2025 radish study](https://www.mdpi.com/2223-7747/14/18/2901)

## Local reproduction

The ignored registry `experiments/plant-evidence-readiness/public-snapshots/monoterpene-sources.json`
records source paths, dates, releases and digests. It uses source IDs
`PMC6257799.1` for the JATS XML and `pubchem-monoterpene-identities` for the
PUG REST property response. The tracked adapter documents required titles
and IDs. Generate a new review file and release directory with the
following commands from the repository root.

```text
uv run --project analysis --locked python -X utf8 analysis/plant_primary_tables.py REGISTRY SNAPSHOTS REVIEW --reviewed-at 2026-11-22
uv run --project analysis --locked python -X utf8 analysis/plant_evidence_release.py REVIEW SNAPSHOTS RELEASE
```
