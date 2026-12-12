# Model and repository review, 10 December 2026

**Model 1’s development scores reproduce. The expanded oral evidence needs a tested-form correction.** Two observations of a manufacturing product supply an entire new compound target. Five more observations name a different chemical form from the one stored. The issue affects source interpretation even when an older frozen target takes precedence.

Reviewed commit `8e07b7a` on `main`. Counts below use the local frozen bundles unless identified as tracked examples. “Verified” describes the particular check in each row. Source-record review concentrated on the current model claims and on discrepancies between inputs and outputs.

| Step | Progress | Evidence |
| --- | --- | --- |
| 1. Model 1 | Cohort, feature, split and score checks complete | Current ChEMBL successor, cumulative comparison and PyCaret export |
| 2. Toxicity models | Numeric, membership and provenance checks complete. Oral tested-form issue open | Six mammalian regressions, nominal/measured aquatic inventory and archived endpoint profiles |
| 3. Scientific documentation | Current guides reconciled with the dated artifacts | Classifier benchmark, embedding guide, toxicity expansion, findings and result indexes |
| 4. Supporting repository | All tracked paths inventoried and checked by file type. Component checks below | 527 tracked files, maintained test suites, offline examples, historical release register and source exports |

## 1. Model 1

The v5 label table has 262 positives and 634 commercial comparators. All 896 canonical SMILES regenerate their stored full InChIKeys. Label rows have unique keys and their evidence IDs resolve into the 6,670-row evidence ledger. The 46 previously accepted claims awaiting a structure sit in the source-specific unresolved tables (7 Sukhoverkov, 22 Duke, 17 PPIS). The ChEMBL successor contributed zero new unresolved claims.

**The label measures membership under a precedence rule.** Five positively labeled structures also have C1 or N1 commercial evidence. Original-study lineage IDs are empty for 634 commercial comparators and 190 positives. Secondary catalog identifiers are available separately and can recur on both sides of a development split. The held-out comparisons support discrimination in the curated collections. Field activity, mechanism and performance in an independent collection require separate evidence. [Classification and source history](../analysis/docs/model1-data-expansion-progress.md)

| Coverage or decision | Result | Interpretation |
| --- | ---: | --- |
| Current supported positives | 261 / 262 (99.6%) | One accepted positive abstains before fitting |
| Current supported commercial comparators | 473 / 634 (74.6%) | 161 accepted comparators abstain before fitting |
| Original frozen evaluation panel | 135 / 137 scored | 77 positives and 58 comparators scored, two comparators abstained |
| Fixed combined logistic screening rule | 20 omissions / 74 screen negatives | 27.0% observed false omissions, 36.8% descriptive upper bound |
| Highest observed combined XGBoost macro F1 | 0.954453 | Two missed positives and four false positives at 0.5 |
| Formula linear SVM macro F1 | 0.954227 | One missed positive and five false positives at 0.5 |

Regenerated all 734 rows of the 2,086-column feature matrix, including missing values. Checked the five exported outer splits and all 15 inner splits for shared protected groups. Matched every saved prediction to the label and fold by full key. Independently recomputed macro F1, AUROC, Brier score and confusion counts for 30 conditions (4,050 predictions). Recounted the fixed logistic rule from the separate cumulative-comparison table. The formula and XGBoost results reuse the same 135 cases, and the formula follow-up was run after seeing earlier results. Neither the six errors nor their small F1 difference justifies declaring a winner for new chemistry. The raw logistic candidate remains the recorded development fit. [Benchmark and selection procedure](../analysis/docs/pycaret-model1.md)

## 2. Toxicity

### Oral source finding

To reproduce the trace, filter `pubchem-v1/observations.csv` on the CIDs below in `context_json`, read `original_value`, and compare it with the cached CID title and SMILES. Join on source and source locator in `mammalian-final-v1/observations.csv`, then on endpoint and full key in `mammalian-final-models-v1/expanded_cohorts.csv`. These directories sit under `experiments/data_acquisition/toxicity-expansion-2026-12-09/`. The importer gets the structure from the enclosing CID and gets the dose from the annotation. A complete numeric parse can therefore attach the wrong tested form. [Importer](../analysis/toxicity_expansion_sources.py)

