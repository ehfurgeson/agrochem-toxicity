# User-adopted independent evidence review

Navigation: [December research map](ensemble-results-2026-12-02.md) ·
[Release access and availability](../../docs/data/README.md).

## Current state, 2 December 2026

The project maintainer states that they manually reviewed the data, used automation
for a final pass, personally checked its changes, and authorizes adopting
`review/deliverables/`. Declaration
`analysis/resources/independent_review_adoption_2026-12-02.json` records that user
assertion and binds the exact input hashes. Original reviewer names and automation
annotations remain unchanged. The individual decisions, including holds, govern
adoption; this is not blanket confirmation of every row.

The new local release is
`experiments/data_acquisition/2026-12-02-human-review/adopted-v1/`.
It covers **18,274 reviewed claims: 11,182 Confirmed, 7,077 Held and 15 Excluded**.
Another **67,345 outside-frame native records** have a separate disposition audit.
Claims repeat across overlapping views and include inventory checks, absent table
slots and source assertions. They are not 18,274 independent experiments or
11,182 verified biological measurements.

| Reviewed family | Confirmed | Held | Excluded |
| --- | ---: | ---: | ---: |
| Plant compound inventory | 452 | 0 | 0 |
| Original selected compounds | 176 | 0 | 0 |
| Frozen plant baseline | 334 | 399 | 0 |
| Context-expanded plant table | 334 | 406 | 0 |
| ECOTOX continuous response | 486 | 1 | 0 |
| ECOTOX reported potency | 2,233 | 0 | 0 |
| Potency hold queue | 0 | 3,739 | 0 |
| Provider identities | 22 | 47 | 0 |
| Pulegone native potency slots | 18 | 0 | 0 |
| Pulegone supplement inventory | 8 | 0 | 0 |
| Eugenol source cells | 18 | 36 | 15 |
| Thymol regulatory claims | 10 | 0 | 0 |
| Experimental complexes | 2 | 0 | 0 |
| Tentoxin contact assertions | 3 | 4 | 0 |
| Cornexistin contact assertions | 0 | 8 | 0 |
| Deposited protein constructs | 3 | 0 | 0 |
| Oral compound aggregates | 7,083 | 2,437 | 0 |

Confirmed refers to each row's `claim_scope`. In particular, confirming a provider
transcription, a calculated/QSAR claim's classification, a missing table slot, or
inventory membership does not turn it into a primary measured outcome. Original
assumptions, checks, primary status and remaining uncertainty travel with the
confirmed views. Existing human-adopted labels remain in their historical bundles;
the latest review's held rows are excluded from these new confirmed subsets.

## Applied correction and current source view

Review `ECOTOX response:00045` identifies native result **2063905**, which reports
20 with both a percent-of-control label and a significant-increase comment.
Those descriptions do not determine whether inhibition is +80 or −20. The current
parser holds this combination instead of choosing a scale. It preserves the raw
response, qualifier, comments and identifiers in the original sources and audit.
Explicit percent-change stimulation and unambiguous percent-of-control arithmetic
remain supported. This policy applies to new binary and continuous builds.

The rebuilt source release
`experiments/data_acquisition/2026-12-02-human-review/ecotox-continuous-v8/`
retains **486 observations, 115 structures, 80 reference IDs and 224 contexts**.
The only removed v7 result is `ECOTOX:2063905`; other scientific row fields are
unchanged. There are 334 frozen binary overlaps and 152 other continuous rows.
None of the 224 contexts has five-fold proxy joint-group support. Previous v5/v7
releases and their fitted evaluations remain historical and unchanged.

The 7,083 confirmed oral rows reproduce scoped aggregate targets; original-study
lineage and declared context assumptions remain unresolved. The new view excludes
1,292 held exact aggregates and 1,145 held censored-only aggregates. It does not
replace censored bounds with point values or rewrite the 4,234 frozen A targets.

The tentoxin view confirms three contact assertions and holds four. Earlier
seven-residue sequence/numbering checks remain available as historical facts;
they do not establish coordinate contacts. The source Tyr237/Leu237 discrepancy,
limited resolution, unavailable experimental data and eight unresolved cornexistin
contact mappings remain explicit. Two experimental complexes are retained without
adding affinity, selectivity or safety labels.

## Compound inventory and scientific readiness

Exact full-key reconciliation reproduces **9,816 structures in the defined core
union**, **452 in the six plant views**, and **176 original selected compounds**.
The broad oral classification inventory still contains 9,520 structures. These
counts overlap and include held evidence; they exclude catalog-only, teacher-only,
other hazard panels and unavailable historical structures.

The confirmed plant evidence views collectively cover **316 unique structures**.
Inventory confirmation alone is excluded from this latter count. This does not
establish universal activity, natural occurrence, matched crop/weed selectivity or
safety. Confirming the two missing pulegone slots adds no numerical values.

The supplied auxiliary `inventory_coverage.json` retains an intermediate
`memb_bad=143` value, despite the final report's exact-membership statement. The
adoption independently recomputes all 452 memberships against the six frozen
views and finds **zero disagreements**. The supplied summary is preserved; the
actual row decisions and verified original-record bindings govern the release.

No new model is fitted and no strict primary admission is inferred automatically.
Historical model scores remain attached to their original cohorts and splits;
they are not performance estimates for the new confirmed subsets. The review
improves traceability and confidence in scoped claims, while primary-study
independence, matched experimental support and exposure-specific safety criteria
remain limiting. Estimated current standing: **B− for exploratory research** and
**D+ for readiness to nominate a safer herbicide**. These are qualitative judgments,
not model metrics or regulatory assessments.

## Source availability

The 342 source-registry entries comprise **259 bibliographic-only entries**,
four locally hash-matched entries, three locally available entries without a
supplied review hash, and 76 entries whose referenced raw artifacts were not
supplied in this handoff. These are registry-entry counts, not independent studies.
The folder contains deliverables but not the separate retrieved XML/mmCIF and
converted supplement archive referenced by the report. Existing local source
copies are used only through explicit, recorded mappings; a declared matching
hash is checked where available. No missing source bytes are manufactured or
downloaded during adoption. This availability audit accompanies the user's
attestation rather than changing its original reviewer attribution.

## Offline adoption command

Run from the repository root using the locked analysis environment and a fresh
output directory:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/independent_review.py \
  --deliverables review/deliverables \
  --packet experiments/review/2026-12-01-independent-validation/packet.json \
  --approval analysis/resources/independent_review_adoption_2026-12-02.json \
  --output experiments/data_acquisition/NEW_REVIEW_ADOPTION
```

The frozen review packet, deliverables, original CSV/JSON source files and source
map dependencies are local research inputs, absent from a fresh clone. The packet
hash and its original Git checkpoint are pinned in the declaration. The tool
checks unique exact review coverage, four reasoned checks, attribution/date,
original source rows by stable identifiers, correction and held-queue agreement,
outside-frame coverage, source hashes and inputs before/after adoption. It does
not execute supplied helper scripts, accept arbitrary value edits, infer approval
from an automation label or silently resolve missing primary methods.

Outputs are `adopted_review_ledger.csv`, `held_reviews.csv`, `excluded_reviews.csv`,
`family_summary.csv`, one scoped `confirmed/*.csv` per family,
`confirmed_response_context_support.csv`, `source_availability.csv`, unchanged
review/source/correction/queue copies, `human_adoption.json` and `manifest.json`.
Native quantities remain unchanged; any field difference stays in its explicit
review disposition. Publication stages a sibling directory and renames it only
after verification. Existing outputs and historical manifests are never overwritten.
