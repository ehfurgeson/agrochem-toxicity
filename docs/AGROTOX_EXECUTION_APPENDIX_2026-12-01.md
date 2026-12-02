# Appendix I — Completed evidence expansion and agent handoff

**Date:** 1 December 2026
**Branch:** `feat/plant-response-expansion`
**Final scientific implementation commit:** `4da3a1f`
**Status:** stopped at the user's request; no further research loops authorized by this appendix.

This standalone Markdown document can be appended to the unified execution handbook.
The original handbook has not been edited. The user's latest instruction was to
finish the current work, commit it locally, explain progress and the project grade,
write this handoff, and stop. That instruction supersedes the earlier continuous-loop
request. A future agent needs a new user instruction before resuming research.
Recommendations below are a backlog, not instructions to execute now.

## Plain-language assessment

The project now has more plant evidence, better checks that records refer to the
right chemical, and clearer warnings about what the evidence can support. It also
has more reproducible ways to preserve useful data without pretending uncertain
records are proven results. No new model was fitted, no safer herbicide was
validated, and no candidate received a safety clearance.

My rough overall grade remains **C+ for exploratory research**, with **D+ readiness
to recommend a safer natural herbicide**. These are judgments of scientific readiness,
not software quality scores or probabilities. The work strengthened the foundation;
independent, comparable experiments and exposure-specific safety criteria remain
the limiting factors. More rows alone do not raise the validation grade.

## Starting point and preserved boundaries

- The handbook's checkpoint was `4dad2b3`; the actual starting checkout was
  `31e0944`, which added the comprehensive project review. No reset was performed.
- All implementation commits stayed on the named local branch. Nothing was pushed.
- Original frozen datasets, human-adopted labels, protected evaluations and the
  research compass in `notes/GOALS.md` were preserved. No AI decision was represented
  as human adoption. Missing values were not converted to zero or inactivity.
- `notes/` is ignored and must never be staged or force-added. Most real source
  snapshots and releases are also ignored. A Git clone alone cannot reproduce
  this session's scientific releases; preserve the local research bundle separately.
- The handbook's 50-manifest register was audited: all **449 product declarations**
  matched their recorded hashes. This establishes product integrity, not complete
  availability or replay of every upstream input, old environment or source request.
  The audit is `frozen-product-inventory-v2.json` under the run root below.

## Final evidence inventory

All short release names below are relative to
`experiments/data_acquisition/2026-12-01-evidence-expansion/`.
These views overlap or measure different quantities; do not sum them into a count
of independent experiments or a master training dataset.

| Workstream | Final release | Useful result | Main limitation |
| --- | --- | --- | --- |
| ECOTOX numerical plant responses | `ecotox-continuous-identity-v7/` | 487 observations, 116 structures, 81 provider reference IDs | 225 native contexts; none supports five-fold proxy joint grouping; original-study verification remains unresolved |
| ECOTOX reported plant potency | `ecotox-potency-v2/` | 2,233 EC50/IC50/ED50 reports, 242 structures, 170 provider reference IDs | Separate quantity view; all 737 contexts fail five-fold proxy support; no strict primary admission |
| Pulegone primary-paper potency | `pulegone-potency-v3/` | 16 author-fitted IC50 values out of 18 native slots, two named enantiomers, three species, one study | Two missing root values; no percent-response training additions |
| Eugenol source reconstruction | `eugenol-evidence-v3/`, `eugenol-task-inventory-v3/` | 18 germination ratios; 36 growth cells explicitly held; 15 control references excluded | One structure and one lineage; control and timing assumptions prevent a strict matched panel |
| Thymol regulatory source audit | `thymol-oral-recovery-v1/` | All eight EPA toxicity-table rows audited with quantity/source distinctions | No verified original oral-study admission or safety conclusion |
| Tentoxin structural contacts | `binding-residue-review-v1/` | Seven author-described contacts mapped to deposited constructs | Sequence/numbering verification only; no new affinity or geometry measurement |

### ECOTOX response and identity accounting

The frozen native plant inventory contains **73,317 records**. The separate
487-row response view consists of **335 frozen binary overlaps + 78 intermediate
responses + 74 observations recovered through verified provider identities**.
Do not count earlier release batches as additional rows. The original binary
release was not changed. The frozen plant-v5 release remains 733 rows, 211
structures and 76 provider reference IDs.

