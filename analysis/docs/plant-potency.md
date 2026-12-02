# Provider-reported plant potency endpoints

The [2 December user-adopted review](independent-evidence-review.md) confirms the
scoped provider/native claims for all 2,233 retained endpoints while keeping the
3,739 hold decisions. It preserves bounds, approximate values and original-source
uncertainties; confirmation does not establish primary tested-form or assay approval.

`ecotox_plant_potency.py` creates a separate ECOTOX EC50/IC50/ED50 source view.
These are reported concentrations or application doses associated with a
50-effect endpoint. They are not measured percent responses at an administered
dose, a universal herbicidal-activity label, or an independently verified assay.
The script performs no retrieval, unit conversion, model fitting or adoption.

## Inputs and command

Run from the repository root in the locked analysis environment:

```text
uv run --project analysis --locked --offline python analysis/ecotox_plant_potency.py INVENTORY FROZEN_IDENTITIES IDENTITY_RELEASE OUTPUT
```

`INVENTORY` is the verified `plant-inventory-v2` bundle. `FROZEN_IDENTITIES`
contains the exact `chemical_identity.csv`, `A_observations.csv` and
`B_predictions.csv` used by `IDENTITY_RELEASE`, the verified continuous ECOTOX
identity-recovery bundle. Those three input hashes must agree. Reviewed EPA
detail snapshots are rehashed and their representations revalidated before
using the identities. The chemical identity use of A/B does not import their
toxicity outcomes or teacher predictions as plant endpoints.

The policy is `analysis/resources/ecotox_plant_potency_policy_v1.json`.
The current frame uses the literal codes EC50, IC50 and ED50. Other effect
levels and assigned/suffixed codes remain outside this frame. Active-ingredient,
dissolved, total and unionized concentration roles remain distinct. Formulation
or unspecified roles are held. A result needs a positive scalar primary value,
supported qualifier, explicit dose axis and unambiguous compatible structure.
Secondary concentration slots require role review; they are neither multiplied
into independent rows nor silently discarded when choosing a target.

Native units stay unchanged. Molar concentration, mass concentration, soil/dry
soil dose and area application remain separate. Ambiguous ppm is held. Native
direction and chemical-analysis flags remain explicit: an increase is not
automatically inhibition, and a reported measured-concentration flag does not
independently establish analytical exposure verification. Native min/max fields
remain source fields rather than invented confidence intervals.

## Outputs and interpretation

Use a fresh output directory. The release contains:

- `plant_potency.csv`: one retained endpoint per native result, with original
  value/unit/relation, all three concentration slots, identity basis, biological
  context, chemical-analysis code, source locator and unverified-primary status.
- `plant_potency.audit.csv`: one disposition for every input record, including
  outside-frame and held cases. Neither state means tested inactivity.
- `source_context_support.csv`: conditional chemistry/reference joint groups,
  keeping endpoint, units, concentration role, analysis method, direction and
  native exposure context separate. Provider reference IDs are not verified studies.
- `manifest.json`: policy, source/code/lock/product hashes, row accounting,
  missingness/hold totals, endpoint/axis counts and overlap with the response view.

Bounds stay bounds; approximate values are separately flagged. Only uncensored
reported values enter the group-support counts. These counts do not certify
primary methods, pure tested material, source independence or model readiness.
No dose/response conversion or 20%/40% activity band is applied to these endpoints.

## Verified recovery — 1 December 2026

The local `experiments/data_acquisition/2026-12-01-evidence-expansion/ecotox-potency-v2/`
release accounts for all 73,317 inventory records. The declared frame contains
5,972 records: **2,233 retained provider endpoints** and 3,739 held records;
67,345 records are outside the frame. Retained endpoints comprise 1,569 EC50,
360 IC50 and 304 ED50 reports across 242 structures and 170 provider reference
IDs. There are 1,902 uncensored, 299 censored and 32 approximate reports.

The 737 separate native contexts all fail the five-fold proxy joint-group check.
Concentration-analysis codes are U for 1,757 reports, M for 334, Z for 47,
NR for 88 and X for seven. These retain their ECOTOX dictionary meanings;
the cohort is not presented as 2,233 analytically verified measurements.
Zero native result IDs overlap the 487-row percent-response view, while five
provider reference IDs overlap. Different quantities or rows from a shared
paper do not establish independent new experiments. No strict primary admission,
new model, prospective-test result, safety clearance or nomination is added.
