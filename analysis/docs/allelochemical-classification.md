# Allelochemical membership and conservative screening

The [current Model 1 source-based expansion](model1-data-expansion-progress.md)
uses policy v5 and preserves Model 2's frozen cohort. The earlier policy-v2
commands, counts and validation results below reproduce their historical releases.

The [Tier A/B integration](allelochemical-tier-ab-additions.md) is the preceding policy-v2
model-input release, with 77 shared positive structures and preserved policy-v2
precedence and holds. The earlier reconciliation counts below remain historical.

Current modeling: [provenance-aware exploratory development](allelochemical-model-development.md)
separates original experiments from shared secondary documentation. The old
three-component grouping remains an ascertainment sensitivity, not a blanket
barrier to development. Independent qualification is still unrun.

## Reviewed-evidence reconciliation: policy v2

Current local release: `experiments/data_acquisition/allelochemical-classification-2026-12-02/review-reconciliation-v4/`.
This supersedes the initial preflight counts, without altering its frozen outputs.

| Supported tier | Exact structures | Evidence records |
|---|---:|---:|
| P1 | 47 | 48 |
| P2 | 12 | 81 |
| P3 | 9 | 25 |
| N1 | 60 | 60 |
| N2 | 200 | 200 |
| N3 | 8 | 52 |

These counts overlap. After positive precedence, model 1 has **53 positives and
60 negatives**, and model 2 has **53 positives and 193 negatives**. The two
multicomponent commercial forms retain labels, but their feature status requires
model abstention. This is reviewed compound membership, not universal activity,
inactivity, synthetic origin or safety.

The reconciler consumes the adopted record-level ledger, historical occurrence
and activity reviews, existing commercial and dietary cohorts, the scientific
book with exact curation locators, five reviewed primary plant releases, the
named-enantiomer pulegone fits and the existing flavonoid transcription. Source
claims without a task role stay available. Provider-only tested-form uncertainty
does not become a primary positive or a permissive training label. Generic
stereochemical or positional names are held when they cannot resolve the selected
form; conventional unambiguous natural-product names and maintained exact-name
mappings reuse the accepted identity, with their resolution rationale retained.

The 324 flavonoid native/control cells, SD, source significance, species, dose,
duration and mean-ratio quantities were checked against the existing primary XML.
This resolves **586** of the **588** mirrored missing-source hold entries. One
published cell, `FLAV2012:T1:R6:C5`, reports **10.3 germinated seeds** against
**10 seeds per dish**. Its two mirrored review entries remain held for that
concrete source-context conflict. No value is capped, corrected or imputed.
The effective original review frame is **11,768 Confirmed, 6,491 Held and
15 Excluded**; these are scoped claims, not independent experiments or labels.

Review products:

- `report.md`, `reconciliation_summary.json`: current support and scope totals.
- `hold_resolutions.csv`: each old review ID, original decision, matched primary
  cell, resolution, reason and reviewer attribution.
- `remaining_upstream_holds.csv`: each still-held/excluded original claim with
  its original checks, uncertainty, source locator and next action.
- `classification_holds.csv`, `source_eligibility_audit.csv`: source-specific
  identity, context and route decisions, including why a claim cannot create a target.
- `primary_cell_recovery.csv`: the full 324-cell comparison and the source-count anomaly.
- `compound_disposition_audit.csv`: a reason and evidence IDs for every compound,
  distinguishing an accepted task role from a retained out-of-task claim.
- `negative_ascertainment.csv`: the dated exact-key/alias search, corpus hashes,
  positive candidates, related forms, outcome and repository-only limitations.

The label release's `held_labels.csv` describes only the prepared classification
ledger; it is not the full historical hold register. Use `remaining_upstream_holds.csv`
and `classification_holds.csv` above for unresolved reviews and source-specific
interpretation holds. All 18,274 original review decisions remain available.

Verification passed 1,078 pipeline tests, 634 analysis tests (58 focused
allelochemical tests) and both Ruff checks. Current release inputs, outputs and
code hashes match. Historical biological labels and frozen products are unchanged.


