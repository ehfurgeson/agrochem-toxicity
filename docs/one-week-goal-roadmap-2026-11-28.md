# One-week roadmap to the research goals

Prepared **28 November 2026** against local branch `feat/plant-response-expansion`,
through **`250794a`**. Capacity: **one researcher, 20 focused hours over seven days**,
as specified by the user. Day 1 is the chosen execution start; the schedule does
not assume seven full working days. Continue with local incremental commits and
no pushes. This document preserves the original review and execution plan.

**Execution status, 30 November 2026:** the bounded preliminary package is
complete, including the roadmap's explicit evidence holds: three held dossiers,
two binding case studies and a ten-slide rendered presentation. No compound was
nominated and no new human labels were adopted. See the
[execution report and reproduction commands](../analysis/docs/goal-week-results-2026-11-30.md)
for deliverables, acceptance outcomes and remaining source/validation gaps.

**Recommended outcome:** finish a reproducible preliminary research package that
compares the available biological groups and toxicity evidence, characterizes two
known protein interactions, and presents a small, explicit evidence-review queue.
The main constraint is comparable, independently traceable evidence. More model
families alone will not resolve it. A generally validated, safer field bioherbicide
is a longer-term objective and cannot be promised within these 20 hours.

## 1. Goals and what counts as achieving them this week

The unchanged local `notes/GOALS.md` defines the research compass. Its scientific
objectives are broader than the original multi-model screening roadmap. The week
must address both toxicity/chemical differentiation and known protein binding.

| Goal | Week-one deliverable | Boundary on interpretation |
| --- | --- | --- |
| Compare natural compounds and synthetic/commercial herbicides | An exact-structure membership table and endpoint-specific toxicity comparison with measured values, qualifiers, source coverage and missingness | A selected commercial-herbicide cohort is a purposive comparator; manufacture and natural occurrence can coexist |
| Distinguish natural herbicidal, natural non-herbicidal and herbicidal compounds | A task-specific group/support table: natural measured-active, natural tested-low-response, commercial-herbicide comparators, and a separate unknown group | “Tested low response” applies to the declared species, endpoint, dose and time. It does not establish universal inactivity; unknown is never inactive |
| Find differentiating properties | Descriptor distributions, raw points, group sizes and effect summaries; reuse supported model weights/F1/OOB diagnostics | Small, non-comparable groups cannot support general biological classification or causal feature claims |
| Track 1: start from toxicological evidence, identify natural compounds, compare LD50 bins | Exact-form occurrence links joined to a separate rat acute oral evidence table, using the historical 1,080/3,400 mg/kg bins descriptively | Low LD50 means greater acute lethal potency. A high bin is not a safety determination or a replacement for other hazards |
| Track 2: characterize literature-backed natural herbicidal compounds | Three completed or explicitly held compound dossiers from the existing matched plant panel, with a bounded search for additional compatible evidence | No minimum “successful hit” quota; contradictions and failed source recovery are valid outputs |
| Characterize known natural-product–protein interactions | Two source-linked structural case studies: tentoxin and cornexistin/bound diacid, with protein identity, organism, construct and evidence limits | Experimental complex evidence is not Kd/Ki, validated weed selectivity or proof that the parent and bound form are interchangeable |
| Deliver analyzed datasets, workflows and an end-of-semester presentation | A manifest-backed local results package, exact reproduction commands, figures, and an 8–10-slide presentation with sources and limitations | The package supports preliminary conclusions; it must display unresolved evidence rather than imply project-wide validation |

Natural origin, manufacture, use as a herbicide and measured response must remain
separate columns. A compound can occupy different response groups in different
assays. Do not force all structures into three mutually exclusive global labels.
Keep historical human-adopted decisions separate from new AI-reviewed experimental
records; new work must not overwrite those decisions.

## 2. Repository review: what is implemented and reusable

Review scope covered the tracked component inventory, owning scientific contracts,
representative implementation paths, local result manifests and source availability,
and both complete offline test suites. It was a repository-wide capability and
readiness review, not a fresh fit of every historical model or independent
adjudication of every paper. The checkout contains 238 tracked Python files,
including 34 pipeline test modules and 73 analysis test modules.