| PubChem CID | Source annotation names | Assigned structure | Final oral consequence |
| ---: | --- | --- | --- |
| 15531 | Bromoxynil octanoate | Bromoxynil | One mismatched observation retained. Historical target takes precedence |
| 15939 | Paraquat dichloride | Paraquat dication | One mismatched observation retained. Historical target takes precedence |
| 51556 | Fomesafen-sodium | Fomesafen | Two mismatched observations retained. Historical target takes precedence |
| 8594 | Naptalam-sodium | Naptalam | One mismatched observation retained. Historical target takes precedence |
| 6125184 | Diflufenzopyr manufacturing use product | Diflufenzopyr | Both observations, 3,300 and 4,800 mg/kg, are used for a new target of 3.599878 log10(mg/kg). Product composition is unresolved |

The first four keys retained their original target values through the expansion. This check establishes precedence in the expansion and leaves the upstream basis of each historical label a separate question. For CID 6125184, both source rows describe the product and the new target has no other contributing source. For a successor release, preserve those observations with their named forms, resolve the formulation or hold it from exact-form training, and record the changed training support and scores. The saved December 9 score and count remain attributable to their published inputs. In a temporary sensitivity replay, the target was eligible for training in four of the five original folds. Removing it raised expanded-forest MAE from **0.61390 to 0.61537** log10(mg/kg) on the same 4,234 held-out structures. The frozen-cohort forest MAE was **0.6336**. This checks the effect of that one training target.

**Experimental status is a separate issue.** Of 22,822 retained mammalian observations, 6,152 ToxValDB rows carry provider status `undetermined` (6,088 ChemIDplus and 64 EFSA). Among newly added endpoint–compound targets, 1,557 oral, 42 dermal and two inhalation targets have only such rows in the final retained evidence. This inclusion follows the documented expansion policy. Report them as provider records of uncertain experimental status wherever the cohort is summarized as experimental. [Source policy and results](../analysis/docs/toxicity-expansion-progress.md)

### Reconciliation and limits

- Recomputed each aggregate target in the final input cohorts from distinct positive exact values in native units. Checked 22,822 mammalian observations and 882 aquatic observations. Reconstructed 13,750 mammalian and 769 aquatic input aggregates. These counts describe the expansion inputs before frozen targets take precedence.
- Verified all 5,790 original mammalian targets against the expanded evaluation cohort. All 12,146 distinct modeled/inventoried structure keys regenerate from their saved SMILES. Descriptor and target values are finite. A matching key verifies the stored representation, while the source trace above checks what material was tested.
- Reconstructed mammalian training and test membership for each scenario and fold. Train/test sizes match the saved support, with disjoint exact keys, connectivity and scaffolds. Reconstructed aquatic training support and checked the same chemical protections plus disjoint saved study IDs against both the internal test and reserved external study. Unresolved original-study lineage limits any generalization claim.
- Recomputed MAE, RMSE and mean signed error from 23,160 mammalian and 400 aquatic predictions. All 24 mammalian and 16 aquatic metric rows agree. The expanded oral forest improves from 0.6336 to 0.6139 on the original 4,234 structures. Dermal MAE worsens from 0.6406 to 0.6610. Rat and rabbit developmental forest results should be read alongside their training-median baselines.
- Nominal Daphnia forest MAE improves from 2.5062 to 0.9547 on the 45 internal series and worsens from 1.1140 to 2.0042 on five observations from one external study, in log10(mg/L). The December 9 internal baseline reserves external chemistry in every fold. Measured concentrations have insufficient original fold support. Unknown-basis observations stay outside evaluation.
- Recomputed all 36 fitted profiles in the older additional-endpoint archive. The 21 binary profile rows reproduce AUROC and macro F1, and the 15 numeric rows reproduce MAE. These are endpoint-specific development results. The registry’s AR-agonist task has insufficient grouped support for a score. [Model status](../analysis/docs/model-screening-status-2026-11-27.md)

## 3. Repository coverage

