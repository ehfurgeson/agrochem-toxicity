# Reviewed plant evidence release

`plant_evidence_release.py REVIEW SNAPSHOT_ROOT OUTPUT` publishes a new local
bundle from a UTF-8 JSON review file and previously acquired source snapshots.
The review file has two arrays, `sources` and `candidates`.

- A source entry declares `snapshot_id`, `source_database`, `retrieved_at`
  and `status`. A retrieved entry includes a root-relative `path`,
  `sha256`, provider `release`, and `access_status`. A failed entry
  includes `failure_reason` and can link to saved failure bytes.
- A candidate declares a unique `raw_record_id`, `snapshot_id` and
  `source_locator`. To be eligible it needs a separately referenced
  `primary_snapshot_id`, citation and exact primary locator, explicit
  experimental context, tested form and identity locator, and reviewer and
  date. A primary source can serve as both snapshots when it directly
  supplies the observation. Native and curation fields use strings, so raw
  values and qualifiers survive serialization. The complete field list is
  defined in `RECORD_FIELDS`. See the synthetic test for a complete example.
- Reviewers assign a canonical `source_lineage_id`, `assay_context_id` and
  `result_slot` across providers. A mirror must name its canonical native
  record in `duplicate_of` and match its slot, structure, species and
  endpoint. Two accepted claims on a slot require explicit resolution.

The run verifies snapshot hashes and computes normalized percent inhibition
from supported percentage scales or documented paired means. For
`treated_control_ratio`, use an exact positive control mean in the same unit
and a `control_locator`. The allowed endpoints are root length (mm or cm) and
germination fraction (treated and control percentages both within 0–100).
The pairs must measure the same endpoint at comparable exposure times;
first-germination-day root length is not a fixed-time growth observation.
Both native means and original source text can be kept alongside the derived percentage.
The transform is 100 times the difference divided by the control mean. It
preserves stimulation and does not propagate replicate-level uncertainty.
For every supported scale, the release keeps the native value,
preserves censoring direction through a decreasing transform, and leaves
missing, unsupported or contradictory results in the audit. Exact identity
requires review evidence and agreement with the structure-derived InChIKey,
connectivity and scaffold. Mixtures and ambiguous dose units enter quarantine.
An origin assertion has its own field and never changes response eligibility.
Nominal neat-liquid application in `uL/mL` uses the explicit
`volume_per_volume` axis. It does not imply either a measured dissolved dose
or a headspace concentration and is not converted to a mass or molar axis.
Dry filter-paper loads use `mass_per_disc` (`ug/disc`). A known stock
aliquot and concentration give the nominal mass applied before evaporation.
The release and quantitative benchmark keep this axis distinct from dissolved
concentration and from area-normalized field application.
Original table and assay locators are reviewer assertions, with source bytes
available for independent checking.

The bundle contains `source_registry.jsonl`, `plant_studies.csv`,
`plant_evidence_decisions.csv`, `plant_measurements.audit.csv`,
`plant_measurements.parquet` and a completion `manifest.json`.
The audit and decision ledger each contain one row per candidate. The
Parquet table contains eligible measurements and explicit bounds. A
failed write or an input hash change before completion leaves the destination
without a completion manifest. Use a fresh output directory for every run.

## Pilot decision

The starting quantitative endpoint is root length in radish and cress,
evaluated separately by species with matched control and exposure context.
The archived 120-hour panel gives comparisons for that endpoint, with only
eight radish and five cress high observations across repeated doses. The
cress scaffold-held-out forest improvement interval included zero and the
panel has no independent study transfer. These limits favor protected
evaluation of a continuous response before considering a classification
filter.

Use at least 40% and at most 20% inhibition as descriptive high and low
bands, respectively. Intermediate and stimulatory measurements are retained.
Require protected scaffold/connectivity and study-lineage results with
mean absolute error in percentage points, trial counts, and paired
group-level uncertainty. Stop at source recovery if independent support is
inadequate. Stop at an exploratory finding if improvement over the median
and dose-only baselines is unsupported. Inactivity validation requires an
independent cohort and a one-sided upper false omission bound below 5%, with
1% as an aspiration.

The imported plant-v5 bundle lacks its upstream adjudication inputs. The
[primary table review](plant-primary-table-review.md) describes a separate
curation release built from archived source bytes.