| Component | What exists now | Remaining gap and week-one use |
| --- | --- | --- |
| `pipeline/src/agrotox/` | PubChem/CompTox acquisition and caching, identity decisions, normalization, typed provenance, endpoint matching, EPA hazard/property/ToxCast/TEST adapters and bounded ChEMBL retrieval | Reuse the source and identity contracts. Broad source coverage does not establish comparable potency or scientific eligibility. No general pipeline rewrite |
| ECOTOX workflows | Bulk inventory, bounded selected-result import, approved exact mappings, explicit context policies and duplicate-review tools | Identity approval does not resolve exposure basis, duration, original-study overlap or all rat records. Reuse reviewed subsets and keep unqualified records out of comparisons |
| Cached analysis and presentation | Offline rebuild, availability/descriptor distributions, contextual evidence views, a maintained marimo notebook and existing HTML exports | The default presentation emphasizes the curated selection and availability. It does not automatically tell the latest biological-group, binding and validation story |
| Structural analysis | Formula, descriptor and Morgan representations; scaffold-held-out selection/cohort models; fixed/nested diagnostics; train-fitted preprocessing | Strong selection discrimination is not herbicidal activity. Use descriptive chemistry and explicitly named supported targets; do not relabel cohort models as biological classifiers |
| Human review and biological groups | 19 adopted occurrence labels; 80 activity decisions across four supported policies; a 30-structure provenance-comparator model | The K1998 comparison has 5 natural active, 14 natural activity-unknown, **0 natural tested-low**, and 58 selected-herbicide comparators. These are not assay-matched classes |
| Reviewed group toxicity synthesis | Fixed-cutoff oral tables, source and censoring counts, descriptor summaries and plots | In that historical synthesis, only 1 natural-active compound has an exact LD50 summary, versus 26 commercial comparators. Report this denominator imbalance; do not infer a population toxicity difference |
| Pooled plant activity | Corrected plant-v5: 733 observations, 211 structures and 76 references; pooled logistic/forest and representation/context experiments | Mixed assays and recurring chemistry limit transfer. Historical 120-structure overlap is superseded by 49. Reuse corrected evidence, not retracted bundles |
| Quantitative plant models | Compatible-context regressions, task inventory, protected chemical/study/joint splits, dose curves and an inactivity validator | Several study-transfer comparisons fail simple baselines; joint support is sparse. No general crop–weed selectivity model or independently calibrated inactivity gate |
| Current matched screen | Barnyardgrass–radish development protocol; three compound contrasts from six observations in one study–chemistry group; three held cards | One study cannot qualify a model screen. The 250 mg/L/15-day assay is a laboratory anchor, not a field application recommendation |
| Rat oral models | Frozen A with 4,234 structures; accepted source expansions; descriptor and fingerprint classifiers/regressors; fixed common-case predictions, weights and OOB diagnostics | Morgan regression lowers observed MAE but has worse threshold-tail behavior in the latest oral diagnostic. Independent original-study transfer and calibration remain unresolved |
| Agreement and source-lineage diagnostics | Fixed 12-form oral review comparison; 5,935 native ICE cells verified; a five-compound error-directed source-review queue | Strict agreement leaves 44% unscored and still includes one observed low-LD50 case in its high-bin pool. Eight provider reference labels do not establish original-study membership |
| Aquatic and additional hazards | Separate nominal/measured Daphnia work, external probes and endpoint-specific literature ledgers; additional endpoint models/results in the import-coverage workstream | External aquatic transfer is weak and measured support sparse. Other endpoint diagnostics carry provider assumptions; use relevant observed liabilities and review flags, not a combined safety score |
| Catalog integration | Exact-key joins, corrected integrated screen and a larger sibling-commit catalog report | Catalog matches do not prove occurrence. Keep `02ede39` report provenance explicit; do not silently import its workflows or count linked models as independent votes |
| Protein binding | `binding_catalog.py`; two experimental complexes, three construct sequences, parent/bound identity checks and 15 author-reported contact descriptions | Finish bounded characterization. Original occurrence, residue-to-sequence mapping, density validation, affinities and weed orthologs remain incomplete |
| Source references | Preserved allelopathy reference text and four herbicide-target CSV exports | Some exports have repeated headers, placeholders and uncertain version history. Preserve original bytes; normalize only into separate, cited products |
| `prototype/` and local preparation scripts | Historical retrieval and ignored preparation utilities | Historical context only. Do not use them as a replacement for maintained contracts or restart curation over current reviewed inputs |
| Reproduction and distribution | Separate locked environments; synthetic tests; local manifests, snapshots and a historical same-disk preservation archive | A clone lacks real scientific inputs. Absolute paths, several manifest formats, historical code drift and distribution rights need explicit handling in a small handoff package |

