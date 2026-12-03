# Worked source trace — 2 December 2026

[Research map](ensemble-results-2026-12-02.md) ·
[Machine-readable trace](../../docs/data/trace.csv) ·
[Offline source/table example](../../docs/data/example/README.md).

The [pulegone adapter](../plant_pulegone.py) checks the pinned PMC XML's species,
endpoints, R/S columns and methods. It supplies source-reported fitted potencies,
not invented responses at particular doses.

| Step | Populated cell | Missing cell |
| --- | --- | --- |
| DOI / version | 10.3390/plants11101296 / PMC9143748.1 | Same study/version |
| Native locator | `plants-11-01296-t002/tbody/row[3]/cell[2]` | `plants-11-01296-t002/tbody/row[5]/cell[4]` |
| Species / endpoint | Lactuca sativa / germination IC50 | Eruca sativa / root-length IC50 |
| Form / full key | R-pulegone / `NZGWDASTMWDZIW-MRVPVSSYSA-N` | Same exact form |
| Native text / relation / unit | `60 ± 5` / `=` / mg/L | `-` / absent / mg/L |
| Original adapter status | `source_reported_fitted_potency` | `not_reported` |
| Original adopted claim | `Pulegone:00001`, Confirmed | `Pulegone:00015`, Confirmed missingness |
| Later classification claim | `adopted:Pulegone:0`, `retained_scope` | `adopted:Pulegone:14`, `retained_scope` |

The reported error is `source_reported_standard_error` of the IC50 fit. It is
not a replicate-level error bar on a response at 60 mg/L. The missing cell is
confirmed as missing, not a measured zero, safe concentration or failed assay.
Neither scoped classification disposition creates a new dose-response target.
The two absent slots and the separately inventoried supplement remain separate.

The original XML path is recorded in
`pulegone-acquisition-v1/source_registry.jsonl` under the expansion root and
resolves to `cache/blobs/3c26edb30056c3c1e0809addf903d231098b86dafdeb0f9636114908d4b9d1a6.bin`.
The exact source bytes are also in the attributed offline example. Structure
resolution follows `pulegone-identities-v1/sources.json`, named `(R)-pulegone`,
CID 442495, digest
`4793834d63d288275d2fae978444181bea08779a2d7158c3e98ec464d6c32f0f`.
The adapter recomputes the full key and stereocenter from the pinned PubChem
snapshot. Source name/purity resolution does not independently verify a vendor lot.
The [release register](../../docs/data/releases.csv) and [dependency edges](../../docs/data/dependencies.csv)
locate those private snapshots without exposing a machine-specific root.

For a contrasting response, trace
`fe06c5cbafe0967c4e94f0b962214362814d5f02f1891146f4a38118b0dffa30`
from `eugenol-evidence-v3/plant_measurements.audit.csv`. This is Table S4,
Barnyard grass, 0.08 mg/mL, germination fraction, after seven days, exact eugenol
key `RRAFCDWBNXTKKO-UHFFFAOYSA-N`. The native treated percentage is 95 and the
published panel comparator 97, giving `100*(97-95)/97 = 2.0618556701` inhibition
percentage points. The tracked
[eugenol cell transcription](../resources/eugenol_paper_plate_cells_v1.csv)
has the same digest as the original consumed `native-cells.csv`:
`f37f7d87e8796cc55d831d4ed45caa6040c1fffb8066ad730176086e28010888`.
Its dose-zero row supplies the comparator; the source supplement and methods
locators remain in the audited row. The reported SD belongs to the source
percentage, not automatically to the derived ratio.

The comparator is shared across a panel, not resolved for each dilution's vehicle.
Replication wording and growth endpoint interpretation have separate holds.
The historical accepted/adopted ratio remains inspectable; strict-v2 holds its
blank `review_decision` pending explicit acceptance. This preserves what the
source says, what reviewers confirmed, and what a model is allowed to use.