Targets are in `reconciled-labels-v1/`; updated sample-size planning is in
`reconciled-feasibility-v1/`; cross-task development memberships and group-support
checks are in `reconciled-splits-v1/`, under the same release root. That original
**all-sources** design has three positive-bearing protected components, despite
53 positive structures, because it also joins shared secondary documentation.
It remains preserved as an ascertainment/transfer stress. The current
[model-development design](allelochemical-model-development.md) distinguishes
original experiments, chemistry and secondary documentation from provenance;
its primary-joint development protocol has 22 positive-bearing components and
supports five folds for both tasks. This is not certification of 22 independent
experiments. No untouched qualification sample is declared.

Reproduce into fresh directories from the repository root:

```bash
BASE=experiments/data_acquisition/allelochemical-classification-NEW_RECONCILIATION
uv run --project analysis --locked --offline python analysis/allelochemical_reconcile.py \
  --adoption experiments/data_acquisition/2026-12-02-human-review/adopted-v1 \
  --dietary analysis/outputs/food-comparator-200-audit-2026-11-05 \
  --historical analysis/outputs/human-review-adopted-2026-11-11-final \
  --prior experiments/data_acquisition/allelochemical-classification-2026-12-02/inventory-v4 \
  --book Allelopathy_Potential_for_Green_Agriculture.md \
  --provenance notes/provenance/natural-products.md \
  --potency experiments/data_acquisition/2026-12-01-evidence-expansion/pulegone-potency-v3 \
  --cache experiments/data_acquisition/2026-12-01-evidence-expansion/cache \
  --plant-release experiments/allelopathy-model-evidence-2026-11-25/plant-release-v1 \
  --plant-release experiments/allelopathy-model-evidence-2026-11-25/carvacrol-release-v2 \
  --plant-release experiments/allelopathy-model-evidence-2026-11-25/angelini-release-v1 \
  --plant-release experiments/allelopathy-model-evidence-2026-11-25/momilactone-plant-v2 \
  --plant-release experiments/data_acquisition/2026-12-01-evidence-expansion/eugenol-evidence-v3 \
  --flavonoids experiments/compatible-assays-2026-11-12 \
  --flavonoid-xml experiments/import-expansion/plant-screen-inputs/de-martino-2012.xml \
  --reviewed-at 2026-12-02 --output "$BASE/reconciliation"
uv run --project analysis --locked --offline python analysis/allelochemical_labels.py \
  "$BASE/reconciliation/candidate_evidence.json" "$BASE/labels" \
  --policy analysis/resources/allelochemical_classification_policy_v2.json
uv run --project analysis --locked --offline python analysis/allelochemical_feasibility.py \
  "$BASE/reconciliation/inventory.json" "$BASE/feasibility"
uv run --project analysis --locked --offline python analysis/allelochemical_splits.py \
  "$BASE/labels" PARTITION_PLAN.json HISTORICAL_EXPOSURE.json "$BASE/splits"
```

The local provenance file and frozen research inputs are absent from a clean clone;
the manifests identify the actual paths and hashes. A reviewed release must be
provided explicitly; missing source or native-cell disagreements fail verification.
A separately evidenced source resolution never rewrites the old Held decision.
No retrieval credentials, network calls, frozen label edits or remote pushes are
required for reconciliation.


The initial v1 preflight below is historical. Its small admitted cohort reflected
an unfinished importer, not an exhaustive shortage of reviewed repository evidence.
The [v2 policy](../resources/allelochemical_classification_policy_v2.json) retains
P1/P2 positives and the same three comparator roles while reusing existing review
decisions. Confirmed claims without a classification route are `retained_scope`,
not blanket scientific holds. Historical Held/Excluded decisions retain priority;
a later source-based resolution must name the original review and its evidence.

Classification labels and model feature support are separate. A reviewed commercial
salt can retain its exact full-form identity and N1 role even when the current
single-component feature calculator must abstain. No salt stripping or parent
substitution occurs. Comparator ascertainment against a declared, hashed repository
corpus is explicitly **repository-only development evidence**; it is not an exhaustive
external literature search, proof of inactivity, or qualification reference certification.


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

## Statistical feasibility (AC-03)

```bash
uv run --project analysis --locked --offline python analysis/allelochemical_feasibility.py INVENTORY/inventory.json FEASIBILITY --max-n 10000
```

The code reuses `plant_abstention.upper_for_bound` for individual exact 95%
one-sided bounds. Undefined empty denominators stay null. It calculates all
zero-through-five-error minimum sample sizes, exact-binomial power for true FOR
0.5%, 1%, 2%, 3% and 4%, and first crossing of 80%/90% power through 10,000
independent negative predictions. Power is sawtoothed at allowed-error changes;
minimum planning sample size is not a sequential stopping rule.

