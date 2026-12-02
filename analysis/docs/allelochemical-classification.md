# Allelochemical membership and conservative screening

This workflow implements exactly two policy-defined tasks: allelochemical versus
commercial herbicide, and allelochemical versus natural comparator. Neither target
establishes universal plant inactivity, origin, safety or field efficacy. Historical
seven-column biological labels and frozen research releases remain unchanged.

The versioned policy is
[`allelochemical_classification_policy_v1.json`](../resources/allelochemical_classification_policy_v1.json).
P1 (traceable scientific designation) and P2 (supported natural occurrence plus
experimentally supported inhibition) are independent positive routes. P2 has no
40% requirement. P3 is sensitivity-only. Supported positives take precedence in
both tasks by exact full InChIKey, while material contradictions hold the targets.
N1 commercial status does not imply synthetic origin; N2 dietary membership does
not imply inactivity; N3 is low response under its recorded conditions. A negative
requires documented positive-evidence ascertainment, including search terms,
identifiers, databases, date, outcome and remaining uncertainty.

Run commands from the repository root with explicit local paths and a fresh
output directory. Modeling and statistics are offline and need no credentials.

```bash
uv run --project analysis --locked --offline python analysis/allelochemical_labels.py REVIEWED_EVIDENCE.json LABEL_RELEASE
```

The JSON input is a long-form array. Required provenance fields are documented by
`LEDGER_FIELDS` in `allelochemical_labels.py`; tier-specific support assertions are
checked by `assess`. Exact-form source identity must be reviewed independently of
computational SMILES/key agreement. Preserve original review disposition, reviewer,
adoption reference, native quantities and qualifiers. `support_rationale` explains
why a response supports P2. Potency can support inhibition but cannot serve as an
N3 percent response. `source_lineage_id` counts as verified only with
`lineage_verified: true`. Mirrors retain the original lineage. Source snapshots,
when declared, must exist and match their declared SHA-256. A missing snapshot
holds the route. Reviewed bibliographic-only claims must explicitly retain that
limitation; software does not certify scientific assertions.

Outputs include the long evidence ledger, compound targets, role-overlap audit,
conflicts, holds, exclusions and summary. CSV nested fields are JSON encoded; blank
targets are ineligible, never zero. The manifest binds input, policy, code, lockfile
and product hashes. Publication stages a new sibling directory and refuses to
overwrite an existing release. Real evidence and source bytes belong in ignored
research directories.

Starting checkpoint (AC-00): `4b7b0d9`, clean working tree; fetched remote ancestry
on 2 December 2026. Local `feat/plant-response-expansion` equals `origin/main`
and is 34 commits ahead of its remote counterpart, including the December 2
adoption. No merge was needed. Locked setup succeeded; baseline checks passed
1,078 pipeline tests, 576 analysis tests and both Ruff checks. No remote push.

## Holdings inventory (AC-02)

```bash
uv run --project analysis --locked --offline python analysis/allelochemical_inventory.py ADOPTED_REVIEW_RELEASE DIETARY_AUDIT_RELEASE HISTORICAL_ADOPTION_RELEASE INVENTORY
```

The adapter verifies all declared product hashes, discovers confirmed-family paths
through `family_summary.csv`, checks family counts, and preserves native scoped
claims and historical dispositions in `candidate_evidence.json`. It does not
promote provider confirmations into P1/P2. The historical condition-specific
categorical responses with adopted occurrence and exact identity support supply
P3 review routes only. Dietary records supply N2 membership, with negative targets
held until positive-evidence ascertainment. The inventory is a conservative first
pass, not an assertion that no compound in the holdings is an allelochemical.

The first local pass contains 4,256 records across 763 exact full keys, including
200 supported N2 membership routes and five supported P3 routes. Neither task yet
has strict-policy supervised class support. The review's 316 confirmed plant
structures remain a scoped count, not 316 new classification labels. Commercial
herbicide selections, primary designation sources, tested-form evidence, and
positive-evidence searches must be reviewed under this new policy.

`registry` reuses `evidence_models.merged_groups` to protect transitive exact,
connectivity, nonempty scaffold and verified original-study links across both
tasks. Acyclic compounds are protected by connectivity rather than merging all
acyclic structures. Unknown lineages and historical exposure remain explicit.
No group is considered genuinely unused without verified exposure and lineage
information throughout its component. Counts, hold reasons, feature support and
nearest-positive Morgan similarities are diagnostics, never qualification.