The initial identity discovery frame comprised **69 substance groups**; all were
retrieved and reviewed. **22 provider identities passed**, while **47 remained
held**: 23 invalid/multicomponent representations, 17 mixture/Markush cases,
six representation conflicts and one CAS conflict. This completes that bounded
frame, not all possible ECOTOX recovery. Four ambiguous borrowed crosswalks were
resolved only in the new provider-specific view; the original A/B crosswalk was
not rewritten. Review registries `analysis/resources/ecotox_identity_review_v1.json`
through `_v3.json` preserve the cumulative decisions.

EPA sometimes supplies a nonstandard InChIKey. Preserve the actual provider key
and separately compute the standard key from its InChI; do not repair keys by
changing characters. Native DTXSID and CAS must match the source record, and the
InChI/SMILES stereochemical graphs must agree. Do not silently strip salts, merge
tautomers, invent stereochemistry or use a convenient ready-SMILES as adjudication.
Provider detail responses can contain predictions: those fields were not used as
measured plant labels. A verified provider identity is not proof of the exact
material tested in the original paper.

### Potency extraction learned boundaries

The declared literal EC50/IC50/ED50 frame contains **5,972 records**: 2,233 retained
and 3,739 held. Another 67,345 records remain outside that frame. Retained values
are 1,569 EC50, 360 IC50 and 304 ED50, comprising 1,902 uncensored, 299 censored
and 32 approximate reports. Native bounds and units remain intact.

A reported potency concentration is different from a percent response at a known
treatment. Do not apply the 20%/40% response bands to these values or pool dose
axes. Concentration roles A/D/T/U remain explicit; formulation/unspecified roles,
ambiguous ppm and secondary-slot interpretation remain held. Preserve the native
effect direction: an increase is not automatically inhibition. Chemical-analysis
codes are U 1,757; M 334; Z 47; NR 88; X seven. This is not a cohort of 2,233
independently verified analytical exposure measurements.

There are **zero shared native result IDs** with the 487-row response view, but
**five shared provider reference IDs**. Different endpoints from a shared source
are not independent new studies. Provider reference IDs throughout this session
are source proxies, not verified independent original-study counts.

### Literature and binding lessons

- **Pulegone:** R and S identities were checked against PubChem and actual RDKit
  stereochemistry. Source IDs are CID 442495 / key
  `NZGWDASTMWDZIW-MRVPVSSYSA-N` and CID 638012 / key
  `NZGWDASTMWDZIW-QMMMGPOBSA-N`. Neither exact key occurs in the frozen plant-v5
  or expanded 740-row response table; that is not a worldwide novelty claim.
  DOI `10.3390/plants11101296`, PMC9143748.1 supplies the fitted values. Supplement
  Figure S2 is a plotted nine-panel figure, not an exact dose-response table.
  Preserve Eruca root hormesis and the main-methods 40 versus supplement 45 mg/kg
  soil-dose discrepancy. No exact points were invented from the graph.
- **Eugenol:** DOI `10.3390/plants11233384`, PMC9738586.1 supplied the reconstructed
  paper-plate family: 23 panel-dose rows and 69 response cells. The original
  historical expansion directory was absent: this is a new reconstruction,
  not a replay or replacement of the historical 44-row release. The 18 ratios
  comprise 11 low, two intermediate and five high responses under a published
  comparator assumption. Per-dilution ethanol/Tween control means were not
  individually available. “7DAG” does not establish common exposure duration;
  all 36 growth cells remain held, including ten zeros confounded by absent or
  nearly absent germination. Ratio columns do not create new experiments.
  The task inventory now preserves assay and context IDs so cultivated and weedy
  rice panels are not merged. PMID 12590453 remains an access lead, not evidence.
- **Thymol:** the official EPA PDF is a secondary regulatory source. Its 640 mg/kg
  oral value is mouse, not rat. The 980 mg/kg rat value has unresolved original
  lineage. A calculated dermal estimate, theoretical inhalation waiver and QSAR
  sensitizer conclusion must not become measured outcomes. Preserve the executive
  summary versus detailed-table discrepancy rather than averaging values or
  selecting the more favorable number. Jenner/Sax original compound/material
  recovery remains necessary. Product registrations do not prove pure-thymol data.