The requested 2% true-FOR, 80% power scenario first requires **234 independent
negative predictions**. At assumed 30% negative-screening coverage that corresponds
to **780 evaluation groups**, before feature, reference-label and applicability
losses, in addition to separate development and threshold-selection cases. These
are planning assumptions, not achieved model performance. The best-case zero-error
minimum is 59; simultaneous two-task 95% confidence via Bonferroni requires 72
zero-error independent negatives per task. The initial inventory establishes no
untouched qualification groups and no strict class-bearing development groups.

## Bounded source acquisition (AC-04)

```bash
uv run --project analysis --locked --offline python analysis/allelochemical_acquisition.py INVENTORY ACQUISITION
uv run --project analysis --locked python analysis/allelochemical_acquisition.py INVENTORY ACQUISITION_WITH_SOURCES --cache CACHE --dotenv .env
```

The first command prepares queries without contacting providers. The second uses
the existing credential loader and literature transport, source snapshot hashing,
JATS parsing and supplement extraction. `--offline` with `--cache` replays existing
snapshots. Credentials never enter release products. The versioned profile caps
one initial hit per compound and 20 full-text attempts per batch. This is bounded
discovery, not exhaustive negative ascertainment. Every retrieved claim remains a
review candidate; no search hit or provider transcription creates a label.

Priority is driven by measured task/class group deficits and chemistry diversity,
with shared positive support benefiting both tasks. Expected independent-group
yield remains unknown until original-study and chemistry links are reviewed.
Commercial herbicide and dietary gaps compete on the same deficit rule. Source
review must address exact forms, source passages, full response series, uncertainty
and original lineage before another batch. Regulatory commercial evidence requires
its own source recovery; PubMed alone does not establish N1. Acquisition never
selects final qualification cases using model errors or difficulty.

## Protected memberships (AC-05)

```bash
uv run --project analysis --locked --offline python analysis/allelochemical_inventory.py ADOPTED_REVIEW_RELEASE DIETARY_AUDIT_RELEASE HISTORICAL_ADOPTION_RELEASE UPDATED_INVENTORY --additions REVIEWED_ADDITIONS.json
uv run --project analysis --locked --offline python analysis/allelochemical_splits.py LABEL_RELEASE PARTITION_PLAN.json HISTORICAL_EXPOSURE.json SPLITS
```

`PARTITION_PLAN.json` maps stable `global_group` IDs to `development`,
`threshold_selection` or `qualification` in `group_roles`, and declares
`qualification_group_count`. Unassigned groups remain development. A nonempty
qualification sample also requires `population`, `sampling_design`,
`evidence_cutoff` and `selection_seed`. Representatives are selected by the minimum
SHA-256 of `seed:full_key` across all group members, including unresolved cases;
labels cannot influence selection. This estimates group-representative performance,
not compound-weighted performance. Exact sample size is checked before publishing.

`HISTORICAL_EXPOSURE.json` maps full keys to `unused_verified` or a documented
previously trained/evaluated/inspected status. Missing information is unknown.
Qualification rejects every component with unverified independence or exposure.
Fold membership is global across both tasks. Five-fold class support is checked
on both training and validation memberships, with explicit deficits on failure.
The first release reserves zero qualification groups; it does not disguise
previously inspected or unknown-exposure compounds as a prospective holdout.