Starting points: [architecture](architecture.md), [data contract](data.md),
[reviewed biological groups](../analysis/docs/human-review.md),
[plant benchmarks](../analysis/docs/plant-response-modeling.md),
[binding pilot](../analysis/docs/binding-evidence.md), and
[current screening work](../analysis/docs/screening-panel.md).

### Verification performed for this review

- Locked offline pipeline suite: **1,078 passed**; analysis suite: **514 passed**.
  Both component Ruff checks passed. These are fresh checks, not historical counts.
- Rehashed **65 product files across eight selected bundles**: adopted human
  review, reviewed-group synthesis, binding pilot, approved ecological comparison,
  Angelini release, plant-v5, oral agreement and oral lineage. No product mismatches
  were found. This is not a claim that every historical bundle/upstream was audited.
- All declared upstream paths in the six checked legacy/source manifests above
  currently exist, including the binding pilot's 17 inputs and plant-v5's eight.
  Earlier [readiness notes](DATA_READINESS.md) describe a different starting state;
  do not repeat their missing-input list as a current inventory without checking.
- `experiments/plant-response-2026-11-23-expansion/` remains absent. Its historical
  419-row benchmark can be cited as a dated result but not claimed freshly rebuilt.
- The local binding pilot, its source snapshots and companion curation are present.
  Recovery of that entire pilot is unnecessary; use it directly after input checks.
- One legacy file, `notes/notebooks/findings.py`, is already tracked despite the
  current rule excluding all `notes/`. No notes paths were staged or altered in Git
  by this review. Record this as later maintainer housekeeping; do not let it absorb
  the research week or delete unique evidence.

## 3. Where the original five-phase roadmap stands

