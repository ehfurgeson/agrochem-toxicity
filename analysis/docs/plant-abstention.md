# Plant inactivity validation

Run the validator once with an assay-specific rule selected using development
data and with predictions from an untouched test. The CLI writes
`validation_report.json` and a manifest pinning exact policy and prediction
bytes. A fresh destination is required.

The policy JSON declares `context`, `inactive_max`, `active_min`,
`development_split` and optionally `for_target` (default 0.05). Threshold
ties go to their respective lower or upper decision. The predictions JSON
declares `test_split` and a `cases` array with one row per validation case.
Each row supplies `id`, `context`, `probability`, `applicable`, `actual`,
`chemical_group` and `source_lineage_id`. Use null for unknown labels or
missing scores. The validator requires different declared split IDs.
The input producer must establish actual membership separation and preserve
the pre-test policy.

Use `--independence-attested` only when study and chemistry independence and
the untouched evaluation design are documented. Correlated cases or unresolved
labels suppress the binomial confidence claim. False omission uses missed
actives divided by cases proposed inactive. The compared false negative rate
uses all actual actives in the assay. Chemistry and study cluster summaries
show how many groups contained an omission. They are descriptive sensitivity
checks.

With zero misses, the strict 5% and 1% upper-bound targets require 59 and 299
independent proposed inactive cases, respectively. The test report labels
proposed inactivity `uncertain` unless the configured bound gate passes.
Cases passing the active threshold are `likely_active` within the specified
context. The policy is a validation contract for supplied development-frozen
scores. The current checkout has no independently supported plant probability
calibration or validated inactivity threshold.
