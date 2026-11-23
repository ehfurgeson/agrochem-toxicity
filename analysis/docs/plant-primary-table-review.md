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

## Verified result on 22 November 2026

The verified local bundle is `experiments/plant-evidence-monoterpenes-v2/`,
built at `e7e3d8b`. It accounts for 448 native cells. Of these, 64
root-length observations were accepted, 16 control references were
excluded from the measurement cohort, and 368 were quarantined. Holds
include 304 cells with an unresolved tested form and 64 mapped germination
cells whose response unit falls outside the root-length policy.

| Species | Accepted | High | Intermediate | Low | Stimulation within low |
| --- | ---: | ---: | ---: | ---: | ---: |
| Radish | 32 | 2 | 8 | 22 | 12 |
| Garden cress | 32 | 2 | 6 | 24 | 9 |

There are eight exact structures and one publication lineage. None of the
eight full keys or the 2010 DOI occur in the frozen plant-v5 training CSV.
The 2012 flavonoid DOI accounts for 294 rows in that CSV. This comparison
uses exact keys and DOI strings. The separate release uses root-length means,
while plant-v5 combines distinct endpoints and accepted policies.

For each species, five-fold exact-structure and scaffold/connectivity
memberships were assignable with eight and five groups, respectively.
Publication and joint memberships returned `INFEASIBLE_SPLIT` with one
group. The joint benchmark command recorded that status and produced no
predictions. The source supports a within-study evidence release. Study
transfer, calibrated inactivity, and candidate prioritization require
additional compatible, independent evidence.