The bounded source review adds two exact P1 designation routes from
[the 2013 scientific review](https://doi.org/10.1007/s10886-013-0240-0):
benzoxazolin-2(3H)-one and leptospermone. Exact named neutral achiral forms match
existing selected identities. Source passages, paragraph locations, citation
chains, snapshot hashes and automated reviewer attribution are retained locally.
Both are secondary-only designations; original experiments are not admitted as
primary evidence. The shared review is protected as source dependence while
original-study independence remains unverified. This gives two positive structures
in one protected group for each task, zero ready negative targets, five P3 routes
and 200 N2 membership routes. Omitting secondary-only designations leaves no
strict positives in this bounded pass. Broader grouped claims and putative
allelochemicals were not silently promoted.

AC-06 through AC-11 are scientifically blocked: neither task has negative targets
with completed positive-evidence ascertainment or five independently supported
class-bearing development groups; no untouched qualification groups exist.
Model profiles, calibration, thresholds, policy sensitivities and final freezing
must wait for those inputs. No model is fitted, no operating rule is frozen and
no qualification attempt is consumed. These are explicit unexecuted stages,
not successful model improvements or qualified screening rules.

## Reporting and current release (AC-12 supported portion)

```bash
uv run --project analysis --locked --offline python analysis/allelochemical_report.py INVENTORY LABEL_RELEASE FEASIBILITY SPLITS ACQUISITION REPORT
```

The reporter verifies upstream products and emits `report.md`, the two-task final
summary, explicit stage/qualification statuses, owner-specific blockers and a
figure-status register. It refuses to substitute this blocked-stage report for
supported model evaluation. Three supported figures show evidence routes,
structure/group counts and hypothetical qualification power; nine empirical
performance figures remain explicitly `NOT_RUN`. Undefined metrics stay null.

The local ignored release root is
`experiments/data_acquisition/allelochemical-classification-2026-12-02/`.
Final pointers are `inventory-v4/`, `evidence-v4/`, `feasibility-v4/`,
`splits-v3/` and `report-v2/`. Earlier initial passes, acquisition and source reviews
remain unchanged. Source review additions are in
`source-review-v1/reviewed_additions.json`; its manifest binds the exact retrieved
source bytes and input ledger. The final report manifest binds all supplied
upstream products and current code/lockfiles.

Reproduce this local run from the root (all real inputs remain ignored):

```bash
BASE=experiments/data_acquisition/allelochemical-classification-NEW_DATE
ADOPTION=experiments/data_acquisition/2026-12-02-human-review/adopted-v1
DIETARY=analysis/outputs/food-comparator-200-audit-2026-11-05
HISTORICAL=analysis/outputs/human-review-adopted-2026-11-11-final
uv run --project analysis --locked --offline python analysis/allelochemical_inventory.py "$ADOPTION" "$DIETARY" "$HISTORICAL" "$BASE/inventory"
uv run --project analysis --locked python analysis/allelochemical_acquisition.py "$BASE/inventory" "$BASE/acquisition" --cache CACHE --dotenv .env
# Review source passages/forms and retain a separately hashed REVIEWED_ADDITIONS.json.
uv run --project analysis --locked --offline python analysis/allelochemical_inventory.py "$ADOPTION" "$DIETARY" "$HISTORICAL" "$BASE/inventory-reviewed" --additions REVIEWED_ADDITIONS.json
uv run --project analysis --locked --offline python analysis/allelochemical_labels.py "$BASE/inventory-reviewed/candidate_evidence.json" "$BASE/evidence"
uv run --project analysis --locked --offline python analysis/allelochemical_feasibility.py "$BASE/inventory-reviewed/inventory.json" "$BASE/feasibility"
uv run --project analysis --locked --offline python analysis/allelochemical_splits.py "$BASE/evidence" PARTITION_PLAN.json HISTORICAL_EXPOSURE.json "$BASE/splits"
uv run --project analysis --locked --offline python analysis/allelochemical_report.py "$BASE/inventory-reviewed" "$BASE/evidence" "$BASE/feasibility" "$BASE/splits" "$BASE/acquisition" "$BASE/report"
```

For the present no-qualification run, the plan is
`{"group_roles": {}, "qualification_group_count": 0}` and the exposure registry
is `{}` (unknown, therefore development only). These conservative inputs do not
assert that all holdings were previously evaluated. No commands for model fitting,
calibration, threshold selection, final model/rule freezing or qualification are
implemented yet: their required evidence is blocked, and those stages remain
outstanding. Implement them against sufficiently supported protected memberships;
do not substitute a historical target or lower the support guards.

Verification: 1,078 pipeline tests, 619 analysis tests (43 new focused checks),
and both Ruff checks pass in the locked environments. Final release input,
product, code and lockfile hashes were checked; the 43 upstream input declarations
across the three existing holdings releases also match. All intermediate releases
remain unchanged. Native potency quantities remain potency; the two missing
pulegone slots remain missing. The source-gap audit preserves all 76 missing
adopted-registry artifact paths and expected hashes without claiming that every
entry is needed by these tasks. Three generated figures were visually inspected.
No historical label changes, dependency changes, credentials or ignored research
inputs are included in commits. No remote push was performed.