| Area | Checks and findings |
| --- | --- |
| Tracked data and software | Read all 527 tracked files at the baseline. Parsed 336 Python files, 65 JSON files, four YAML files, three TOML project files, three lockfiles and the XML source. Checked record widths in 27 CSV files and one TSV. Inspected component ownership, package inputs, Git attributes and ignore boundaries. |
| Retrieval and normalization | Ran the pipeline suite against the locked environment. Its fixtures exercise identity, caching, EPA/PubChem/ChEMBL normalization, unit conversion, provenance and comparisons. The real PubChem finding shows the additional tested-material check needed by downstream ingestion. |
| Plant, screening and binding | Replayed the tracked example from its manifest. Pulegone contributes 16 fitted potencies across 18 slots, two missing and zero dose-response rows. The synthetic example produces three cards, one selected for review, two held and zero qualified. The strict eugenol task inventory is empty. The binding pilot contains two interaction rows and retains protein entities separately. These results support the limited claims in the December 2 report. |
| Ensembles and historical analyses | Replayed the four within-task comparisons from their saved component scores. The metric CSV matches the tracked table byte for byte. Rehashed the December 2 file register. Of 1,642 distinct path/digest pairs, 1,635 match, five paths are absent as registered, and two code files differ from the registered bytes. Exact historical replay needs path recovery or the recorded code revision. |
| References, prototype and source tables | The four herbicide exports have 52, 13, 13 and 19 records after the first row for HRACdb, Final_TargetIDs, Weed_TargetIDs and SpeciesToTarget respectively. Their guides disclose repeated headers and provenance limits. The archived prototype CLI loads in help mode. The literature transcription serves as a source reference. |
| Documentation and navigation | Checked relative document destinations and repaired 18 links to five renamed Model 1 checkpoint headings. Clarified the earlier PCA/UMAP cohort and the date of the workflow index. The December 2 index covers 162 of the 187 current non-test Python modules. Reviewed model claims in the local semester deck against the benchmark tables. Its oral coverage and experimental-value language inherit the source qualifications above. |
| Static checks | Pipeline Ruff passes. Analysis Ruff reports two import-order findings in the tracked exploratory script `analysis/_probe_nice.py`. These do not enter the model workflows. |

The December 2 register has two current-code digest differences in `analysis/data_sprint.py` and `analysis/allelochemical_labels.py`. Its five absent paths are three historical resource CSVs (Annona, limonene and natural rescreen), `public_toxicity.py` and `evidence_release.py` at the registered root. Similar filenames elsewhere require an explicit mapping and digest match. [File register](data/files.csv) · [Access and dependency policy](data/README.md)

## 4. Verification record

The December 9 audit checked 521 input and 112 product digest declarations across 24 local manifests. All matched at review time. Those manifests cover the ChEMBL successor and comparisons, PyCaret bundles, eight toxicity source releases and four final toxicity evidence/model releases. The core verification used frozen local data, existing locked environments and temporary outputs.

| Command or check | Result |
| --- | --- |
| `uv run --project pipeline --locked --offline pytest pipeline/tests -q` | 1,078 passed |
| `uv run --project analysis --locked --offline pytest analysis/tests -q` | 757 passed |
| Separate local Git clone with only tracked inputs and the existing dependency environments | 1,078 pipeline tests and 757 analysis tests passed |
| PyCaret feature, model and formula replay from the saved feature export | All three prediction CSVs reproduced byte for byte |
| December 9 mammalian and Daphnia evaluation replay from saved cohorts | Predictions, support, inventories and metrics matched with a floating-point tolerance of 1e-12 |
| `python -m pytest analysis/pycaret_benchmark -q` with the isolated Python 3.11 worktree environment | 8 passed, 16 warnings |
| `python3 analysis/bundle_access.py docs/data/example/manifest.json` and `python3 analysis/cleanup_example.py docs/data/example` | Manifest verified and row/card counts reproduced |
| `analysis/within_task_ensemble.py docs/data/ensemble-comparisons.json NEW_OUTPUT` with the analysis interpreter | All four comparisons reproduced |

The review checked release consistency, selected source records, scientific claims and component behavior. Independent biological qualification, a fresh acquisition of every provider record and a line-by-line adjudication of every historical observation remain outside the evidence established here.
