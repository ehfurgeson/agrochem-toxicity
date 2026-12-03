# Release and model dictionaries

The register is a metadata snapshot of the selected seeds in
[release-seeds.json](release-seeds.json) and their recursive manifest dependencies.
It is not an assertion that every ignored file in the workspace was inventoried.
Scientific source bytes remain local except for the explicitly attributed
[public example](example/README.md). Historical manifests are never rewritten.

| Table | Row grain and key | Meaning |
| --- | --- | --- |
| [releases.csv](releases.csv) | One manifest; `manifest` is unique | Bundle digest, producing commit/command if recorded, independent product/dependency status, correction and access disposition. `unknown` means not recorded, never inferred from HEAD or directory version. |
| [files.csv](files.csv) | One portable file path; `artifact_id` hashes that path | Actual local bytes/digest, media type and CSV record count where bounded inspection permits. It is not an accepted-observation count. A file can have many consumers in dependencies. |
| [dependencies.csv](dependencies.csv) | One manifest/field/recorded-path assertion | Expected and actual digests, kind and result. Several expected digests for one current path are retained. `{historical_root}` redacts the machine prefix; the original locator remains in the immutable local manifest. |
| [models.csv](models.csv) | One versioned task/profile/calibration/protocol or no-fit context; `model_id` | Target, native unit/direction, input features, admissible evidence, cohort product digest, split, predictions/metric filter, reconstruction route, applicability and independent-evaluation status. An archived score is not a replayed fit. |
| [claims.csv](claims.csv) | One displayed claim; `claim_id` | Release, filename, filter, value, denominator, split, evidence role and units. A classifier eligible denominator includes abstentions; scored cases are in its underlying metrics table. |
| [trace.csv](trace.csv) | One traced source cell; `observation_id` | Native quantity, relation, unit, exact form, review IDs, original/scoped decisions and transformation assumptions. |
| [recoveries.csv](recoveries.csv) | One originally missing locator; `recorded_path` | Immutable Git commit/path and expected digest; recreate explicit local file mappings without changing historical manifests. |
| [workflows.csv](workflows.csv) | One tracked non-test Python module; `path` | Workflow ownership and script role. Imports and file locations are unchanged. |

`verified` means the named file matches its recorded SHA-256 now. Product
verification checks output bytes. Dependency verification checks input, code and
lock assertions separately. Neither proves scientific validity, upstream replay
or permission to redistribute. `partial_inputs` includes missing files, mismatched
historical versions and unmapped paths; inspect the edge table for the exact
cause. `not_recorded` cannot be promoted to verified. A missing producing commit
cannot be filled from the current Git revision. Code found in a sibling branch
is only a recovery lead until its digest and behavior are checked.

Both project locks are registered as dependencies. Missing or changed historical
locks need the original environment for exact replay. `successor` and
`correction_reason` record known corrections; a larger version number alone does
not supersede another release. Rights marked unknown require provider retrieval
or authorized maintainer transfer. No public archive URL has been invented.

## Scientific table contracts

| Product | Native grain / key | Units and joins |
| --- | --- | --- |
| Classifier `compound_labels.csv` | Exact full structure / `full_key` | `model_1_target` and `model_2_target`: 1 positive, 0 task-specific comparator, blank unlabeled. N2 dietary membership and N3 context-specific tested low are different ascertainment routes. |
| Classifier `evidence_ledger.csv` | Claim / `evidence_id` | Many claims per full key. Native units, source locator, original review and later classification disposition stay separate. Join on full key plus claim/cell, never compound name alone. |
| Classifier `out_of_fold.csv` | Task/profile/calibration/full key | Positive-oriented probability; fold and global group identify development protection. Blank probability abstains. `nested_selected` evaluates fold-specific selection, not a final frozen estimator. |
| Oral `predictions.csv` | Profile/full key | Observed and predicted log10 LD50 in mg/kg; higher means lower acute oral potency. Back-transform with `10**value`; do not confuse dose and daily dose. Exact frozen-A targets differ from teacher B. |
| Daphnia `predictions.csv` | Basis/protocol/profile/observation | Log10 EC50 mg/L, static 48 h immobilization. Higher means lower potency. Nominal and measured concentration bases remain separate; study-series rows are not native replicates. |
| Additional endpoint tables | Endpoint/profile/full key; observations retain native source IDs | Numeric log regressions and binary calls cannot share an axis. Inhalation mg/L, dermal mg/kg, LLNA percent and LOEL mg/kg/day require separate contracts. Full preprocessing reconstruction is unverified. |
| Plant measurement audit | Native record / `raw_record_id`; admitted cell / `observation_id` | Signed inhibition in percentage points, with native dose/unit, species, cultivar, tissue, medium, vehicle/control, exact duration and response basis. Negative inhibition is stimulation; zero is retained. Blank, bounded and not-reported are not zero. |
| Pulegone potency audit | Study/table cell / `observation_id` | Fitted IC50 mg/L and its reported fit SE. No dose-level percent response can be inferred from IC50; missing cells remain missing. |
| ECOTOX source-context support | One native context signature | Provider reference IDs are lineage proxies, not verified original experiments. Corrected v8 withholds result 2063905. |

## Portable integration contract

[ensemble_review.py](../../analysis/ensemble_review.py) consumes three CSV tables
and a versioned task policy. Native identities have unique
`(catalog_release, native_catalog_id)`; several IDs may map to an exact full key.
Invalid identities survive in the identity audit. Every prediction/evidence row
must map to a valid catalog form. This adapter reports native rows and unique
exact forms separately.

Prediction key: `(catalog_release, full_key, task_id, context_id, model_version,
role)`, where role is `OOF`, `external` or `frozen_model_inference`. Units, direction
and context must equal the declared task contract. Estimates need finite values
or an unavailable reason; intervals need finite ordered bounds or an explicit
uncertainty-unavailable reason. Include nearest-training similarity, training
overlap, applicability and abstention fields when available; unavailable
applicability blocks selection. Exactly one selected version/role per task can
enter a card. Duplicate model versions fail rather than multiplying card rows.

Measured evidence key: `(catalog_release, full_key, observation_id)`. It requires
`evidence_class=measured`, native relation, source locator and disposition. It
stays alongside predictions. Accepted exact observations take precedence in the
exploratory vector; conflicting observations remain a hold, never a median.
Bounds are retained, and a bound establishing an adverse measurement also holds
the card. No favorable prediction erases a known adverse measurement. Binary
alerts can be separate lower-is-favorable tasks with unit `binary_call`.

Pareto fronts compare point estimates only within identical coverage and
applicability strata. Higher/lower directions are explicit in the task policy.
Exact full key then catalog release break ties deterministically under a fixed
review budget. Missing required axes, unresolved applicability, training overlap
and abstentions go to evidence recovery. Complete profiles may be selected for
evidence review. Qualification is always reported separately as NOT_EVALUATED;
the adapter cannot authorize experimental advancement. The synthetic policy's
numeric cutoffs are wiring examples only.
