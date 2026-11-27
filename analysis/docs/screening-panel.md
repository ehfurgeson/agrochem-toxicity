# Context-specific screening panel

The first executable [roadmap](model-screening-status-2026-11-27.md#roadmap-to-a-multi-model-screening-panel)
boundary is a development protocol, loaded and validated by
`analysis/screening_protocol.py`. The versioned default is
[`screening_barnyardgrass_radish_v1.json`](../resources/screening_barnyardgrass_radish_v1.json).
It anchors barnyardgrass and radish normal-seedling germination at 15 days,
250 mg/L nominal single-compound exposure, and the reviewed Tween vehicle.
This laboratory context is supported by the existing
[Angelini source review](allelopathy-model-evidence-2026-11-25.md#plantaquatic-comparator-follow-up).
It does not establish a field formulation or useful application range.

The 40% minimum weed inhibition and 20% maximum crop inhibition reuse the existing
descriptive bands for development comparisons. They have not been selected by
optimizing nomination performance. The evidence was already inspected and cannot
serve as an untouched test. Future changes require a new protocol version,
development-only threshold selection, and an independently acquired test panel.
The review budget is 12 exact forms; numerical error-cost weights remain unresolved.

Rat acute oral LD50 and 48 h Daphnia immobilization EC50 are separate required
hazard axes for this initial planning screen. Their context and effect directions
are explicit, but exposure-based numerical thresholds remain unresolved. The
loader rejects attempts to activate those thresholds under this draft contract.
Other exposure routes and hazards need a field-use review. Missing hazards and
unverified natural occurrence remain unknown. This protocol cannot authorize
candidate advancement, physical assays or a claim of safety.

## Build a support-audited development panel

Run from the repository root in the locked analysis environment, using a fresh
output directory. Repeat `--release` for distinct reviewed releases. No network
access, refitting or threshold search occurs.

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/screening_panel.py \
  --release experiments/allelopathy-model-evidence-2026-11-25/angelini-release-v1 \
  --reviews analysis/resources/plant_angelini_selectivity_v1.json \
  --output experiments/screening-panel-2026-11-27/panel-v2
```

Use `--protocol PATH` for a separately versioned draft with the same schema.
Every supplied observation appears in `observation_audit.csv` with its original
context, response, qualifiers and provenance, plus eligibility and matching reasons.
Exact finite responses must match the protocol species/context, endpoint, medium,
vehicle, nominal dose axis/range and elapsed time. Source-adjudicated comparisons
use the existing selectivity review contract; an excluded or incompatible arm
cannot contribute to a matched pair. Bounds remain in the audit without being
converted to exact responses. Missing replication is counted, not imputed.

`contrasts.csv` keeps matched and held comparison records. `support.csv` reports
response bands, structure counts and study counts separately for weed and crop.
`split_membership.csv` and `split_audit.json` freeze existing exact, chemical,
study and joint study–chemistry splits. The joint split closes transitive bridges
across both plant arms before assignment and never falls back to a less protected
split. The default requires five folds, at least three development groups and two
outer groups, and low/high response support in each arm and partition. These are
minimum feasibility checks, not a power calculation or model qualification.
A missing independent split stops model comparison. All memberships are diagnostic:
already reviewed source data cannot become an untouched final test by relabeling it.

`protocol.json`, `support_summary.json` and `manifest.json` bind the configuration,
input bytes, code, lockfile and every product. All frozen source and product hashes
must match. Only drift in the historical `analysis/plant_evidence_release.py`
generator is allowed and explicitly recorded with frozen/current hashes; no frozen
manifest is rewritten. Missing sources, changed scientific inputs and changed
products fail verification. Inputs are rechecked before the completion manifest.
The output remains held under a draft protocol even if development support improves.

The 27 November run (`panel-v2`) reads 18 reviewed observations and retains six
matched observations, yielding three compound contrasts. All belong to one joint
study–chemistry group, so five-fold joint validation is infeasible. The other 12
observations concern species outside this pair. New same-protocol independent
studies and chemistry groups, including weak and intermediate responses, are
required before fitting or validating model agreement. Hazard and occurrence
review remain separate dependencies.