- **Tentoxin:** author chains and deposited label chains are different identifiers.
  Seven contacts were mapped in 1KMH using author numbering and construct sequence.
  Alpha Tyr237 conflicts with “Leu237” in one Results paragraph; preserve both
  source statements, with the sequence supporting Tyr237. This does not establish
  distances, electron-density quality or binding strength. Two existing binding
  interactions and three protein constructs stayed unchanged. Eight cornexistin
  contact descriptions remain unmapped because paper monomer labels are not
  automatically PDB author chains.
- **Occurrence:** a named chemical standard or catalog match establishes neither
  natural occurrence nor its independence from commercial manufacture/use.

## Local commit boundaries

Each implementation boundary includes its owning documentation and relevant checks.

| Commit | Boundary |
| --- | --- |
| `cdf2c39` | Complete source-reported pulegone potency table |
| `cc9e345` | Separate intermediate ECOTOX numerical-response view |
| `f74d14a` | Pulegone exact enantiomer and supplement review |
| `6cdcb8d` | Tentoxin author contacts mapped to deposited constructs |
| `540efe6` | Thymol regulatory quantity and lineage audit |
| `75aca72` | Eugenol reconstruction and explicit context holds |
| `cd1318a` | Auditable provider identity reconciliation |
| `43c9c2f` | Second ECOTOX identity batch and weak-response preservation |
| `10b0af7` | Complete initial 69-group numerical-response identity frame |
| `4da3a1f` | Separate reported plant potency extraction and full disposition audit |

This appendix and its documentation-index link are a subsequent documentation-only
commit. Use Git history to identify that commit; it adds no scientific observations.

## Verification and reproduction

Final verification: **568 analysis tests passed**, **1,078 pipeline tests passed**,
and Ruff checks passed for both components. Focused potency tests exercised
bounds, ambiguous units, multiple concentration roles, CAS conflicts, duplicate
result IDs and insufficient independent support. The real-data potency release
was separately checked for unique IDs, complete accounting, allowed positive
values/roles and input/product hashes. Code tests do not validate biological efficacy.

Run from the repository root in the two locked environments:

```sh
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline pytest analysis/tests -q
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline ruff check analysis
UV_CACHE_DIR=pipeline/.uv-cache uv run --project pipeline --locked --offline pytest pipeline/tests -q
UV_CACHE_DIR=pipeline/.uv-cache uv run --project pipeline --locked --offline ruff check pipeline
```

The final potency command, using a NEW output directory, is:

```sh
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/ecotox_plant_potency.py \
  experiments/data_acquisition/2026-11-17-data-sprint/plant-inventory-v2 \
  analysis/outputs/separate-evidence-2026-11-12-v2 \
  experiments/data_acquisition/2026-12-01-evidence-expansion/ecotox-continuous-identity-v7 \
  experiments/data_acquisition/2026-12-01-evidence-expansion/ecotox-potency-replay-NEW
```

Required ignored inputs include the native inventory, frozen A/B identity bundle,
final identity release, its referenced raw EPA detail snapshots, and the associated
manifests. Other source releases also require their original XML, supplemental
PDF/ZIP, RCSB snapshots and curation dependencies. Transfer sources, metadata and
reviewed inputs together; retain hashes and do not include `.env` or credentials.
The pulegone acquisition was also replayed offline with zero network requests.
The owning guides contain commands for the other workflows.

Manifests bind source/code/lock/product hashes. Later shared-code edits can make an
older release's code hash differ from current HEAD. Recover code at its historical
commit, or explicitly make a new release; never rewrite a frozen manifest to
make it appear reproducible with new code. For example, the eugenol checkpoint
uses `accepted_plant.py` at its earlier boundary, before provider-identity changes.
The corrected historical product audit resolves manifest-local relative paths
before repository-relative paths; the earlier v1 audit had a false path mismatch.

Maintained entry points, relative to the repository root:

- `analysis/docs/plant-potency.md`: new potency contract and command.
- `analysis/docs/accepted-sprint.md`: continuous response and provider-identity view.
- `analysis/docs/plant-response-modeling.md`: literature recovery and source lanes.
- `analysis/docs/binding-evidence.md`: structural interaction scope and residue review.
- `docs/data.md`, `docs/results.md`: collaborator bootstrap and release inventory.
- `docs/comprehensive-project-review-2026-12-01.md`: broader baseline model assessment.
- Local `notes/AGENTS/README.md` and `notes/INCREMENTAL_COMMIT_GUIDE.md`: working rules.

The earlier local `checkpoint-v1.json` and `checkpoint-v2.json` predate the final
identity and potency releases. Prefer this appendix, current owning guides and
release manifests for the final state; do not interpret an old queue as permission
to restart. Verification records include `ecotox-identity-verification-v7.json`,
`ecotox-potency-verification-v2.json`, `eugenol-verification-v3.json` and
`frozen-product-inventory-v2.json` under the run root.

## Recommended priorities for a future, separately authorized session

1. Recover independent primary studies with complete matched weed/crop conditions,
   including weak, intermediate, null and stimulatory responses. Inspect original
   methods before claiming that a larger provider table improves the fixed panel.
2. Rank the newly exposed potency source families by independent chemistry/study
   yield and recover their primary methods, tested forms and concentration basis.
   Recover the useful compatible lane without silently converting potency to response.
3. Resolve decision-changing original oral sources and tested materials, particularly
   thymol Jenner/Sax lineage. Keep hazard separate from exposure-specific safety.
4. Revisit the 47 identity holds only with new source evidence. Do not force them
   through lossy structure cleanup. Recover eugenol exposure timing and dilution
   controls; treat calibrated graph digitization as a separate evidence tier.
5. Resolve cornexistin monomer-to-deposited-chain mapping, preserving mapping
   uncertainty. Continue independent natural-occurrence verification alongside
   comparative chemistry; no binding model or docking campaign is justified here.
6. Reassess support after genuinely independent evidence is added. Fit/evaluate
   only supported tasks with protected memberships. Do not start broad catalog
   rescoring, universal models, speculative orchestration or a repository refactor.

The frozen development question remains barnyardgrass versus radish germination
at the adopted laboratory conditions, not a universal plant-activity label or
field application recommendation. No new strict matched observations were admitted
in this session. Supervisory choices remain unresolved: alternative-protocol
acceptance, exposure-based non-target thresholds, independent occurrence review
and a prospective laboratory proposal. No new human approval is recorded here.

## Integrity anchors

The following manifest hashes identify this handoff's exact local release pointers.
They are not a substitute for transferring and verifying all referenced inputs.

| File relative to the run root | SHA-256 |
| --- | --- |
| `ecotox-continuous-identity-v7/manifest.json` | `d0a7b5064a45d831c13d9f7c080ce689ff1b8478ae220a467b83c2e42010266b` |
| `ecotox-potency-v2/manifest.json` | `9774c9d891acfc9eb9f7057670249476cd41ae8862cde9607516894a44d6df23` |
| `pulegone-potency-v3/manifest.json` | `d859e4930d931c507065e8c04ea6b6e1c335c3b5aed96dbb01e6c08a09be3915` |
| `eugenol-evidence-v3/manifest.json` | `78fe86f583afaab32c37d18f0735692d770f3d375e18fb4346a1b94f46f3f68d` |
| `eugenol-task-inventory-v3/manifest.json` | `747645bbf5e63c275c5774e4499c978c01240e12523222dc08c0ed18ccfb3080` |
| `binding-residue-review-v1/manifest.json` | `4cb09375cbd7c5545fd7ace1b8985e05442fbed2ffdf4e01d3a081cdfacc2b93` |
| `thymol-oral-recovery-v1/manifest.json` | `91ae2268dc31b2b15850fb0c14c53daeb1e13b69ce88f4d1c29f9a383ccded95` |
| `frozen-product-inventory-v2.json` | `c0fe9d933b6c42263199b2031a75f657be0ef8a602118fb2d9705c48b1ca82ce` |

Original handbook SHA-256 (unchanged at handoff):
`b5238b4f091c4ae5d84d95e94abd306be36850479025736714f797a75ba4432f`.