The original roadmap is the version at `655deb0` of
[`model-screening-status-2026-11-27.md`](../analysis/docs/model-screening-status-2026-11-27.md#roadmap-to-a-multi-model-screening-panel).
Later implementation is assessed against its actual acceptance conditions, not
just whether a script exists.

| Original phase | Current completion | What the 20-hour week should do |
| --- | --- | --- |
| 1. Define target/use | Partial: laboratory protocol exists; field scenario, exposure-based hazard thresholds and numerical loss costs remain unresolved | Freeze one clearly bounded laboratory analysis question. Retain exploratory bands and unresolved exposure thresholds; do not declare a field-ready protocol |
| 2. Independent panels | Partial: reviewed releases and support audits exist; current matched pair has one study; oral original lineage is unresolved | Spend bounded effort on primary sources, exact forms, measured weak responses and prospective group support. Record access/context failures. Do not promise a powered independent panel |
| 3. Multiple models per endpoint | Extensive exploratory implementation; some chemical-holdout signal; screening-role qualification incomplete | Reuse existing baselines and predictions. Audit support and tail errors before fitting anything else |
| 4. Validate agreement | Oral-only retrospective diagnostic exists; full matched evidence-first comparison, calibration and untouched study test do not | Present coverage, misses and shared evidence. Keep agreement a review diagnostic; prepare the missing-data/validation specification |
| 5. Verify shortlist | Exact joins and three held cards exist; no qualified multi-endpoint nomination | Finish the three source-linked dossiers and a documented held/review queue. A zero-nomination result is acceptable and scientifically informative |

The original model roadmap does not itself complete the protein-binding objective
or the semester presentation. Those receive explicit time below rather than
waiting for a validated screening model that may require new experiments.

## 4. Priorities and decisions

| Priority | Finding | Decision for this week |
| --- | --- | --- |
| P0 | The missing natural tested-low class prevents the intended biological distinction | Review actual measured low responses and occurrence evidence first. Never populate that class from missing literature or dietary use |
| P0 | Study lineage/context is the limiting validation input | Recover a small number of high-value original records; keep provider labels, mirrors, species, dose axes and exact forms separate |
| P0 | Lower mean model error can still yield false reassurance | Keep the latest hazard-tail/coverage diagnostic in every model summary. Do not select the Morgan model solely on pooled MAE |
| P0 | The original goals include binding and a final research deliverable | Finish two bounded binding case studies and the presentation this week |
| P1 | Existing reviewed natural and commercial groups have unequal measured support | Show per-endpoint denominators and raw data. Treat comparisons as descriptive unless actual context and independent support justify inference |
| P1 | Old entry points and readiness summaries can tell an obsolete story | Use a compact source-of-truth inventory and update only owning summaries needed by the final package |
| P2 | Flat imports, path portability, historic scripts and branch differences add maintenance cost | Preserve interfaces this week. Defer packaging refactors, broad branch integration and historical cleanup |

## 5. Seven-day schedule: exactly 20 hours

Each day's time is a ceiling. Source access delays do not extend the week.
Preserve the final four-hour delivery block by reducing optional acquisition or
analysis, not by dropping the presentation and reproducibility work.

| Day | Hours | Work, in order | Concrete output and exit decision |
| --- | ---: | --- | --- |
| 1 — Lock the question and reusable inputs | 2 | 0.5 h inventory/hashes; 0.75 h define assay, group and endpoint rules; 0.75 h build the exact-key membership/support skeleton from current releases | A run manifest, source map and scoped group table. Select the existing barnyardgrass–radish laboratory pair as the primary case; keep the broader K1998 comparison a separate historical stratum |
| 2 — Resolve plant/occurrence evidence | 4 | 0.75 h screen at most six source leads; 2.25 h inspect the best two accessible primary sources and cells; 1 h publish reviewed records/holds and check task/group support | Fully auditable records for the existing three assay compounds, with occurrence either source-backed or explicitly unresolved. Seek additional compatible weak responses within the time cap; no label quotas or silent protocol relaxation |
| 3 — Resolve decision-changing toxicity evidence | 3 | 1 h investigate the dual-high/observed-low source case and its tested form; 1 h candidate oral-source lineage; 1 h existing aquatic primary records, basis and reported ranges | A small exact-form, route/species/time-specific evidence ledger. For unavailable original reports, retain provider evidence and a precise access/request record. No wholesale reconstruction of 5,935 cells |
| 4 — Complete group/property and toxicity comparisons | 3 | 1 h descriptors and raw-point summaries; 1 h comparable oral values/bounds and bin tables; 1 h support audit plus reuse of F1/weights/OOB/model-tail results | Explicit denominators, a group feasibility matrix and interpretation-ready figures/tables. If an intended group is empty, display that outcome; do not fit an unsupported three-class model |
| 5 — Characterize known binding | 2 | 0.5 h verify existing complex/source identities; 1 h annotate mechanisms, protein constructs and key reported contacts; 0.5 h assemble parent/bound-form comparison | Two completed structural case studies. Map a few decisive residues only where source numbering is unambiguous; otherwise retain author-reported contacts with the mapping gap. No new affinity predictor or speculative docking |
| 6 — Integrate dossiers and prioritize next experiments | 2 | 1.25 h complete the three cards with separate plant, crop and toxicity evidence; 0.75 h produce the review/hold decision table and next-experiment specification | Three cards, exact unresolved requirements and a small diverse follow-up proposal containing active, weak-response and hazard-positive controls. Zero qualified nominations if required evidence is absent |
| 7 — Reproducible delivery and presentation | 4 | 1.5 h assemble 8–10 slides using the week's tables and existing figures; 1 h create the local dependency/reproduction package; 1 h run checks, inspect figures and rehearse; 0.5 h contingency/final limitations | A rendered presentation, readable summary, source-linked tables, manifest and commands. Every scientific claim traces to its cohort, context and source/run. Final local commit and a clean task-related working tree |
| **Total** | **20** | **A bounded evidence-and-delivery sprint** | **No validated safety or field-efficacy claim is required for a successful preliminary research week** |

### Day 1: definitions that must be written down

1. Keep the primary plant comparison at barnyardgrass versus radish normal-seedling
   germination, 15 days, nominal 250 mg/L, the reviewed Tween vehicle and matched
   species controls. A different assay is a separate task, not extra replicates.
2. Use the existing ≥40% weed response and ≤20% crop-response bands only as stated
   development descriptions. Retain signed stimulation, intermediates and bounds.
3. Record natural occurrence, activity evidence, commercial use/manufacture,
   identity review and source-review status independently. Exact-form duplicates
   are resolved explicitly; no salt/stereoisomer or parent/product merging.
4. Make rat acute oral LD50 the first comparable mammalian axis. Retain other
   species/routes, chronic endpoints and predicted values in separate strata.
5. State the error priorities: do not advance a crop-injury or required-hazard
   concern by compensating with another score; preserve unknowns and disagreement.
   Exposure-specific numerical safety thresholds remain unresolved.

### Days 2–3: acquisition that can change a decision

Start from the already accessible Angelini plant paper, the existing aquatic
monoterpene source and the held-card/source-review ledgers. Check primary natural
occurrence separately from the fact that a commercial standard was tested. Reuse
valid historical adoption records with their original policy rather than
re-reviewing all 80 decisions.

Prioritize one new source that adds a compatible weak/intermediate response and
new chemistry/study support. Before transcribing a whole paper, verify its
species, vehicle/control, endpoint, time, dose semantics and exact structure.
Check whether shared chemistry connects it to an existing joint split component.
A second paper on the same scaffold may add evidence without adding independent
holdout groups. Preserve fitted IC50/ED50 summaries separately from per-dose means.

For toxicity, start with the original-source links behind thymol/carvacrol and
one concerning agreement error. Reconcile exact test material, counterions,
route, observation window, sex and dose basis. Keep nominal versus measured
Daphnia exposure separate. Additional chronic, sensitization or mutagenicity
findings are endpoint-specific liabilities, not substitutions for these tasks.

Stop chasing any inaccessible source after about 20 minutes of unsuccessful
access work; record the DOI/record ID, missing cell or methods question and next
legitimate access route. Existing unit conflicts, including the rice-phenolic
mM/ppm conflict, remain held. Do not infer a solution from another paper's units.
Author or library replies are outside the critical path; prepare a precise
request if useful, without assuming it will resolve during the week.

### Day 4: analysis rules

- Reuse MW, calculated logP, TPSA, donors/acceptors, rotatable bonds and
  halogen-related features. For small groups, emphasize raw compound values,
  medians/ranges and per-feature missingness. Do not manufacture precision from
  one or two independent examples or run a broad feature-significance fishing pass.
- Use separate panels for assay-specific response, broad biological membership
  and commercial comparator chemistry. Do not pool unlike endpoints into one
  three-class target or claim the comparator was tested in the same plant assay.
- Preserve exact oral values and censored bounds separately. Show provider ranges,
  unresolved source overlap, evidence coverage and the exact compound denominator
  behind each bin proportion. Keep the 1,080/3,400 mg/kg historical boundaries fixed.
- Reuse the existing common-case model comparisons and baselines. Report macro-F1
  and class recall/precision for actual classification targets, MAE in declared
  units for regressors, and coverage beside abstention metrics. Distinguish
  dedicated classifiers from classes obtained by binning a regression output.
- Explain standardized logistic weights as associations. Show forest OOB
  permutation importance with its target and repeat variability. The existing
  OOB repeat SD is stability, **not a feature-level significance p-value**.
- No fresh model training is scheduled in the default 20-hour plan. If new data
  unexpectedly satisfy the declared split/metric contracts, a bounded rerun of an
  existing workflow can replace part of this three-hour block; it cannot displace
  source verification, binding or final delivery.

### Day 5: binding case-study checklist

For **tentoxin/1KMH**, retain the exact parent/deposited key match, spinach ATPase
alpha/beta constructs and alpha/beta-interface evidence. Report 3.4 Å resolution
and the released-data limitation. A complex-preparation concentration is not Kd.

For **cornexistin/8CI0**, retain parent cornexistin separately from bound diacid
UP0; explain the source-reported hydrolysis relationship and its stereochemical
limits. Keep maize transketolase distinct from the E. coli expression host and
from any proposed weed ortholog. The thiamine-related 8EL cofactor is not the
inhibitor. Keep the reported enzyme IC50 distinct from binding affinity.

Each case must identify the primary citation, bound form, protein/organism,
construct/accession, mechanism evidence, contact provenance and remaining gap.
Do not promise density validation where data are unavailable, automated distance
claims without coordinates, complete residue mapping, or weed selectivity.

### Day 6: dossier and experimental-follow-up checklist

Complete the existing **thymol, carvacrol and 1,8-cineole** dossiers. Treat them as
informative active/weak-response/liability cases rather than presumed safer leads.
Each card must display exact form, occurrence status, weed/crop measured response
and uncertainty, dose/time/control, oral records/ranges/qualifiers, aquatic basis,
other observed liabilities, model versions/linked evidence, applicability limits,
and the specific source or experiment needed to resolve every required unknown.

If no compound passes all declared evidence requirements, say so. Separately
propose a small next assay set with active, weak-response and hazard-positive
comparators. Specify authenticated material, matched weed/crop controls, a dose
series bracketing intermediate effects, independent replicate dishes/runs and
exposure verification where needed. Do not claim that the proposal has been run,
funded, powered or approved by a laboratory.

### Reuse map: avoid building a second workflow

| Work block | Existing implementation to use | Constraint |
| --- | --- | --- |
| Membership and descriptive comparison | `analysis/reviewed_progress.py`, `analysis/structure.py`; current adoption/group tables | Keep K1998 and the new germination task separate. Reuse adopted decisions; any new experimental membership is a separate version |
| Plant discovery, review and support | `analysis/plant_literature.py`, `plant_literature_review.py`, `plant_evidence_release.py`, `plant_selectivity.py`, `plant_task_inventory.py`, `plant_splits.py` | All names after the first are also under `analysis/`. Use explicit source-cell reviews and a fresh release; stop before fitting if support fails |
| Oral and aquatic source review | `analysis/screening_oral_evidence.py`, `oral_lineage_audit.py`, existing aquatic review resources | Keep exact values, bounds and lineage holds; the current source-review queue is not a new test cohort |
| Model interpretation | Saved `oral-fingerprint-v2`, `oral-agreement-v2`, accepted model/research-followup metrics, weights and OOB tables | No new training is needed to show the existing conclusions; preserve which target and folds each diagnostic used |
| Binding | `analysis/binding_catalog.py` and `experiments/binding-pilot-2026-11-12/records.json`, `sources/`, `curation-v1/` | Reuse the present pilot and contacts, preserving exact parent/bound forms and null affinities |
| Integrated dossiers | `analysis/screening_panel.py`, `screening_cards.py` and current held-card resources | Extend with explicit reviewed evidence only; do not treat an empty field as a passed endpoint |
| Presentation | Existing reviewed-group figures, binding form figure, `analysis/presentation.py` helpers and the notebook where appropriate | The default notebook is not the complete final story. Assemble a focused presentation; do not rewrite the whole app |

## 6. Concrete final package

Use a fresh ignored root such as `analysis/outputs/goal-week-STARTDATE-v1/`.
Keep existing scientific releases immutable. Reuse existing formats and readers;
add only the thin integration needed for the following outputs.

| Product | Required content |
| --- | --- |
| Run/source index and `manifest.json` | Exact inputs, source/run versions, code commit/locks, source access and input/product hashes; identify any unreproducible historical result being quoted |
| `group_membership.csv` and a task support table | Full structure key, independent occurrence/manufacture/use fields, assay-specific response group, policy/context, reviewer status and every exclusion/unknown |
| Existing-format plant measurements and decision/audit tables | Native values/qualifiers, signed response, control, dose axis, time, species/cultivar, source cell, replicate information, exact form and lineage |
| `toxicity_evidence.csv` and scoped bin/coverage tables | Measured/provider/predicted distinctions, exact versus bound, organism/route/time/formulation/basis, source range, duplicate state and per-group denominators |
| `descriptor_summary.csv` and a model-summary table | Raw/summarized properties; the appropriate baselines, F1/recall/precision/MAE/coverage; weights and OOB interpretation without overstated significance |
| Existing-format `interactions.csv`, protein entities/sequences and contact curation | Exact parent/bound identities, source/protein/construct metadata, reported mechanism/contacts, quantities separated by endpoint and explicit limits |
| `candidate_cards.json` and a review/hold decision table | Evidence-backed review, prediction-only hypothesis or held status; separate endpoint liabilities and missingness; no forced nominations |
| Figures | Group/coverage counts, properties, scoped plant response, oral values/bins and parent/bound binding comparison; source/run references on each |
| Rendered presentation and `results_summary.md` | 8–10 slides plus speaker notes or summary, current claims and source map; final limitations and next experiments are visible |
| Reproduction README | Exact commands from repository root, input mapping, offline/network boundaries, tested environments and the smallest dependency set needed to inspect/reproduce the reported results |

Presentation sequence: (1) question and scope, (2) evidence/groups and missingness,
(3) natural active versus tested-low examples, (4) descriptor differences,
(5) comparable toxicity/bins and other liabilities, (6) model error/coverage
tradeoffs, (7–8) the two binding cases, (9) dossier decisions and unresolved
requirements, (10) conclusions and next experiment. Combine slides if eight is
more readable. Reuse existing evidence figures where current and correctly scoped.

A package that cannot redistribute a source paper should include its citation,
retrieval/hash metadata and lawful access instructions rather than silently
embedding an unrestricted copy. Do not copy credentials or private notes into the
handoff. Verify a local package copy without extracting over the source checkout;
an off-device backup or publication is a separate action.

## 7. Acceptance gates and failure paths

| Gate | Required evidence | If it fails this week |
| --- | --- | --- |
| Exact-form biological membership | Source-backed occurrence and assay-specific measured response or explicit unknown | Keep the row unknown/held; retain it in coverage/support counts |
| Three-group comparison | Nonempty scoped groups and honest assay/context/comparator definitions | Deliver the support matrix and only supported descriptive contrasts; report the empty group. Do not substitute unknowns or mix assays to fill a class |
| Comparable toxicity | Matching endpoint, organism, route, duration and tested-form/dose semantics; bounds and study overlap retained | Present source-specific values/coverage; withhold a pooled potency or safer-than-herbicide conclusion |
| Plant model eligibility | Actual declared chemical/study/joint assignments with required development/outer-group and response support; appropriate baseline improvement | Keep model training/scoring blocked. Do not lower the five-fold contract or weaken the question to obtain a score |
| Independent oral study test | Adjudicated original reports and overlap, not eight provider labels; whole-study and chemical protection | Retain chemical-holdout diagnostics and an explicit unsupported study-test status |
| Agreement qualification | Qualified endpoint models, frozen development rule, applicability/calibration support and one untouched evaluation | Present the retrospective diagnostic only. All current agreement-selected cases remain research review cases |
| Binding characterization | Matched complex/ligand/protein/source records, quantities and form differences preserved | Deliver the supported structural facts and explicit unresolved mapping/affinity fields; do not invent an affinity or mechanism |
| Final delivery | Every displayed number traces to a table/source/run; figures inspected; relevant checks pass; package commands/inputs documented | Reduce optional acquisition or styling. Preserve the presentation, core evidence tables and limitations |

A source search that finds no compatible independent data is not successful model
validation, but it is a useful deliverable when its search boundary, held sources
and exact missing requirements are recorded. Do not change the question after
inspecting outcomes and relabel the same data an untouched test.

## 8. Scope cuts, contingency and work after the week

**Do not schedule this week:** another broad catalog rebuild, extra neural/LLM/
protein-language-model or docking predictors, generic chronic-safety modeling,
all-endpoint retraining, a full public-data bootstrap, repository repackaging,
large branch merges, source-archive cleanup or field efficacy claims. These consume
capacity without resolving the immediate biological support and lineage gaps.

If source review overruns, cut work in this order: new source count; optional
residue mappings; extra figures/model diagnostics; presentation styling. Preserve
existing three dossiers, two bounded binding records, group/support and toxicity
summaries, the manifest and a readable presentation. The minimum successful week
can report no new admitted compound and no qualified nomination.

After the week, resume the original roadmap in dependency order:

1. Recover or experimentally generate same-protocol weed/crop dose series spanning
   weak, intermediate and strong effects across genuinely independent studies and
   joint chemistry groups. Set sample targets from desired precision and error
   costs; raw observation counts alone are insufficient.
2. Adjudicate original oral and relevant aquatic sources, test forms, measured/
   nominal exposure, censoring and repeated reporting. Establish an independent
   natural-chemistry test and close exposure-specific hazard requirements.
3. Only then compare fixed contextual descriptor, fingerprint and nonlinear models
   on common cases with protected development and untouched tests; include simple
   baselines, per-task uncertainty and applicability/calibration support.
4. Freeze and test single-model, agreement and evidence-first rules at equal budgets,
   reporting missed crop injury/hazards, strong weed-response recall and coverage.
   Do not count related models or source mirrors as independent votes.
5. Experimentally confirm a diverse, source-backed candidate set in the intended
   weed/crop use and relevant non-target settings. Preserve the original benchmark
   while adding any new measurements to a separately versioned training release.
6. Expand binding characterization through verified residue/sequence and ortholog
   mappings, original occurrence and genuine affinity measurements as available.
   Predictive binding integration requires a separate adequately supported design.

Those tasks require access, independent data and potentially laboratory resources;
they are not compressed into a fictional second week. The useful week-one finish
is a clearer, reproducible scientific result and a specific evidence/experiment
plan, with both original research tracks and known binding represented.
