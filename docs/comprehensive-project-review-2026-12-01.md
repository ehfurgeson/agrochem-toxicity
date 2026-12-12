# Comprehensive project review against the research goals

**Review date:** 1 December 2026

**Repository:** `agrochem-toxicity`

**Reviewed branch:** `feat/plant-response-expansion`

**Scientific/code checkpoint:** `4dad2b3928951a666390b256e5410928147b0416`

**Audience:** research supervisor, scientific reviewer, and a collaborator taking over the analysis

The project studies chemical properties, plant responses, toxicity and known protein interactions to support discovery of safer natural herbicides. It currently supports a reproducible preliminary research package and several useful exploratory models. It has not validated a system that identifies a naturally occurring compound with useful weed suppression, acceptable crop injury and acceptable exposure-specific non-target effects.

This review covers the maintained repository, the current local scientific releases, their source-to-model relationships, model designs and results, and the evidence required for the next stage. Dataset sizes describe particular releases, not disjoint additions to a master dataset. Counts of observations, compounds, references, studies and independent validation groups are kept separate. Historical results whose original bundles are absent are identified explicitly.

## Contents

1. [Goals and the meaning of success](#1-goals-and-the-meaning-of-success)
2. [Repository summary and ownership](#2-repository-summary-and-ownership)
3. [Evidence definitions and scientific contracts](#3-evidence-definitions-and-scientific-contracts)
4. [Source inventory and current data](#4-source-inventory-and-current-data)
5. [Data to model relationships](#5-data-to-model-relationships)
6. [Comparative chemistry and structural classification](#6-comparative-chemistry-and-structural-classification)
7. [Plant response models](#7-plant-response-models)
8. [Rat oral toxicity models](#8-rat-oral-toxicity-models)
9. [Aquatic and additional hazard models](#9-aquatic-and-additional-hazard-models)
10. [Known protein interactions](#10-known-protein-interactions)
11. [Integrated screens, dossiers and ensemble assessment](#11-integrated-screens-dossiers-and-ensemble-assessment)
12. [Validation, uncertainty and known failure modes](#12-validation-uncertainty-and-known-failure-modes)
13. [Reproducibility and verification](#13-reproducibility-and-verification)
14. [Assessment against the goals and next work](#14-assessment-against-the-goals-and-next-work)
15. [Questions for scientific review](#15-questions-for-scientific-review)
16. [Canonical release and source register](#16-canonical-release-and-source-register)

## 1. Goals and the meaning of success

### 1.1 Research objectives

The original research compass has two main scientific objectives: compare toxicity profiles and differentiating properties of natural products and commercial herbicides, and characterize known natural-product–protein interactions. The intended application is discovery of safer bioherbicides. Computational methods support that application; the project does not need to use every possible model family to meet its research objectives.

| Goal | What a defensible result requires | Current position |
| --- | --- | --- |
| Compare natural compounds and commercial herbicides | Exact chemical identities, explicit selection rules, independent occurrence/use/manufacture fields, comparable endpoints and denominators | Descriptive comparisons exist; cohorts are purposive and toxicity support is unequal |
| Distinguish natural herbicidal, natural tested-low and commercial-herbicide examples | Measured response within an explicit species, endpoint, dose, time and control context | Historical natural tested-low group is empty; one weak-response example exists in the separate matched laboratory task |
| Identify differentiating properties | Raw descriptor values, group support/missingness, descriptive effect summaries and correctly interpreted model coefficients | Implemented for selected and reviewed cohorts; causal or general biological feature claims remain unsupported |
| Track 1: begin with toxicological data and identify natural compounds | Measured toxicity separated from predictions, exact-form occurrence links, LD50 values/bounds and fixed bins | Large provider-reported oral cohorts and catalog overlays exist; independent original-study lineage remains unresolved |
| Track 2: characterize literature-backed natural herbicidal compounds | Source-linked assay context, native measurements, contradictory/weak responses, crop evidence and non-target liabilities | Several reviewed releases and three completed held dossiers exist; no qualified nomination |
| Characterize known binding | Correct parent/bound ligand, experimental complex, protein source/construct, primary citation and quantity type | Two bounded structural case studies exist; no trained affinity or selectivity model |
| Deliver analyzed data, workflows and a semester presentation | Source-linked tables, figures, manifests, reproduction commands and visible limitations | The 30 November preliminary package is complete and locally verified |

Natural occurrence, commercial manufacture, herbicide use and observed plant response are different attributes. A natural compound can be commercially synthesized. A commercial herbicide can also occur naturally. The same compound can show strong response, weak response or stimulation under different assay conditions. The intended biological groups therefore cannot be represented faithfully by one universal three-class label assigned to every structure.

### 1.2 Immediate laboratory question

The current development protocol asks about **barnyardgrass versus radish normal-seedling germination**, at **15 days and nominal 250 mg/L**, with single pure compounds in **Tween 20 at 100 mg/L**, matched species vehicle controls, filter paper and the reviewed alternating-temperature context. The descriptive bands are at least 40% weed inhibition and at most 20% crop inhibition.

Rat acute oral LD50 and 48-hour *Daphnia magna* immobilization EC50 are separate required hazard axes in this draft protocol. Their numerical exposure-based acceptance thresholds are unresolved. The 250 mg/L laboratory condition is not a field application recommendation. Neither the bands nor the source data constitute an untouched prospective evaluation.

The [versioned protocol](../analysis/resources/screening_barnyardgrass_radish_v1.json), [screening contract](../analysis/docs/screening-panel.md) and [one-week roadmap](one-week-goal-roadmap-2026-11-28.md) define this scope.

### 1.3 Preliminary completion versus discovery validation

The bounded research deliverable can succeed while reporting that a group is empty, a model is unsupported or every candidate remains held. The completed package does that. The longer-term discovery claim requires independent evidence that the full decision process identifies useful, acceptably selective compounds under a declared use and exposure scenario. That claim remains open.

My qualitative assessment is **C+ for exploratory research triage** and **D+ for the current model collection's readiness to nominate a safer natural herbicide**. These grades assess scientific readiness, not software effort or a percentage probability of success. The model and ensemble sections explain the criteria and evidence.

## 2. Repository summary and ownership

### 2.1 What is tracked

At the reviewed checkpoint there are **358 tracked files and 242 tracked Python files**. The pipeline contains 67 Python files, including 33 `test_*.py` modules; analysis contains 173 Python files, including 74 `test_*.py` modules. These module counts exclude separately named fixtures and `conftest.py` files. Counts are a code inventory, not a measure of scientific validation.

| Location | Responsibility | Important boundary |
| --- | --- | --- |
| `pipeline/src/agrotox/` | Reusable retrieval, identity reconciliation, storage, parsing, normalization, endpoint matching, typed provenance and ECOTOX processing | Source transport and scientific eligibility are separate operations |
| `pipeline/examples/` | Explicit acquisition/inspection examples and shared endpoint/context policies | There is no single installed project-wide CLI; policy files here are research contracts |
| `analysis/` | Chemistry, reviewed releases, models, support audits, source reviews, screens, figures and presentation helpers | Flat sibling imports and hashed source paths depend on the existing layout |
| `analysis/resources/` | Versioned protocols, source-cell transcriptions, review ledgers, search profiles and policies | A resource can encode an AI proposal or held evidence; tracked status does not imply human adoption |
| `analysis/tests/` and `pipeline/tests/` | Offline regression and scientific-contract tests | Synthetic fixtures cannot be cited as measurements |
| `docs/` and `analysis/docs/` | Architecture, data conventions, workflow contracts and dated scientific checkpoints | Dated reports can retain superseded results; use their explicit current-release pointers |
| `herbicide_target_tables/` | Four preserved source spreadsheet exports | Repeated headings, placeholders and uncertain version history require positional/source review |
| Root allelopathy Markdown | Preserved converted literature reference | Candidate-discovery material, not a validated activity table |
| `experiments/`, `data_imports/`, `analysis/data/`, `analysis/outputs/` | Local source snapshots, imported data, frozen research runs and derived outputs | Mostly ignored; a clone does not contain the real-data research environment |
| `notes/` | Local research compass, preparation history and notebooks | Not the public reproducibility interface; one legacy notebook is already tracked |
| `prototype/` | Historical standalone retrieval implementation | Historical context; maintained workflows supersede it |

Two locked Python environments are maintained separately. `pipeline` provides the `agrotox` package; `analysis` depends on the sibling package through a repository-relative editable path. Python 3.12 or newer and `uv` are required by the maintained setup. Scientific dependencies include Requests, Polars, NumPy, scikit-learn, RDKit, Altair and vl-convert; marimo supports interactive exploration. Lockfiles, rather than the broad version ranges in `pyproject.toml`, identify the tested environment.

### 2.2 Workflow ownership

| Workflow | Main maintained modules |
| --- | --- |
| Cached evidence and presentation | `rebuild.py`, `build_traits.py`, `endpoint_analysis.py`, `endpoint_coverage.py`, `distributions.py`, `compare.py`, `presentation.py`, `professor_notebook.py` |
| Chemical features and selection diagnostics | `formula.py`, `structure.py`, `screen.py`, `structure_models.py`, `stress.py`, `ablations.py`, `professor_followup.py` |
| Human adoption and biological-group synthesis | `review_adoption.py`, `activity_preflight.py`, `reviewed_progress.py`, `verification_release.py` |
| Source-first oral evidence and models | `collect_evidence_sources.py`, `evidence_release.py`, `evidence_models.py`, `evidence_comparison.py`, `evidence_oob.py` |
| Broad data acquisition and overlays | `collect_data_sprint.py`, `sprint_natural.py`, `sprint_toxval.py`, `sprint_npass_context.py`, `sprint_plant_inventory.py`, `sprint_catalog_cross.py` |
| Accepted experimental scenarios | `accepted_sprint.py`, `accepted_plant.py`, `accepted_plant_models.py`, `accepted_toxicity_models.py`, `accepted_uncertainty.py`, `accepted_screen.py`, `research_followup.py` |
| Plant literature and reviewed measurements | `plant_literature.py`, `literature_sources.py`, `literature_jats.py`, `plant_literature_review.py`, `plant_primary_tables.py`, `plant_evidence_release.py` and paper-specific adapters |
| Plant modeling and eligibility | `plant_assay_regression.py`, `plant_evidence_experiments.py`, `plant_task_inventory.py`, `plant_splits.py`, `plant_benchmark.py`, `plant_response_benchmarks.py`, `plant_abstention.py`, `plant_selectivity.py` |
| Aquatic and source reconciliation | `daphnia_transfer.py`, `daphnia_natural_probe.py`, `daphnia_citation_audit.py`, `ecotox_comparison.py`, `context_overlay.py`, `expansion_toxicity.py` |
| Current screening and oral diagnostics | `screening_protocol.py`, `screening_panel.py`, `screening_cards.py`, `screening_oral_evidence.py`, `oral_fingerprint_regression.py`, `oral_agreement.py`, `oral_lineage_audit.py` |
| Binding and final synthesis | `binding_catalog.py`, `goal_week.py`, `goal_week_presentation.py` |

Some imported catalog and additional-endpoint runs originated in a sibling/import-coverage workstream. Their local frozen outputs are available, but their existence does not mean every original generator is maintained on this branch. Their manifests, saved code and reconstruction records must be consulted separately. In particular, a large catalog report is not a newly integrated or independently validated model workflow.

### 2.3 Repository strengths and maintenance limits

The strongest engineering features are explicit identity/eligibility rules, preserved native observations, versioned releases, fold-local preprocessing, failure statuses for unsupported tasks, and hashes binding sources and outputs. The test suites exercise these contracts extensively.

The main maintenance limits are the flat analysis layout, several historical manifest formats, absolute paths in frozen provenance, ignored real inputs, local preparation scripts, and historical code drift. A general package refactor or source-archive cleanup would create additional compatibility work without supplying missing biological evidence. No such refactor is required to interpret the current results.

Further detail: [architecture](architecture.md), [data guide](data.md), [pipeline quickstart](../pipeline/README.md), [analysis quickstart](../analysis/README.md), [checkout delta](PRIVATE_REPO_DELTA.md).

## 3. Evidence definitions and scientific contracts

### 3.1 Evidence types

| Evidence type | Meaning | Does not establish |
| --- | --- | --- |
| Preserved provider record | The database/workbook reports the retained value and metadata | Original experiment authenticity, comparability or independence |
| Primary-source measurement | A located source cell and methods support a measured result in its context | Universal activity, independence from every provider mirror or field efficacy |
| Derived response | A declared calculation from measured means, such as treatment/control inhibition | A new independent experiment or an uncertainty interval absent from the source |
| Human-adopted decision | An explicit recorded human declaration adopts a bounded label/policy | Universal biological truth or approval of unrelated identities/endpoints |
| AI experimental review | A separately versioned transcription, source interpretation or proposal | Independent human signoff |
| Catalog/occurrence link | A structure is linked to a catalog, organism or reference | Verified natural isolation, biosynthesis or manufacture of the tested lot |
| Predicted value | A model estimates a declared target | A measured LD50, actual weed efficacy or safety |
| Experimental complex | A deposited structure supports a particular ligand/protein complex | Kd/Ki, weed selectivity or interchangeability of parent and bound products |

Unknown outcomes stay unknown. A missing paper, absent assay, source blank, omitted treatment, lack of significance or dietary use does not create an inactive or low-hazard label.

### 3.2 Chemical identity

Full InChIKeys and independently recomputed structure keys support exact-form joins. Connectivity-only matches are separate review leads. Canonicalization does not authorize stripping salts, merging stereoisomers, replacing an unspecified form with a defined stereoisomer, changing protonation, or assigning a parent compound's measurement to a hydrolysis product.

Multicomponent or unsupported structures can remain valid source records while being ineligible for a particular structural model. Provider/computed-key conflicts are held. The unresolved Li 7b source identity remains a concrete example: matching an activity band or formula cannot resolve a conflicting source drawing.

### 3.3 Response and dose semantics

For compatible exact plant treatment/control means, the common normalization is:

```text
inhibition (%) = 100 × (1 − treatment mean / matched control mean)
```

Negative inhibition retains stimulation. Percent of control converts as `100 − percent of control`; inequalities reverse under that transformation. Explicit native inhibition, control-relative percentages and stimulation comments are distinguished. Contradictory scales remain unresolved.

The classifier's high/low bands are generally at least 40% and at most 20% inhibition. Intermediate observations are omitted from that binary target, while compatible continuous models retain them. Older adopted categorical policies keep their own thresholds and contexts.

Molar concentration, mass per volume, mass per disc, volume applied per water volume, soil dose and field application rate remain separate axes. An applied disc load is not a measured dissolved exposure. Rat mg/kg body weight and plant mg/L or kg/ha cannot be divided into a meaningful cross-organism selectivity ratio without an exposure model.

### 3.4 Toxicity and censoring

Rat oral LD50 is separated from dermal/inhalation lethality, daily-dose endpoints, chronic effects and other taxa. Exact values, lower/upper bounds, ranges, formulations, native dose basis and source context survive separately. Bounds do not enter exact-value medians.

The historical oral bins remain **low ≤1,080**, **medium >1,080 through 3,400**, and **high >3,400 mg/kg**. They are descriptive cohort boundaries, not regulatory hazard categories or exposure-based approval thresholds. Lower LD50 means greater acute lethal potency. A high bin leaves chronic, reproductive, developmental, ecological and formulation-specific hazards unanswered.

Nominal and measured aquatic concentrations remain separate. Analytically verified nominal concentrations are retained as that basis rather than silently recoded as measured exposure.

### 3.5 Independence and validation units

Multiple doses of one compound, multiple endpoints from one paper, a provider mirror and a repeated control do not create independent compounds or studies. The protected chemistry groups join related scaffolds/connectivity; joint study–chemistry groups close transitive bridges between both axes. One shared scaffold can connect otherwise separate publications.

Publication holdout can share chemistry; chemical holdout can share studies; species holdout can share both. An assigned fold is not automatically an untouched test. A five-fold protocol with insufficient independent support fails explicitly instead of falling back to random rows or fewer folds for the same claim.

Owning contracts: [analysis decisions](../analysis/docs/decisions.md), [reviewed plant evidence](../analysis/docs/plant-evidence-contract.md), [human adoption](../analysis/docs/human-review.md), [A/B evidence](../analysis/docs/modeled-evidence.md), [inactivity validation](../analysis/docs/plant-abstention.md).

## 4. Source inventory and current data

### 4.1 Primary source families

This inventory separates the information acquired from the subset admitted to an analysis. A source's website description may describe a different release from the local file. For example, the local acute oral workbook identifies ICE 4.1 with a July 2024 creation date; the local NICE description contains later, broader inventory descriptions. Those page totals must not replace the frozen workbook denominator.

| ID | Source and local representation | Information supplied | Downstream use and principal qualification |
| --- | --- | --- | --- |
| D01 | Curated selection, PubChem identity/toxicity/property snapshots, CompTox crosswalk and caches | Names, IDs, exact structures, calculated/measured properties, source annotations, hazard/property/ToxCast/TEST records | Cached exploration and original structural comparisons; selection and coverage are distinct from biological labels |
| D02 | Preserved allelopathy book and four herbicide-target CSV exports | Candidate names, herbicide groups, mechanisms, proteins, species, resistance and cited references | Curation and mechanism leads; not an assay or affinity training dataset |
| D03 | Primary papers, reviewed workbook and human-adoption declaration | Occurrence and assay-policy decisions with source/condition history | Human-reviewed group synthesis and 30-structure provenance-cohort task |
| D04 | EPA ECOTOX bulk ZIP, snapshot dated 15 September 2026 | Chemical/species/reference dictionaries, tests, results, concentration slots, exposure and observation fields | Selected ecological comparison, plant discovery, pooled plant labels and Daphnia benchmarks under different policies |
| D05 | NIH ICE/NICE `acute_oral.xlsx` | In-vivo source rows, species/route/assay/value/qualifier, provider references and structures | Frozen measured A and source-cell linkage; independent original-study count remains unknown |
| D06 | OPERA `OPERA_Data.zip`, CATMoS SDF and associated metadata/article | Teacher estimates, structure representations, domain and training-membership fields | Separate B teacher-replication models and overlap diagnostics; never substituted into measured A |
| D07 | EPA ToxValDB 9.7.0 workbook extracts | Additional toxicity values, flags, references, units and DTXSID links | Strict source audit and explicitly assumption-dependent oral expansions |
| D08 | NPASS 3.0 structure, general information, species, target, activity and toxicity files | Natural-product catalog identities, organism/reference links, bioassay and toxicity scalars | Occurrence/mechanism leads, identity overlays and explicitly relaxed oral-label augmentation |
| D09 | COCONUT November 2026 export | Large natural-product structure catalog | Exact-key membership, catalog coverage, analogues and broad catalog scoring; no automatic occurrence adoption |
| D10 | LOTUS v11 export dated 13 April 2026 | Structure–organism–reference links and provider validation metadata | Source-linked occurrence review and validation-queue discovery |
| D11 | ChEMBL 37 snapshots and later complete-publication acquisitions | Assay/document metadata, native activities, qualifiers, comments and molecule structures | Review exports, pooled plant records and complete-series response experiments |
| D12 | Primary plant articles, versioned JATS/XML, PDFs and permitted supplements | Native treatment/control means, dose/time/species/vehicle, SE/SEM, tables and fitted summaries | Reviewed quantitative releases, context models, dose curves and matched contrasts |
| D13 | Primary/regulatory aquatic and other hazard papers | Endpoint-specific values, exposure basis, methods and study-specific limitations | External aquatic tests and dossier liabilities; not a combined hazard target |
| D14 | NICE acute inhalation, dermal, irritation, sensitization, cancer, endocrine and DART workbooks | Additional measured/provider assay outcomes and endpoint-specific calls | Twelve additional endpoint model tasks plus an unsupported AR-agonist task |
| D15 | NICE cHTS/Tox21/ToxCast-derived calls | Active/inactive, quality-omit, flag-omit and interference information | Recorded assay-call augmentation of oral models; absent/omitted calls are not inactive |
| D16 | RCSB entry/entity/chemical-component snapshots, PubChem parent snapshots and two primary binding papers | Experimental complex metadata, exact ligand forms, protein constructs and reported mechanisms/contacts | Two binding case studies; no fitted affinity target |
| D17 | Imported LOTUS v11 metadata and 19 October Wikidata structure archive, HRAC 2026 workbook and Parthenium/public-panel review products | Additional catalog identities, source-name panels and separate plant review rows | Large sibling catalog and natural-rescreen diagnostics; some declared review inputs/generators are absent locally |

Source entry points include [PubChem](https://pubchem.ncbi.nlm.nih.gov/), [CompTox](https://comptox.epa.gov/dashboard/), [ECOTOX](https://cfpub.epa.gov/ecotox/), [ICE/NICE dataset descriptions](https://ice.ntp.niehs.nih.gov/DATASETDESCRIPTION), [ChEMBL](https://www.ebi.ac.uk/chembl/), [NPASS downloads](https://bidd.group/NPASS/downloadnpass.html), [COCONUT downloads](https://coconut.naturalproducts.net/download), [LOTUS frozen export](https://zenodo.org/records/19360665), [ToxValDB release](https://doi.org/10.23645/epacomptox.20394501), and [RCSB](https://www.rcsb.org/). These identify the source families; the local snapshots and their manifests identify the bytes actually used. This review does not claim a new live download of those services.

### 4.2 Curated selection and cached evidence

The prepared starting selection has **176 rows: 116 selected natural products and 60 selected herbicides**. Structural scoring can use all 116 natural rows and 58 herbicide rows; two multicomponent herbicide forms remain outside that scoring domain. The older common formula-eligible comparison uses **171 structures: 116 natural selections and 55 herbicide selections**. These denominators describe different eligibility rules.

The natural-product list originates in literature-driven curation. Herbicide representatives originate partly in preserved HRAC-style exports. PubChem and EPA enrich the selected compounds; they do not turn list membership into independent occurrence or activity evidence. A separate dietary pilot attempted **40 identities**, retained **38 stored TEST successes**, and preserved two identity-review cases. Dietary use supplies neither plant-negative truth nor universal low toxicity.

The root book is *Allelopathy: Potential for Green Agriculture* (2020), DOI `10.1007/978-3-030-40807-7`, preserved as a conversion of a supplied 75-page PDF. Retrieval/conversion dates are not recorded. The four target CSVs contain 52 HRACdb records after the first row, 13 records in each TargetIDs export and 19 SpeciesToTarget records. Those include layout/repeated-heading rows and are not counts of validated experiments. Original version history and ownership are incompletely documented. See [source reference catalog](references.md) and [target-export guide](../herbicide_target_tables/README.md).

### 4.3 Human-adopted biological evidence

The 11 November adoption preserves **19 occurrence labels**, **80 activity decisions across four supported policies**, and **119 second-pass condition observations**. The adoption records the user's declaration and retains original review flags; the software does not independently certify the reviewer or source interpretation.

| Policy | Bounded response definition | Known high / low support | Modeling implication |
| --- | --- | ---: | --- |
| K1998 | Authors' two-species very-active category at 1 mM; lettuce day six and millet day four | **5 / 0** | No tested-low class; not a quantitative vehicle-controlled efficacy estimate |
| Okamoto 1991 | *Amaranthus lividus*, pre-emergence soil pot, 10 g active ingredient/are, two-week visual ordinal grades | **4 / 0** | Missing both-class support |
| Li 2006 | *A. retroflexus*, post-emergence, 150 g active ingredient/ha, day-15 visual injury; source >80 / <50 bands | **11 / 10** | Insufficient class-bearing scaffold support; Li 7b identity hold remains |
| He 2011 | *A. retroflexus*, post-emergence, 1,500 g active ingredient/ha, 20-day fresh-weight response; categorical active/low bands | **29 / 21** | Insufficient class-bearing scaffold support |

These policies are not pooled into a universal activity target. The historical K1998 group synthesis contains **5 natural active, 14 natural activity-unknown, 0 natural tested-low and 58 selected commercial-herbicide comparator structures**. The separate provenance-cohort classifier uses only **30 structures: 19 reviewed occurrence-cohort and 11 documented commercial comparators**. Neither 77 group members nor 80 policy decisions is the training size of that classifier.

### 4.4 ECOTOX selected comparison and discovery inventory

The selected identity workflow records **104 explicitly approved mapping pairs**, of which **103 have result records**. Acacetin has an assessed zero in this frozen snapshot. The selected import retains **79,171 native results / 79,302 concentration slots**. The core ecological comparison retains **41 observations: 28 trout and 13 Daphnia**, under endpoint/context policies. The stricter reported exposure/control subset has **zero trout and one Daphnia record**. Identity approval did not approve all exposure contexts, duplicate decisions or rat oral admissions.

The broad non-algal plant inventory contains **138,021 tests**, **73,317 growth/germination/biomass results** and **25,333 discovery strata**. This is discovery coverage, not 73,317 comparable training outcomes. Non-algal includes aquatic vascular plants. NOEC, omitted effects and missing response magnitudes cannot become measured low-response labels.

The 16-record rat review queue remains separate from the historical oral pilot. A bounded 2,4-D primary-source review transcribed 14 material/sex cells and resolved four acute-versus-subchronic pairs as different observations. It preserved two other ester conversion discrepancies and did not change the frozen rat baseline. Source-reported material dose, acid equivalent, sex and observation window stay distinct. See [rat source review](../analysis/docs/rat-source-review-2026-11-12.md).

### 4.5 Frozen rat oral A and teacher B

| Release | Native/eligible records | Compound-level targets | Evidence class |
| --- | --- | ---: | --- |
| Frozen A | **16,721 in-vivo source rows**; **5,921 eligible exact**; 47 eligible censored retained separately; 10,753 excluded | **4,234 exact structures** | Provider-reported measured rat acute oral LD50 |
| Frozen B | **50,330 eligible CATMoS source rows**; conflicting duplicate-structure groups excluded | **43,128 structures** | Model-derived teacher estimates |

The later oral lineage adapter verified **5,935 selected native cells: 5,921 exact and 14 censored**, covering all 4,234 A structures. Its 14 censored cells are the subset consumed by that audit, not a correction of the release's 47 eligible censored observations. These denominators must not be interchanged.

The audit finds **eight provider-reference labels**, **488 structures with multiple provider labels**, and **nine structures with charged supplied representations**. It establishes **zero verified original-study linkages in that audit**; the true independent-study count is unknown. Labels such as ChemIDplus, HSDB and ECHA identify provider lineage, not adjudicated independent experiments.

B has **3,361 exact matches with A**, and **3,359 of those have a teacher-training tag**. Apparent A/B agreement is heavily affected by overlap. The preserved CATMoS archive's scale interpretation is source-specific and cannot automatically be applied to a different/new CLI export.

Stored TEST coverage comprises **173 unique full structures** in the union comparison. Retrieved model/endpoint rows and repeated retrievals are not independent predictions or measurements. The original cache includes TEST 5.1.3 and separate OPERA/Percepta calculated-property records; endpoint/version/domain metadata must be preserved.

### 4.6 ToxValDB and accepted oral expansion scenarios

The bounded strict audit reads **116,596 rows** from three ToxValDB workbook extracts:

| Extract | Native rows | Endpoint-eligible exact | Endpoint-eligible censored |
| --- | ---: | ---: | ---: |
| TEST source | 1,077 | 663 | 303 |
| ChemIDplus | 44,277 | 0 | 0 |
| ECHA IUCLID | 71,242 | 4,138 | 7,094 |

Strict eligibility requires explicit experimental status, rat, oral, acute, LD50, supported mg/kg values/qualifiers, a usable structure link, record-level reference and no disqualifying QC. The ChemIDplus extract has unspecified experimental status. The name TEST in an extract does not by itself make every row predicted; source flags must be read.

The strict source audit identifies **445 candidate new exact structures and 884 additional censored-only structures**, but admits **zero newly qualified structures** because tested form and original lineage remain unresolved. It also flags **753 possible mirror rows against A**. In a later explicitly authorized assumption-dependent experimental scenario, broader labels were accepted for modeling. Both results are valid within different policies:

| `toxicity-v2` scenario | Exact regression structures | Classification structures | Main boundary |
| --- | ---: | ---: | --- |
| Frozen A | 4,234 | 4,234 | Preserved original targets |
| Source-asserted expansion | 4,678 | 5,003 | Source-asserted context; tested form/independence still need reconciliation |
| All-accepted expansion | 8,375 | 9,520 | Explicit missing-context/experimental-status assumptions |

Of 4,141 additional exact structures in the broad pool, **3,934 retain at least one experimental-status, acute-context or route assumption**. The additional 1,145 classification-only structures have bounds wholly within one bin and do not enter numeric regression. Earlier `toxicity-v1` counts of 8,381 exact / 9,526 classification targets are superseded after log-scale aggregation/eligibility corrections.

### 4.7 Natural-product catalogs and occurrence evidence

| Source | Local source volume and structure qualification | Exact matches to A | Scientific interpretation |
| --- | --- | ---: | --- |
| COCONUT | **738,793 records**; 734,522 valid records / **724,233 unique valid full keys**; 4,247 multicomponent, 20 key conflicts, four invalid | **1,478** | Catalog membership, not independent occurrence review |
| NPASS 3.0 | **203,390 structure records / 203,389 source IDs**; **189,549 unique valid full keys**; 10,160 key conflicts, 2,167 multicomponent, 1,418 invalid/missing structures, one missing derived key | **793** | Identity-conflicted records held; database assertions kept separate |
| Either catalog | Overlapping catalogs; 654 A matches shared | **1,617 / 4,234** | A union coverage statistic, not 1,617 verified natural toxicants |
| LOTUS v11 | **674,454 structure–organism–reference triplets** in the frozen export | Screen-specific overlay rather than one universal A count | Links require publication and exact-form review |

The NPASS occurrence export has **1,117,269 rows**. Of **125,086 cohort-linked rows**, 23,294 carry valid taxon/publication links covering 1,750 cohort structures, including 476 in A. The broader NPASS activity file has **1,048,756 rows**; the bounded plant taxonomy/context split identifies 2,670 organism records with unresolved phenotype, 469 plant-protein mechanism records and 546 tissue/other records. These are not a ready whole-plant activity dataset. A target ID does not identify an assay phenotype, and an IC50 is not necessarily the exposure dose.

NPASS toxicity contains **34,975 records**, including **8,898 LD50** and **4,179 explicitly rat LD50 rows**. Its exported fields do not supply route, acute context or experimental/predicted status. Strict qualification therefore leaves them review-only. A separate relaxed augmentation accepts 361 exact and 207 single-bin-bound candidate labels under declared assumptions; it adds no human occurrence decisions.

The LOTUS overlay on the 2,890-structure corrected screen yields **63,671 links for 1,212 structures**; only 25 linked rows carry the provider's manual-validation flag. A local counterexample links glyphosate to soybean through a paper about glyphosate-tolerant soybean composition. That link does not establish soybean biosynthesis of glyphosate. Catalog absence likewise does not establish synthetic origin.

### 4.8 Pooled and context-expanded plant datasets

The current frozen binary plant release is **`plant-v5`: 733 observations, 211 structures and 76 reference IDs**. Its source counts are **335 ECOTOX, 24 ChEMBL, 294 flavonoid and 80 previously accepted categorical observations**. Labels are **207 high / 526 low**. Thirty-two structures have both outcomes in different contexts.

The quantitative-only subset has **653 observations / 133 structures / 72 reference IDs**, with **158 high / 495 low**. These are the quantitative high/low rows admitted to that classifier, not every numeric response ever acquired. The context-expanded working table has **740 observations / 148 structures / 75 reference IDs**; removing nine intermediate outcomes yields **731 binary observations / 146 structures**, with **235 high / 496 low**.

The 87 additional ChEMBL numerical responses cover 15 new structures relative to the earlier quantitative pool: 65 kava-lactone responses, 21 pyrazinecarboxylic responses and one brevicompanine response. Seventy-seven are high, one low and nine intermediate. The acquisition therefore adds strong-response examples much more readily than compatible weak responses. Primary verification of the same 65 kava cells corroborates existing records and adds zero independent observations.

The original 14-assay ChEMBL 37 acquisition is broader review material: **157 activity records / 154 canonical structures / 14 source publications**, with 109 exact relations, 45 inequalities and three missing numerical outcomes. Those numbers are not the 24 ChEMBL observations entering `plant-v5` or the later 87-response addition. Complete-publication acquisition later retains 871 native records before eligibility filtering. Missing values and nonplant endpoints remain in source audits.

### 4.9 Primary plant releases and source limitations

| Source/release | Native or reviewed evidence | Role and current status |
| --- | --- | --- |
| De Martino 2012 flavonoids | **324 continuous observations: 27 compounds × three doses × two species × two endpoints** | Four 81-row assay regression panels; 294 eligible binary rows also occur in `plant-v5`; never add these overlapping counts |
| De Martino 2010 monoterpenes | Historical reviewed release: **448 native cells, 64 admitted root-length observations, eight structures, one paper** | Separate achiral-standard identity review; publication/joint split infeasible; original release directory currently absent |
| Radish/cress pilot expansion | Historical **163 treatment means / 25 structures / four lineages**; each anchor species 24 structures and three lineages | Includes the 64 monoterpene rows and overlapping flavonoids; original local release directory currently absent |
| Biochar root-length supplement | Historical **212 reviewed observations / four structures / one publication** | Dish-level source support; original local release directory currently absent |
| Combined 23 November expansion | Historical **419 observations / 17 species–endpoint tasks**; molar root subset 375 rows / 29 structures / five studies | Documented model diagnostics only; original combined expansion bundle currently absent |
| Eugenol, DOI `10.3390/plants11233384` | Historical 69 source cells, 15 control references, ten held growth zeros and **44 admitted responses**: 18 germination, 13 root, 13 shoot | One structure and study; crop/weedy-rice contrasts change sign with dose; original expansion outputs currently absent |
| Synthesized coumarin series, DOI `10.3390/plants9040533` | **90 responses**: six source compounds × five doses × three endpoints | Source A1–A6 structural mapping unresolved; separate curves, not adopted natural products or classifier labels |
| Cuscuta primary paper, DOI `10.3390/agriculture12101746` | **Five exact numerical inhibition observations**, SEM and replicate context | Source evidence retained; exact sample mappings pending, not silently appended to training |
| Juglone and phenolic callus | **51 accepted cells across five structures and two source lineages**: 17 foliar-root contrasts plus 34 callus contrasts | Different media/life stages/endpoints; not matched crop–weed seedling validation |
| Angelini, DOI `10.1021/jf0210728` | **18 germination observations / three structures / six species / one paper** | Current species-transfer diagnostic and source of the six-observation barnyardgrass–radish panel |
| Neat carvacrol, DOI `10.3390/molecules25122832` | **Eight 14-day germination observations / one compound / two weeds / one paper** | All treated responses saturated at 100%; volume-per-water axis and no matched crop arm |
| Rice-husk isolates, PMC6631820 | **24 exact contrasts / four structures**; seven momilactone E contrasts held | Six compatible agar-medium germination rows enter a three-compound/two-species diagnostic; media/dry-disc loads remain separate |

The missing historical directories above were checked at the review date. Their documented measurements cannot be claimed freshly rebuilt from their original release manifests here. Some underlying source content is accessible in other snapshots, but that does not recreate the exact missing release automatically. Current `plant-v5`, the assay-regression bundle, the newer 25 November releases, and the 27–30 November screening/goal-week bundles are present.

Other source reviews retain useful but unadmitted evidence: barley alkaloids with context-dependent root responses; phenolic stimulation; umbelliferone's different fitted IC50s in Petri dishes versus soil; plotted ailanthone/loliolide/dehydrovomifoliol results; and native Williamson response indices. These do not supply interchangeable dose-level outcomes. Rice-phenolic mM/ppm conflicts, a caffeic-acid stock-preparation inconsistency, repeated incorrect table headings, unmatched vehicles and unresolved stereochemistry remain held. Search/table detection yields are acquisition diagnostics, not admitted sample counts.

Paper-specific detail and locators: [plant evidence experiments](../analysis/docs/plant-evidence-experiments-2026-11-17.md), [primary monoterpene review](../analysis/docs/plant-primary-table-review.md), [pilot review](../analysis/docs/plant-pilot-literature-2026-11-23.md), [allelopathy source review](../analysis/docs/plant-allelopathy-review-2026-11-23.md), [25 November evidence](../analysis/docs/allelopathy-model-evidence-2026-11-25.md).

### 4.10 Current matched panel and occurrence follow-up

The matched development panel retains **six of the 18 Angelini observations**, producing three exact-form contrasts in one joint study–chemistry component. The other 12 observations are outside the selected species pair. Each reported source treatment used five dishes of 50 seeds; native values and SE remain in the audit. The derived inhibition ratios do not have a joint confidence interval because raw dish data and treatment/control covariance are unavailable.

| Exact form | Full InChIKey | Barnyardgrass inhibition | Radish inhibition | Research role |
| --- | --- | ---: | ---: | --- |
| Thymol | `MGSRCZKZVOBKFT-UHFFFAOYSA-N` | 88.96% | −6.38% | Meets descriptive plant bands; follow-up case |
| Carvacrol | `RECUKUPTGUEGMW-UHFFFAOYSA-N` | 100.00% | 40.51% | Crop-injury comparator |
| 1,8-Cineole | `WEEGYLXZBRQIMU-UHFFFAOYSA-N` | −33.33% | 4.31% | Tested weak-germination comparator |

The 30 November separate AI occurrence ledger links Angelini Table 1's GC/authentic-standard and GC-MS evidence to thymol in thyme, carvacrol in savory and 1,8-cineole in rosemary B. These named achiral constitutional identities have source support at the paper's resolution. Oil composition does not establish isolate purity or the manufacturing origin of the tested standard. The records remain **AI experimental**, without new human adoption.

A bounded six-lead plant rescreen admitted no additional compatible study. The accessible De Martino 2010 paper uses radish/cress, 120 hours, radicle protrusion and an acetone vehicle and cannot enlarge the frozen task. None of the three cards advances.

### 4.11 Aquatic data and other source-linked liabilities

The Daphnia archive preflight examines **5,118 native endpoint rows**. Original gates retain **54 nominal raw observations summarized into 45 study–structure series**, with **44 structures, 14 study lineages and seven joint groups**. Three measured series have only three structures/two study lineages and insufficient protected support. A citation-backed fluorene addition increases nominal support to **46 series / 45 structures / 15 lineages / eight joint groups**.

The separate Küster external holdout contains **five compounds from one publication**. After protecting its study and chemistry, the citation-expanded training set has ten series. The natural-monoterpene external probe contains **two compounds from one other publication**, with **22 training series / 21 structures** after its exclusions. Those small test sizes are more relevant to transfer claims than the raw archive's 5,118 rows.

| Dossier evidence | Value and basis | Limit |
| --- | --- | --- |
| Thymol rat oral LD50 | **980 mg/kg**, exact ICE provider cell | Original experiment/form/purity/window unresolved |
| Carvacrol rat oral LD50 | **810 mg/kg**, exact ICE provider cell | Original experiment/form/purity/window unresolved |
| Free thymol Daphnia 48 h immobilization EC50 | **19.18 mg/L nominal**, Yammine primary paper | Measured exposure and exact fitted confidence limits unrecovered |
| Free carvacrol same endpoint | **19.81 mg/L nominal**, same paper | Separate compound outcome within one study |
| Carvacrol regulatory acute Daphnia summary | **8.99 mg/L nominal, analytically verified** | Separate study summary; not averaged with 19.81 |
| Carvacrol Daphnia reproduction | **0.843 mg/L EC10, 504 h** | Chronic endpoint; cannot fill acute immobilization |
| Carvacrol algae / earthworm | **8.92 mg/L 72 h ErC50 / 86.8 mg/kg soil dry weight 336 h LC50** | Separate taxa, effects and exposure media |
| Carvacrol fish | **2.18 mg/L measured, 96 h LC50** | Species conflict in narrative versus table; held |
| 1,8-Cineole required oral/aquatic axes | No qualifying entry in the consumed releases | Local missingness, not a claim of no world literature |

The reopened Yammine methods specify four replicate wells of five neonates per dose, nominal 4.8–78 mg/L, standard freshwater control, 20 ±2 °C and dark exposure. Its general triplicate statement differs from the aquatic-specific replication statement. Nanoencapsulated arms are separate formulations. The paper's broad safety wording does not remove observed immobilization effects.

Additional endpoint-specific ledgers include measured eugenol aquatic evidence, syringic-acid oral lower bounds, vanillic dose-selection observations, caffeic-acid reproductive/aquatic leads, 2-methoxy-1,4-naphthoquinone mortality/chronic effects, and cell-assay liabilities. These are preserved with their native context, species, uncertainty and admission status; they do not all enter fitted models.

### 4.12 Additional NICE endpoint cohorts and assay calls

The additional-endpoint release contains the following usable record and target counts. Several provider rows can collapse into one compound-level target. Binary conflicts and exclusions remain separate audits.

| Endpoint | Usable source records | Target structures | Positive target structures | Protected chemistry groups |
| --- | ---: | ---: | ---: | ---: |
| Rat 4 h inhalation LC50 | 996 | 591 | — | 105 |
| Rat dermal LD50 | 451 | 381 | — | 101 |
| Rabbit eye irritation | 177 | 134 | 94 | 22 |
| EpiDerm skin irritation | 445 | 62 | 20 | 16 |
| Human maximization sensitization | 1,258 | 854 | 62 | 136 |
| Human repeat-patch sensitization | 558 | 237 | 45 | 73 |
| Mouse LLNA EC3 | 600 | 315 | — | 88 |
| Bacterial mutagenicity | 1,501 | 1,495 | 453 | 309 |
| Rat feed carcinogenicity | 242 | 109 | 49 | 49 |
| Rat Hershberger antagonism | 319 | 110 | 33 | 54 |
| Rat fetal-malformation oral LOEL | 778 | 180 | — | 102 |
| Rabbit fetal-malformation oral LOEL | 319 | 89 | — | 65 |
| AR agonist transactivation | 1,934 | 104 | 14 | Insufficient grouped support; no fitted comparison |

The raw NICE folder also holds ADME, exposure-prediction, functional-use and chemical-taxonomy files. Their presence does not mean those variables entered the reported classifiers. Exposure predictions remain predicted exposure, not measured safety margins. The current scientific model cohort is the filtered endpoint table, not the provider page's advertised chemical count.

The NICE cHTS preparation retains **260,253 usable structure–assay pairs**: 227,394 inactive and 33,205 active calls. QC/flag-omitted and interference-marked records remain omitted; no-call is not inactive. The oral augmentation's matched evaluation subset contains **1,423 structures**, with 622 low-, 462 medium- and 339 high-LD50 targets. The 260,253 feature calls are not 260,253 independent rat toxicity targets.

### 4.13 Binding and target data

The curated structural binding pilot contains **two interactions, three deposited protein construct sequences, 15 author-reported contact descriptions and two separately typed reported quantities**. The broader NPASS plant-protein inventory contains 469 records, including a historically reported 40 Kd/Ki records, but those heterogeneous source records have not been harmonized into a validated ligand–target affinity training set. Target spreadsheet references and protein annotations do not supply negative binding examples.

Binding case-study data feed an identity/characterization workflow, not a predictive binding model. Section 10 documents the exact complexes, forms, constructs and limits.

### 4.14 Other preserved historical and review material

The active cohorts above coexist with earlier review packets and sensitivity experiments. They remain useful for provenance and negative-result review but do not enlarge the current training tables automatically.

| Material | Recorded scope | Relationship to current evidence |
| --- | --- | --- |
| Weekly literature pilot | 15 provisional structures, four source packets and two primary PDFs at its checkpoint | Source/discovery and descriptor context; no automatic new activity labels |
| Initial bioherbicide source screen | 16-study screen, 304 provisional plant and 59 other-endpoint observations | Inputs to deliberately permissive historical experiments; source/form/context holds remain |
| Heterogeneous activity sensitivities | 73-structure pool with alternate representations, shuffled labels and publication tests | Failed/unstable transfer retained as a warning; distinct from corrected `plant-v5` |
| Approved ecological context overlays | 41 original aquatic observations plus eight provisional pH proposals | Zero fields adopted in reviewed mode; provisional experimental mode remains separate |
| Primary source dose/context audits | Barley alkaloids, phenolic means, soil attenuation, response indices, fitted summaries and plotted series | Descriptive evidence/holds unless separately admitted with exact form and compatible context |
| Full source and failed acquisition packets | Native result JSON, JATS/PDFs, request/access logs, rejected rows and historical code | Required audit trail, not extra independent observations |

The research inventory includes both admitted and unadmitted evidence. It is not a catalog of every cache copy, aborted attempt or disposable environment file. For source-cell details and exact older run paths, use the [frozen result inventory](results.md), dated findings and the original manifests. Their historical numbers retain their original scope.

### 4.15 Imported catalog and public-panel extension

The sibling/import-coverage workstream includes additional source files and panels beyond the maintained accepted-sprint inputs. They explain the larger catalog diagnostic and should not be conflated with the original 176 selected compounds or the 2,890-structure accepted screen.

| Imported product | Current recorded data | Qualification |
| --- | --- | --- |
| LOTUS v11 metadata features | 709,740 source metadata rows, including 482,400 repeated structure rows; 227,219 unique valid keys | A different file/counting unit from the 674,454 occurrence-triplet export |
| LOTUS/Wikidata October structure features | 227,409 source rows; 227,119 unique valid keys; conflicts/multicomponent/invalid rows held | A separate source version, not independent natural isolation |
| Bulk catalog union | 768,439 scored structures, combining COCONUT, the LOTUS structure inventories and 7,832 additional NPASS structures | Prediction coverage rather than measured training size; 9,221,268 additional-endpoint scores are 12 predictions per catalog structure |
| Imported public panel | 553 panel rows with 409 nonempty distinct full keys | Can repeat a structure across source panels and include unresolved identities; HRAC name matches need tested-form review |
| Parthenium review | Eight named panel compounds and 240 source treatment rows: 68 low, 82 intermediate, 86 high and four review discrepancies | Separate imported source interpretation; does not resolve the maintained caffeic-acid preparation/dose hold or automatically enter `plant-v5` |
| Natural rescreen | 7,964 structures and 95,568 endpoint pairs; 116 reviewed-natural-product display rows and 15 follow-up rows | Joins model estimates, provider evidence and literature flags; these counts are not new efficacy or independent hazard observations |

The imported public-panel manifest names `analysis/resources/annona_primary_review_2026-11-18.csv` and `limonene_primary_review_2026-11-18.csv`; both are absent at the reviewed checkpoint. The natural-rescreen manifest also names the absent `natural_rescreen_evidence.csv`. Their frozen output files can be inspected, but the complete original review input chain cannot currently be replayed from those locations. Local orchestration scripts refer to additional generators absent from the maintained branch. This is a concrete reproduction limit, separate from the selected product-integrity checks.

Source metadata: [bulk catalog manifest](data/manifests/experiments__import-expansion__catalog-bulk-public-v1__manifest.json), [public panel manifest](data/manifests/experiments__import-expansion__public-panel-reviewed-v1__manifest.json), [Parthenium manifest](data/manifests/experiments__import-expansion__parthenium-review-v2__manifest.json), [natural-rescreen manifest](data/manifests/experiments__import-expansion__natural-rescreen-v1__manifest.json), and [import reconstruction record](data/manifests/experiments__import-expansion__reproduction_record.json).

## 5. Data to model relationships

### 5.1 End-to-end flow

```text
curated selection + raw identity/provider snapshots + primary papers
    -> exact-form identity checks and source/context review
    -> separately versioned observations, decisions, exclusions and holds
    -> task-specific targets and protected memberships
    -> baseline / descriptor / fingerprint / context model comparisons
    -> held-out predictions, class metrics, uncertainty and applicability diagnostics
    -> exact-key evidence joins and held research dossiers
    -> preliminary comparison, presentation and next-experiment specification
```

Occurrence catalogs, teacher predictions and experimental measurements branch into distinct products. Their later join does not erase their evidence classes or create independent votes.

### 5.2 Explicit source-to-target-to-model map

| Model family | Actual inputs and target | Outputs / downstream use |
| --- | --- | --- |
| Cached availability/selection logistic models | D01 calculated traits; selected-list group or extracted-availability flags | Descriptive coverage/curation diagnostics; no potency or activity prediction |
| Original structural models and ablations | D01/D02 selection features; 171-compound common cohort; selection membership | PCA/logistic sensitivity to feature blocks and regularization |
| Reviewed provenance-cohort models | D03 30-structure contrast features; target 1 is commercial-comparator membership | Eight fixed models, coefficients, OOB/held-out diagnostics; descriptive chemical differentiation |
| Historical activity-policy preflights | D03 independent policy-specific labels | Unsupported-status outputs rather than forced activity fits |
| Frozen measured oral A | D05 exact rat oral targets, seven descriptors | Regression, dedicated classification, OOB/weights and common-case reference predictions |
| CATMoS B student | D06 teacher targets and molecular features | Teacher replication and overlap/disagreement analysis |
| Oral source expansions | D05 plus qualified/assumed D07/D08 rows; separate exact/bounded targets | Matched-cohort comparisons evaluated on unchanged A cases |
| Oral representation pilots | Same expanded targets/memberships; seven/13 descriptors or Morgan bits | Fixed logistic/forest comparisons; no new independent labels |
| Continuous oral fingerprint follow-up | Frozen-A targets and saved common folds/predictions | Fixed alpha-10 descriptor/Morgan ridge, MAE/tail diagnostics |
| NPASS oral augmentation | D08 relaxed candidate exact/bounded labels plus A | Label-augmentation sensitivity, not strict source admission |
| NICE oral augmentation | A target plus D15 assay calls/coverage | Matched 1,423-structure diagnostic, structure fallback and uncertainty |
| Pooled plant classifiers | D03/D04/D11/D12 `plant-v5`, chemical-frequency weights, high/low response | Broad triage and candidate score hypotheses |
| Context plant classifiers | Quantitative pool plus 87 complete-publication responses; chemistry, dose/context/study offsets | Publication versus chemistry transfer comparison |
| Assay regression | D12 324 flavonoid continuous rows in four independent tasks | Median/dose-only/ridge/forest comparisons within one publication |
| Protected single-context benchmark | D12 exact compatible responses and frozen development/outer assignments | Development-selected ridge/ExtraTrees comparison, or explicit support failure |
| Shared/specialist quantitative models | D12 compatible task panels; separate dose axes and taxonomic holdouts | Continuous per-task diagnostics, including historical and current small panels |
| Dose curves | Complete D12 dose series, including source-coded coumarins | Within-assay interpolation and bounded potency descriptions |
| Daphnia regressors | D04 strictly eligible nominal series plus D13 external studies | Separate internal/external metrics; measured lane held |
| Additional endpoint forests | D14 endpoint-specific target tables; descriptors ± Morgan | Liability flags and held-out diagnostics, not a general safety score |
| Binding catalog | D16 experimental entry/entity/component/parent/source snapshots | Two structural case studies; null affinity fields |
| Agreement and integration | Saved model predictions, protocol and exact-key evidence joins | Retrospective oral agreement, evidence-review queues and held cards |

### 5.3 Overlap and counting rules

The following counts must not be summed as independent evidence: A and its expansions; A and overlapping CATMoS records; NPASS/COCONUT/LOTUS links to the same paper; the 294 binary flavonoid rows and the 324-row continuous source table; the 64-row monoterpene release and its 163-row pilot successor; the 18-row Angelini species panel and six-row matched subset; multiple endpoints in one dish/study; repeated control rows; or multiple algorithms on one cohort.

Catalog scoring of hundreds of thousands of structures increases prediction coverage, not training support or experimental validation sample size. The source-to-model map is therefore a dependency graph, not a list of independent datasets.

## 6. Comparative chemistry and structural classification

### 6.1 Features and interpretation

The seven descriptors used in the main plant/oral baselines are molecular weight, topological polar surface area, hydrogen-bond donors, hydrogen-bond acceptors, rotatable bonds, ring count and fraction sp³. The 13-feature representation adds calculated logP, separate F/Cl/Br/I counts and formal charge. Morgan representations use radius-two, 2,048-bit fingerprints with chirality enabled in the relevant current pilots.

The broader structural workflow also computes molecular formula/composition features, calculated logP, SA score and rule-violation proxies. These are calculated descriptors, not experimentally measured physical properties, mechanisms or field performance. Identity auditing uses complete chemical composition separately from a reduced predictor vector. Equal fingerprints or seven-descriptor vectors do not establish identical molecules; binary finite-radius fingerprints can collide, including for different chain-length diacids.

The descriptive group comparison retains MW, logP, TPSA, donors, acceptors, rotatable bonds and halogen presence with raw compound values, min/median/max or quartiles, and feature-specific missingness. In the current synthesis the natural-active K1998 group has median MW **150.177 g/mol**, versus **279.1135 g/mol** in 58 commercial comparators. The unadjusted difference of medians is **128.9365 g/mol**. It describes the selected cohorts and cannot identify a causal determinant of herbicidal activity.

| Descriptor | Natural active K1998, n=5 | Natural activity unknown, n=14 | Commercial comparators, n=58 |
| --- | ---: | ---: | ---: |
| Median MW, g/mol | 150.177 | 156.181 | 279.114 |
| Median calculated logP | 1.704 | 2.824 | 2.904 |
| Median TPSA, Å² | 37.30 | 37.30 | 62.73 |
| Median H-bond donors | 1 | 1 | 1 |
| Median H-bond acceptors | 2 | 1.5 | 3 |
| Median rotatable bonds | 2 | 2 | 4 |
| Structures with halogen present | 0/5 | 0/14 | 37/58 |

All seven displayed features are available for these current group members. The empty natural tested-low group has no descriptor estimates and is retained explicitly in the machine-readable summary. The matched three-compound task has its own separate descriptor stratum. The source tables are local-only: `analysis/outputs/goal-week-2026-11-30-v1/descriptor_raw.csv` and `descriptor_summary.csv`. See the [release access guide](data/README.md).

### 6.2 Cached availability and original selection models

`classifiers.py` uses simple L2 logistic models with fold-local trait handling and stratified five-fold evaluation to describe the selected sample. The cached table has **27 target specifications**: one selected-group task, PubChem/EPA/combined availability tasks for eight endpoint families, and two broader annotation/completeness tasks. Some specifications have insufficient class support and no score.

The cached selected-group fit uses **176 rows**, accuracy **0.767** versus majority **0.659**. Availability fits have different assessed denominators, commonly 136–176. For example, 95% accuracy on a rare evidence-availability outcome can simply equal the majority baseline. These outcomes describe whether evidence was extracted or a compound was selected; they do not predict potency. A cached zero for an old Daphnia availability policy is not contradicted by later independently curated Daphnia measurements under another policy/release.

The more developed structural comparison uses a common **171-structure cohort** to keep representation eligibility from changing the denominator. Each representation applies fold-local median imputation where applicable, variance filtering, standardization, PCA retaining 95% of training variance and balanced logistic regression. The common-cohort ablations require complete finite predictor blocks and do not introduce imputed values. Formula, descriptor, Morgan and combined models share scaffold-held-out identities.

| Original representation | Five-fold balanced accuracy | Main interpretation |
| --- | ---: | --- |
| Formula | 91.9% | Strong separation of curated selection groups |
| Descriptors | 72.4% | Weaker selection discrimination |
| Morgan | 76.4% | Structural selection signal, not biological activity |
| Combined | 85.5% | Additional features/preprocessing do not guarantee better transfer |

Three-/ten-fold sensitivities, omission of the largest scaffold and 20 shuffled-label controls per representation examine robustness. Shuffled-label means are near 50% balanced accuracy. They show that arbitrary labels are not always separated by the workflow; they do not eliminate selection bias.

Nine fixed and nine nested-C ablation comparisons reuse the same 171 compounds. Fixed C is 1. Nested selection tests `0.01, 0.1, 1, 10, 100` within three inner scaffold folds of each outer training fold, with ties favoring stronger regularization. Formula PCA reaches **92.77%** balanced accuracy under nested selection; the combined PCA model reaches **91.48%**. These are exploratory comparisons on one purposive cohort, not 18 independent model confirmations. High ROC-AUC alongside a different fixed-threshold confusion matrix also shows why ranking and classification operating point must be distinguished.

These selection/availability families receive **C for describing curation/coverage and D for direct herbicidal discovery**. Their target does not contain the biological outcome needed for a discovery claim. See [structural checkpoint](../analysis/docs/structural_validation_check.md), [ablation checkpoint](../analysis/docs/feature_combination_check.md), [structural model implementation](../analysis/structure_models.py) and [cached classifier implementation](../analysis/classifiers.py).

### 6.3 Reviewed provenance-cohort models

The reviewed task has **30 structures**, with 11 commercial-comparator positives and 19 reviewed occurrence-cohort negatives. Eight fixed profiles share five scaffold folds. Formula logistic models use training-standardized features; the forest has 500 trees, minimum leaf size two and square-root feature subsampling. The saved coefficients specifically describe the `formula_raw` profile. The table reports **positive-class F1**, not macro-F1.

| Profile | Positive precision | Positive recall | Positive F1 |
| --- | ---: | ---: | ---: |
| Formula PCA | 1.000 | 0.727 | 0.842 |
| Raw formula | 1.000 | 0.727 | 0.842 |
| Halogen counts only | 1.000 | 0.818 | 0.900 |
| Halogen presence | 1.000 | 0.818 | 0.900 |
| Formula with halogen columns removed | 1.000 | 0.636 | 0.778 |
| Composition without halogens | 0.875 | 0.636 | 0.737 |
| Morgan logistic | 0.857 | 0.545 | 0.667 |
| Morgan forest | 0.474 | 0.818 | 0.600 |

The current goal-week export also derives macro-F1 and class-specific precision/recall from the saved confusion counts. For example, halogen-profile macro-F1 is 0.925, while positive F1 is 0.900. These values must not be mixed with the 171-compound balanced-accuracy comparison because both target and cohort changed.

The feature findings are useful evidence of selected-cohort chemical differentiation. They do not prove that halogens cause activity, classify all natural versus synthetic compounds, or resolve the missing natural tested-low class. Grades remain **C for descriptive differentiation, D as activity predictors**. Source: [human-review contract](../analysis/docs/human-review.md) and local-only `analysis/outputs/reviewed-cohort-models-2026-11-11-final/reports.csv`.

### 6.4 Group-specific oral comparison and missingness

The historical bounded pilot retains **43 exact and 25 censored observations**, giving 49 compound summaries, of which 34 have exact medians. The reviewed biological comparison below uses exact-key group membership, so it is a different denominator from the 4,234-structure oral modeling cohort and from the full 49-row pilot.

| Group | Members | Exact oral summaries | Censored-only | No retained oral evidence | Exact low / medium / high bins |
| --- | ---: | ---: | ---: | ---: | --- |
| Natural active K1998 | 5 | 1 | 1 | 3 | 1 / 0 / 0 |
| Natural activity unknown | 14 | 2 | 0 | 12 | 1 / 1 / 0 |
| Natural tested-low K1998 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| Selected commercial comparator | 58 | 26 | 10 | 22 | 9 / 9 / 8 |

Only **one natural-active structure** has an exact oral summary, compared with 26 commercial comparators. Five other exact-summary structures in the full historical pilot fall outside these reviewed group definitions. Bounds and source ranges remain separate. These data support coverage and source-specific descriptive bin reporting; they do not support a population toxicity difference or a conclusion that the natural group is safer than herbicides. The oral bin/coverage table and historical compound summaries are local-only files `oral_bin_coverage.csv` and `historical_ld50_compounds.csv` under `analysis/outputs/goal-week-2026-11-30-v1/`.

## 7. Plant response models

### 7.1 Grading basis

Grades assess contribution to the intended scientific decision. **A** would require relevant independent validation and calibrated decision performance; **B** a credible screening component with relevant independent validation; **C** an exploratory signal useful for review or assay planning; **D** weak transfer, little baseline improvement, a proxy target or inadequate relevant evidence. Plus/minus denotes relative strength within that qualitative category. **N/A** means no supported fitted model. A grade is not an estimated accuracy or probability of success.

A model is judged against its own target, baseline and applicable holdout. It is not penalized simply for predicting a different endpoint, but that endpoint's relevance and missing coverage limit its contribution to the full goal.

### 7.2 Pooled response-band classification

`accepted_plant_models.py` compares balanced logistic regression and 200-tree random forests with minimum leaf size five, all-feature splits and fixed seeds. Logistic features are standardized inside training folds. Training uses inverse observation count per structure; principal evaluation gives each structure equal total weight. Separate scenarios retain quantitative-only or quantitative-plus-categorical labels.

The target is the observed high/low response band across mixed contexts. It is not weed selectivity or universal herbicidal activity. Random-row evaluation shares repeated chemicals and studies; reference holdout and chemical holdout test different transfer questions.

| Quantitative-only model | Publication macro-F1 | Chemical-group macro-F1 | Grade |
| --- | ---: | ---: | --- |
| Seven-descriptor logistic | 0.668 | 0.608 | C+ |
| Seven-descriptor forest | 0.591 | 0.486 | C |
| 13-descriptor logistic | 0.610 | 0.542 | C |
| 13-descriptor forest | 0.562 | 0.495 | C− |
| Morgan logistic | 0.613 | 0.629 | C+ |

The seven-descriptor majority reference has macro-F1 about **0.417** in the quantitative comparisons. Forest random-row F1 is **0.716**, but its chemistry-holdout F1 is **0.486**. With categorical labels included, forest publication/chemical F1 is **0.556 / 0.535**. These differences are important evidence of recurring assay/chemistry structure in the pool.

The fixed representation pilot fits balanced logistic C=1 or 200-tree forests without a hyperparameter search. Morgan logistic exceeds the seven-descriptor forest on the chemical holdout by **0.143**, with a conditional cluster interval **+0.036 to +0.257**. It does not exceed seven-descriptor logistic on publication transfer. The intervals condition on saved fitted predictions, without retraining or multiplicity correction.

In the quantitative logistic publication folds, reported standardized high-response weights include donors **−1.19**, rotatable bonds **+0.59**, MW **−0.51** and acceptors **+0.48**. These are conditional associations in this dataset. The separate OOB forest omits chemical-frequency weighting and can share repeated compounds/studies; it is not a protected substitute for the holdout result. Its leading perturbations include acceptors, rotatable bonds and fraction sp³.

Sources: [accepted-data results](../analysis/docs/accepted-sprint-2026-11-17.md), [representation pilot](../analysis/docs/research-followup-2026-11-17.md), [accepted plant model code](../analysis/accepted_plant_models.py), [representation code](../analysis/research_followup.py).

### 7.3 Context and study-offset classification

The context experiment uses **731 binary rows / 146 structures**, derived from the expanded continuous table. Numeric features include chemistry, log exposure on separate dose axes and duration. Species/endpoint/context variables are encoded inside folds. Optional regularized study indicators are offsets, not a Bayesian hierarchical model. Missing or new categories are handled without fitting their encodings on held-out data. Logistic C=1, balanced class weights and the fixed seed are retained.

| Profile | Publication macro-F1 | Chemical-group macro-F1 | Grade |
| --- | ---: | ---: | --- |
| Chemistry only | 0.587 | 0.612 | C |
| Context only | 0.526 | 0.728 | D+ |
| Chemistry + context | 0.519 | 0.657 | D+ |
| Chemistry + context + study offsets | 0.552 | 0.706 | C− |

Context-only performance on chemistry holdout is high partly because studies/context can recur across that split. It does not identify new active chemistry. All six conditional paired intervals against the chemistry baseline include zero. New-publication transfer provides no demonstrated improvement from adding context in these comparisons.

### 7.4 Four within-publication quantitative assay panels

`plant_assay_regression.py` uses the full **324 flavonoid observations**, split into radish/cress × root length/germination. Every panel has **81 observations / 27 structures**, with three doses and a 120-hour endpoint. Treatments of a compound remain together under full-structure and stricter scaffold/connectivity holdouts.

Profiles are training median, standardized log-dose ridge (alpha 1), standardized chemistry-plus-dose ridge (alpha 10) and a 200-tree chemistry-plus-dose forest with minimum leaf size five. MAE in inhibition percentage points is primary. Threshold-derived F1 is a secondary diagnostic and does not turn a regression into a separately trained classifier.

| Panel | Chemical-group forest MAE | Median MAE | Support/interpretation | Grade |
| --- | ---: | ---: | --- | --- |
| Radish root | 19.18 | 19.36 | Minimal point improvement; one publication | D+ |
| Cress root | 24.36 | 25.34 | Modest improvement; paired interval includes zero | C− |
| Radish germination | 4.89 | 4.17 | Forest worse; zero high-response observations | D |
| Cress germination | 6.23 | 6.26 | Essentially equal; zero high-response observations | D |

The root panels contain only eight/five high-response observations under the bands, not eight/five independently active structures. No new-study validation exists for these panels. The small cress-root gain does not justify a general crop-response or inactivity classifier. See [continuous assay experiments](../analysis/docs/plant-evidence-experiments-2026-11-17.md#3-continuous-and-assay-specific-models).

### 7.5 Protected single-context benchmark and inactivity gate

`plant_benchmark.py` implements a more stringent design: one compatible assay context, a frozen outer fold, at least three development groups and two outer groups, and development-only selection. It compares median and dose-only ridge against a selected chemistry model from descriptor-dose ridge, fingerprint-dose ridge and descriptor-dose ExtraTrees.

Ridge alpha is selected from **0.1, 1, 10, 100** inside grouped development CV. ExtraTrees uses 100 trees and tests leaf sizes two/five. Scaling and selection occur within development folds. Outer predictions carry nearest-development fingerprint similarity and dose-range flags, with paired cluster intervals against both baselines. An unsupported split or context produces a status without predictions. Implementing this design does not imply that current natural-compound panels meet its support requirements.

The inactivity validator consumes a development-frozen assay-specific rule and an untouched test with verified labels, applicability and independent study/chemistry groups. False omission is missed actives divided by proposed inactive cases; false-negative rate uses all actual actives. Exact one-sided 95% bounds are permitted only when independence is attested and supported. The documented zero-miss example needs 59 independent proposed-inactive cases to put the upper bound strictly below 5%; that is not a universal sample-size recommendation or proof that the current dataset qualifies.

Current status is **N/A for a qualified inactivity gate or general matched selectivity predictor**. The three-compound matched task lacks protected support and no independently calibrated plant probability threshold exists. See [benchmark code](../analysis/plant_benchmark.py), [inactivity contract](../analysis/docs/plant-abstention.md).

### 7.6 Shared and specialist continuous models

`plant_response_benchmarks.py` compares six fixed profiles: median, dose-only, context-only, pooled chemistry, task specialist and shared context. Ridge alpha is fixed at ten. DictVectorizer encodings and StandardScaler fit on training rows only. Specialist models use chemistry, log dose and duration within a species–endpoint task; shared models also encode species, cultivar, tissue, endpoint and controlled vehicle categories. Dose axes remain separate. Species holdouts group cultivated/wild radish at the declared taxonomic level.

The historical molar root benchmark has **375 rows / 29 structures / five studies**. Five-fold joint study–chemistry support fails because only three components exist. Reported held-study errors are:

| Task | Median MAE | Dose-only MAE | Pooled chemistry | Specialist | Shared context |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cultivated radish root | 21.69 | 21.89 | 26.67 | 42.25 | 21.90 |
| Garden cress root | 24.14 | 22.60 | 31.32 | 44.16 | 28.29 |

Shared models improve on specialists while failing the best trivial baseline. Each anchor task has only three contributing study lineages. These are **historical reported results**, with the original expansion directory absent. Grades: **D+ shared, D specialist/pooled chemistry for the intended transfer use**.

Current small-panel diagnostics retain the same exploratory status:

| Panel | Available task data | Reported result | Grade |
| --- | --- | --- | --- |
| Angelini germination | 18 rows / three structures / one study / six species | Shared species-holdout macro-MAE 23.94 versus median 45.64 | C− |
| Rice-husk germination, compatible agar medium | Six rows / three structures / one study / two species | Shared MAE 24.75 vs 36.06 on barnyardgrass; 17.61 vs 21.17 on tall goldenrod | D+ |
| Eugenol growth/germination | Historical 26 growth and 18 germination rows / one compound / one study | Shared rice-root MAE 30.66 versus dose-only 25.52 | D |
| Phenolic callus | 34 contrasts / four structures / one study | Purslane shared MAE 20.39 versus median 11.57 | D |
| Sealed carvacrol germination | Eight rows / one compound / one study | Constant reproduces the 100% inhibition plateau | D |

Species holdout in these one-study panels reuses tested compounds and cannot validate novel chemistry. Lettuce versus weed responses in different media are not a strictly matched selectivity contrast. See [protected quantitative report](../analysis/docs/plant-response-modeling.md) and [25 November follow-ups](../analysis/docs/allelopathy-model-evidence-2026-11-25.md).

### 7.7 Dose curves and earlier transfer diagnostics

The curve experiment reconstructs **126 series** using log-dose linear interpolation, monotone isotonic interpolation and a training-median reference. Three observations do not justify automatically fitting a four-parameter potency curve. Interior-dose MAE is **11.71 points** for all three flavonoid profiles. In coumarins, median **9.95** outperforms linear **12.21** and isotonic **11.58**. Forty-seven series contain downward steps over ten points; reported means alone cannot distinguish noise, hormesis and context effects. Eight monotone series cross 50% within the measured range; these are descriptive conditional crossings, not newly measured EC50s with experimental uncertainty.

Grade is **C for interpolation/assay planning**, with no supported novel-chemistry potency prediction. Structure-unresolved synthesized coumarins cannot serve as verified natural-product examples.

Earlier heterogeneous-activity work pooled **73 structures** under explicitly permissive AI scenarios and tested formula/Morgan/logistic/forest alternatives. Publication transfer was poor. A separate new flavonoid-paper test evaluated **20 new radish-root compounds** after training on the earlier pool; all three tested profiles missed both high responses. Those negative results remain scientifically important and should not disappear behind later higher random-row scores. They are historical exploratory diagnostics, not the current `plant-v5` benchmark. See [experimental expansion and failed transfer](../analysis/docs/experimental-expansion-2026-11-12.md).

## 8. Rat oral toxicity models

### 8.1 Targets and fixed evaluation design

Regression predicts **log10 rat acute oral LD50 in mg/kg**. Dedicated classifiers predict the three fixed historical bins. Median/majority models are explicit baselines. Fixed scaffold/connectivity groups protect chemical overlap, including transitive bridges. Features are the seven descriptors, 13-descriptor extension or Morgan bits depending on profile.

The original A/B models use training-standardized ridge alpha one, balanced logistic C=1 and 200-tree forests with minimum leaf size five. The A/B teacher models remain physically separate. The expansion experiment freezes five transitive partitions over the wider chemical universe and scores unchanged A targets for fair training-cohort comparisons. It does not evaluate each candidate model on a different convenient subset.

Original A-only and later common-case expansion folds differ. Consequently, original dedicated forest F1 **0.430** and expansion-comparison A-only F1 **0.417** are different evaluations of a related design. Neither should be substituted into the other's paired comparison. Dedicated classifiers also differ from bins derived after regressing a continuous value.

### 8.2 Measured A baselines and training expansion

| Comparison | Data support | Result | Grade |
| --- | --- | --- | --- |
| Original descriptor ridge | 4,234 exact A structures | MAE about 0.648 versus median about 0.650 | C− |
| Original descriptor forest | Same cohort | MAE about 0.636; dedicated classifier F1 0.430 versus majority 0.226 | C+ |
| Original balanced logistic classifier | Same cohort | F1 about 0.382 | C |

On the expansion experiment's **same 4,234 A evaluation cases**:

| Training cohort | Forest macro-F1 | Low-bin recall | Forest MAE log10(mg/kg) | Grade |
| --- | ---: | ---: | ---: | --- |
| Frozen A | 0.4167 | 0.4965 | 0.6336 | C+ |
| Source-asserted | 0.4311 | 0.5335 | 0.6295 | C+ |
| All-accepted | 0.4387 | 0.5187 | 0.6254 | C+ |

The broad-expansion F1 difference is **+0.0220**, conditional 95% chemical-cluster interval **+0.0030 to +0.0430**; the MAE difference is **−0.0083**, interval **−0.0181 to −0.0009**. Those intervals exclude zero conditional on the saved predictions, but the practical gain is small and the labels carry additional source assumptions. They do not quantify independent-study transfer or uncertainty after retraining.

### 8.3 Representation classification pilots

All profiles below use the same expanded source assumptions, transitive partitions and unchanged A evaluation cases. Forests have 200 trees/minimum leaf five; logistic profiles use balanced C=1, training-fitted scaling for continuous descriptors and unscaled binary Morgan inputs. No hyperparameter search or automatic promotion occurs.

| Profile | Macro-F1 | Grade |
| --- | ---: | --- |
| Seven descriptors, logistic | 0.3757 | C |
| Seven descriptors, forest | 0.4387 | C+ |
| 13 descriptors, logistic | 0.3916 | C |
| 13 descriptors, forest | 0.4555 | C+ |
| Morgan logistic | 0.4287 | C |

The richer forest increases low-bin recall from **0.5187 to 0.5575**. Its macro-F1 gain over the seven-descriptor forest has a conditional interval **−0.0052 to +0.0337**, which includes zero. Lower-F1 logistic alternatives are not independent corroborations of a forest's high-bin call. Low-LD50 logistic coefficients are class-specific; reported examples include TPSA −0.66 and acceptors +0.55 in the seven-descriptor expanded fit. Correlated descriptors can share importance.

### 8.4 Continuous Morgan comparison and hazard-tail behavior

The 28 November follow-up fits fixed alpha-ten descriptor and Morgan ridge models to **frozen A only**. It reuses the saved common folds and stored median/descriptor reference predictions. Morgan fingerprints are binary, chiral radius-two, 2,048 bits; sparse ridge uses LSQR tolerance `1e-6`, without bit scaling. Descriptor scaling fits on training rows only.

| Profile | MAE log10(mg/kg) | RMSE log10(mg/kg) | Spearman |
| --- | ---: | ---: | ---: |
| Stored median | 0.6494 | 0.8782 | −0.093 |
| Stored descriptor ridge, alpha 1 | 0.6478 | 0.8593 | 0.208 |
| Stored descriptor forest | 0.6336 | 0.8312 | 0.267 |
| Descriptor ridge, alpha 10 | 0.6477 | 0.8583 | 0.207 |
| Morgan ridge, alpha 10 | 0.5960 | 0.7878 | 0.422 |

Morgan-minus-forest MAE is **−0.0376**, with conditional 95% group interval **−0.0606 to +0.0132**. Superiority to the forest is not established under that interval. Two folds each hold a single very large chemical component, containing 1,130 and 932 structures; pooled structure counts therefore overstate the breadth of independent holdout support. Nearest-training Morgan similarity is reported descriptively, without a calibrated domain gate.

The retrospective bin conversion exposes a decision-changing tradeoff: forest regression calls **five actual low-LD50 cases high**, while Morgan calls **116** high. Better average log-dose error has not produced a more reliable low-hazard filter. Grade is **C for Morgan as a general exploratory regressor** and **C+ for the descriptor forest's current oral review role**, with neither qualified for candidate advancement.

### 8.5 NPASS and NICE augmentation

NPASS augmentation adds candidate exact or single-bin-bound labels under assumptions about missing route, acute context and experimental status. The candidate pool contains 361 exact and 207 bounded labels, but actual fold additions depend on protected membership. Evaluation remains on the same 4,234 A structures. Exact augmentation F1 is **0.424**, exact-plus-bounds **0.423**, versus **0.430** structure-only. Both receive **D+**: added volume has not demonstrated improved classification under this design.

The NICE experiment adds recorded assay calls or assay coverage to structural predictors. The matched evaluation subset contains **1,423 structures**, rather than all raw cHTS pairs. Structure-only F1 is **0.454**; assay coverage **0.437**; assay calls **0.464**. Calls improve low-bin recall from **0.500 to 0.582**, but macro-F1 difference intervals include zero. Grades are **D+ coverage-only** and **C+ assay-call augmentation** as exploratory evidence. Assay availability can be confounded by what was chosen for testing, and QC/flag omissions cannot become inactive calls.

### 8.6 Teacher models and stored external predictions

CATMoS student models have **43,128 teacher targets**. Forest MAE **0.301 versus 0.404 median** and macro-F1 **0.616 versus 0.200 majority** show teacher replication. They are not evidence that this student predicts experimental toxicity better than the measured-target model. Teacher-training overlap is nearly complete in the 3,361 paired A/B structures.

Stored TEST outputs retain provider version and domain information but lack a new independent project validation set. Grades for their contribution as independent experimental hazard evidence are **D+**. Both remain useful as typed external estimates and disagreement flags. They must not be counted as extra measured observations or independent safety votes.

Owning results: [A/B checkpoint](../analysis/docs/modeled-evidence-2026-11-12.md), [accepted expansion](../analysis/docs/accepted-sprint-2026-11-17.md), [representation follow-up](../analysis/docs/research-followup-2026-11-17.md), [continuous oral and lineage contract](../analysis/docs/screening-panel.md). Saved additional augmentation metrics are under the import-expansion releases listed in section 16.

## 9. Aquatic and additional hazard models

### 9.1 Nominal Daphnia regression

The target is the **within-study, within-structure median log10 48 h immobilization EC50 in mg/L** under the declared static-exposure regime. Models compare median, seven-descriptor ridge, ridge plus logP and forest plus logP. The separate monoterpene probe adds fixed centered Tanimoto kernel ridge with radius-two, 2,048-bit Morgan fingerprints and alpha one. Nominal/measured regimes and different endpoint/statistic/species are not pooled.

| Profile | External evidence and result | Grade |
| --- | --- | --- |
| Seven-descriptor ridge | Two-compound monoterpene probe MAE 0.213 versus median 0.303; only one test study | C− |
| Ridge plus logP | Five-compound citation-expanded test MAE 1.120 versus median 0.996; monoterpene MAE 0.417 | D+ |
| Forest plus logP | Internal joint MAE about 1.069 versus median 1.476; citation-expanded external MAE 1.103 versus median 0.996; monoterpene MAE 1.048 | D+ |
| Morgan kernel ridge | Two-compound probe MAE 0.682 versus median 0.303 | D |
| Measured-concentration lane | Three series across two studies; protected fits unsupported | N/A |

The two monoterpenes have nearest-training similarities **0.182 and 0.174**, and every tested profile predicts lower EC50 than observed, overstating potency on those rows. Two compounds cannot establish calibration or justify selecting a winner after seeing their outcomes. The five-compound Küster study is a separate test, not additional replication of the monoterpene test. The best-supported current use is aquatic liability review and targeted acquisition, not candidate clearance.

### 9.2 Additional endpoint forest designs

The imported additional-endpoint release uses five-fold scaffold/connectivity diagnostics, each with its own compound-level target. Descriptor-only and descriptor-plus-Morgan forests share matched cases and compare with a class-prior dummy or training-median baseline. The table gives both grades and the better observed point result; selecting that better observed profile here is a descriptive comparison, not an independently validated model-selection procedure.

The frozen additional-endpoint manifest lists the seven consumed NICE endpoint workbooks plus imported cohort/panel and ToxVal products. In particular, the modeled dermal target is ToxVal-derived; the mere presence of `acute_dermal.xlsx` does not mean it supplied that model's labels. The imported run lacks the maintained, dedicated generator interface available for the main oral/plant workflows. Exact historical estimator settings must be recovered from that run's saved reconstruction/code context before independently rerunning it; a metric CSV alone is not a complete training specification.

| Endpoint / target | Best observed profile | Metric versus baseline | Grade descriptor / descriptor+Morgan |
| --- | --- | --- | --- |
| Rat 4 h inhalation LC50, log10 mg/L | Descriptors | MAE 0.840 vs 0.907 | C− / D+ |
| Rat dermal LD50, log10 mg/kg | Descriptor+Morgan | MAE 0.616 vs 0.645 | D+ / C− |
| Rabbit Draize eye irritation, GHS 1/2 versus recorded unclassified | Descriptors | Macro-F1 0.646 vs 0.412 | C / C− |
| EpiDerm skin irritation, positive/negative in vitro call | Descriptor+Morgan | Macro-F1 0.597 vs 0.404 | C− / C− |
| Human maximization sensitization, positive/negative call | Descriptor+Morgan | Macro-F1 0.561 vs 0.481 | D / D+ |
| Human repeat-patch sensitization, positive/negative call | Descriptor+Morgan | Macro-F1 0.661 vs 0.448 | C− / C− |
| Mouse LLNA EC3, log10 percent test concentration | Descriptors | MAE 0.713 vs 0.744 | D+ / D |
| Bacterial mutagenicity, positive/negative call | Descriptor+Morgan | Macro-F1 0.716 vs 0.411; AUROC 0.742 | D+ / C+ |
| Rat feed carcinogenicity, some/clear evidence versus no evidence | Descriptor+Morgan | Macro-F1 0.626 vs 0.355 | D / C− |
| Rat oral Hershberger antagonism, positive/negative call | Descriptor+Morgan | Macro-F1 0.598 vs 0.412 | D+ / C− |
| Rat fetal-malformation oral LOEL, log10 mg/kg/day | Descriptor+Morgan | MAE 0.589 vs 0.588 | D / D |
| Rabbit fetal-malformation oral LOEL, log10 mg/kg/day | Descriptor+Morgan | MAE 0.509 vs 0.516 | D / D+ |

Data support, class imbalance and group counts are in section 4.12. The AR-agonist task's 104 structures/14 positives do not meet grouped support, so no model score should be fabricated. There is no adopted general chronic NOAEL/LOAEL/BMD/BMDL predictor. Fetal LOEL is a particular source-detected effect dose, not a comprehensive developmental safety threshold.

The best mutagenicity model still has **53.0% positive recall** and **65.8% positive precision** at its evaluated threshold. Human maximization sensitization has **53.2% recall and 16.8% precision**. Eye irritation descriptor recall is **67.0%**; skin irritation's richer model has **90% recall but 43.9% precision** on a very small 62-structure cohort. Macro-F1 alone hides these operating-point limitations.

Dermal LD50 includes **343 of 451 usable records with experimental status unspecified**. Provider call quality and repeat-report lineage are not resolved merely by five-fold chemistry protection. No low score in these models clears a required hazard axis. They are endpoint-specific flags for review.

### 9.3 Model weights and OOB diagnostics

Logistic coefficients describe conditional associations per training standard deviation, with class and target explicitly named. Formula weights, seven-descriptor plant weights, oral class coefficients and Morgan bit weights have different meanings. A positive coefficient for commercial-cohort membership does not imply positive herbicidal response.

Tree-specific OOB permutation importance measures predictive sensitivity after perturbing inputs among observations with suitable OOB votes. It can share studies, scaffolds and repeated chemistry. Repeat SD is a stability description, **not a feature-level p-value**, and correlated features/hashed-bit collisions complicate interpretation. OOB performance does not replace the protected held-out assessment. For example, the 30-compound cohort forest's OOB reference F1 is 0.9 while held-out positive F1 is 0.6.

The separate same-three-class oral OOB workflow preserves multiclass macro-F1 importance rather than substituting a binary low-versus-rest target. Imported catalog diagnostics include OOB outputs for 20 models; the number of OOB fits is not a number of independent evidence sources.

## 10. Known protein interactions

### 10.1 Tentoxin and spinach chloroplast ATPase

- **Complex:** RCSB **1KMH**, ligand **TTX**, primary DOI [10.1073/pnas.052546099](https://doi.org/10.1073/pnas.052546099).
- **Chemical identity:** tentoxin parent and deposited ligand share full key `SIIRBDOFKDACOK-LFXZBHHUSA-N`, formula C22H30N4O4.
- **Protein source:** *Spinacia oleracea*; alpha and beta ATPase constructs of **507 and 498 residues**, with deposited UniProt mappings **P06450 and P00825**. Current full-length sequence versions and weed ortholog equivalence are not established.
- **Experimental evidence:** X-ray complex, reported **3.4 Å** resolution; released experimental-data flag **N**. No independent density/refinement validation was performed.
- **Mechanism/contact evidence:** the authors describe an alpha/beta-interface site near beta Asp83, with alpha hydrophobic contacts including paper-numbered Ile63, Leu65, Val75, Tyr237, Leu238 and Met274. The proposed interference with catalytic inter-subunit conformational changes is source interpretation.
- **Quantity limit:** **0.05 mM** is a complex-preparation concentration, not a Kd. Affinity fields remain null.

### 10.2 Cornexistin, bound diacid and maize transketolase

- **Complex:** RCSB **8CI0**, inhibitor **UP0**, primary DOI [10.1002/chem.202300199](https://doi.org/10.1002/chem.202300199).
- **Parent:** (+)-cornexistin, key `ILMHTGUGRLGMCR-LRIVTRFWSA-N`, formula **C16H20O6**.
- **Bound form:** diacid UP0, key `YFQGJJCDYCWLSI-KRKAZGBPSA-N`, formula **C16H22O7**. The source proposes anhydride hydrolysis. A one-opening graph check agrees in connectivity without establishing complete stereochemical provenance or solution kinetics.
- **Target:** maize (*Zea mays*) chloroplastic transketolase, deposited **688-residue** construct, mapping **Q7SIC9**. *Escherichia coli* is the expression host, not the target organism.
- **Experimental evidence:** reported **1.902 Å** resolution. The diacid occupies the active-site entrance between monomers. Reported contacts include Arg369, Ser396, His474 and Arg533 under the paper's numbering, with additional contact descriptions retained in the ledger.
- **Cofactor check:** **8EL** is a thiamine-related cofactor, not the cornexistin inhibitor. An attempted cofactor substitution fails the parent/bound relationship check and is not a negative binding example.
- **Quantity limit:** reported maize enzyme **IC50 50 ±5 μM** refers to added parent in a functional assay. Uncertainty definition, full assay conditions and solution speciation remain unresolved; it is not a Kd/Ki or an IC50 assigned to isolated UP0.

### 10.3 What the binding work contributes

The workflow verifies ligand presence in the experimental entry, primary citation, source/host distinction, chemical structure/key consistency, construct sequences and separate quantity types. The 15 contact descriptions remain author-reported interpretations with no new distances or guessed residue-to-sequence offsets. Original isolation/occurrence adjudication, density validation where possible, weed ortholog mapping and compatible affinity measurements remain open.

This is a completed bounded characterization of two known interactions. Its **model grade is N/A** because no binding predictor exists. The structural case studies cannot vote for whole-plant efficacy, crop tolerance or organism-level safety. See [binding contract and checkpoint](../analysis/docs/binding-evidence.md) and [catalog implementation](../analysis/binding_catalog.py).

## 11. Integrated screens, dossiers and ensemble assessment

### 11.1 Distinct screens and queues

| Product | Size and result | Interpretation |
| --- | --- | --- |
| Corrected `integrated-screen-v5` | **2,890 structures**; 2,619 catalog-plus-exact-toxicity, 69 plant-plus-exact-toxicity and **49 all-three-axis structures**; 11 on the mathematical two-score prediction front | Catalog matches and mixed plant labels do not establish verified natural occurrence or matched crop–weed efficacy |
| Original-selection representation screen | **174 scorable rows** out of 176 | Full-fit exploratory scores can include training compounds |
| Analogue queue | **580 top-five pairs** from 116 selected natural rows; only **18 pairs at Morgan similarity ≥0.6** | Low-similarity top-five matches remain visible; not 580 close or validated safer analogues |
| Experimental validation queue | **24 entries from 224 eligible hypotheses**: eight higher-score, eight disagreement and eight diversity cases | Evidence-review/design proposal, not a purchase, assay execution or validated active-learning gain |
| Imported catalog diagnostic | **768,439 scored structures**; 416 measured-high-oral cases, 167 also high pooled-plant score, **zero** meeting the reported high-root-prediction condition | Large prediction coverage, not large measured joint support |
| Current matched dossiers | **Three cards**, one study, all held; **zero nominations** | Explicit evidence/unknown inventory under the draft protocol |

In the 49-way corrected overlap, ten structures are selected herbicides and four selected natural products; those selection counts do not verify origin of the remainder. The analogous earlier 120-way claim was retracted.

The imported catalog run's saved `reproduction_record.json` records checkpoint `93661b82d501bdd60c958a67457ca4d4c2b80b62`. Earlier narrative catalogs cite other sibling checkpoints. Keep each report tied to its own inputs and reconstruction record. The 768,439 count must not be spliced into the 2,890-screen denominators or interpreted as new independent training data.

Candidate audits also identify concrete source problems: butyl stearate's repeated high limit figure cannot be counted as three studies or a new exact LD50; unspecified borneol cannot inherit a stereoisomer's oral result; and geranial/other citral forms retain exact-form differences. A familiar name or a high full-fit score does not resolve these issues. See [corrected candidate audit](../analysis/docs/candidate-audit-2026-11-17.md).

### 11.2 Oral agreement diagnostic

The only current explicit agreement evaluation is oral-only and retrospective. It bins the same **4,234** saved forest and Morgan regression predictions at the fixed historical LD50 boundaries. Strict agreement scores a case only when both assign the same bin. Disagreement is an abstention/review case, not a negative outcome.

| Rule | Coverage | Macro-F1 on scored cases | Low-bin recall over all actual low cases | Actual low cases called high |
| --- | ---: | ---: | ---: | ---: |
| Forest regressor bins | 100% | 0.345 | 78.2% | 5 |
| Morgan regressor bins | 100% | 0.431 | 69.2% | 116 |
| Strict bin agreement | 56.0% | 0.385 | 56.9% | 1 |

Strict agreement leaves **763 actual low-LD50 cases unscored**. Recall among its scored low cases is 87.7%, but substituting that number for all-case recall would hide abstention losses. Flagging a low-bin call from either model captures 90.6% of low cases while flagging 3,529/4,234 compounds, with 55.6% precision: useful as a broad review signal, not an efficient 12-compound filter.

At the fixed 12-form high-bin review budget, forest/Morgan/strict agreement select **8/6/10 observed high-bin cases**, with **1/4/0 observed low cases**. However, strict agreement's **full 23-form high pool still contains one observed low case**. A zero count in the top twelve is a small retrospective observation, not a reliability bound or untouched validation.

Signed-error Pearson correlation is **0.785** and absolute-error Spearman correlation **0.451**. Shared labels, chemistry and training data explain why agreement cannot be interpreted as independent corroboration. The concerning dual-high case `GFBDYLUWSMRLAC-UHFFFAOYSA-O` retains provider LD50 **245 mg/kg**, source `acute_oral_11093`, and a supplied dication representation. PubChem CID 3071420 supports the supplied identity but does not identify tested salt/counterions. It remains in a five-compound error-directed source-review queue, not a new untouched test.

The rule receives **D+ for discovery qualification** and remains a useful coverage/error diagnostic. Source: [agreement and lineage contracts](../analysis/docs/screening-panel.md).

### 11.3 Current dossier decisions

Thymol is an active-response follow-up with oral and aquatic liabilities. Carvacrol is a crop-injury and hazard-positive comparator. 1,8-cineole is a weak-germination comparator with unfilled required hazard axes in the consumed releases. All retain exact-form occurrence review status separately from source manufacturing provenance.

Each card preserves plant dose/time/vehicle/control, native source locators, uncertainty limitations, oral values/qualifiers/provider lineage, aquatic concentration basis and additional endpoints. Linked model versions are contextual diagnostics, not independent candidate votes. Source-backed occurrence does not compensate for crop injury or missing hazard evidence. No rank or aggregate safety score promotes a card.

The prepared original-source requests identify Jenner et al. 1964, DOI `10.1016/S0015-6264(64)80192-9`, exact thymol/carvacrol rows/methods, and the original 245 mg/kg charged test material. A saved HTTP 200 DOI or EPA redirect is an access record, not a recovered article. No author/library messages were sent in the completed research week.

### 11.4 Overall ensemble grade

**Overall: D+ for identifying and advancing a safer natural herbicide; C+ for exploratory research and evidence prioritization.** No trained, independently tested plant-plus-oral-plus-aquatic-plus-binding ensemble currently exists. These grades describe the available collection as a decision-support system rather than attributing an unmeasured performance to a hypothetical stack.

The grade is not an average of component F1 scores or letter grades. The intended decision has required axes, so missing crop tolerance, unverified occurrence or a required hazard concern cannot be cancelled by many favorable predictions elsewhere. Most related oral models share target labels; plant models often reuse compounds/papers; teacher overlap is substantial; additional hazard models predict different outcomes. Those are linked views of evidence, not independent votes on one common safe-herbicide label.

The largest gap is the difference between thousands of oral targets and **three compounds in the actual matched weed–crop task**. Weak external aquatic transfer, no independent original-study oral test, uncalibrated probabilities, unresolved use/exposure thresholds and no validated end-to-end decision rule prevent a stronger nomination grade. Binding characterization contributes mechanism evidence but does not repair those gaps.

A scientifically appropriate future architecture retains endpoint-specific evidence, applicability and abstention, applies development-frozen required-axis rules, and compares single-model, agreement and evidence-first policies at equal review budgets on untouched study/chemistry groups. Averaging unlike scores into a single safety number would obscure the decision rather than validate it.

## 12. Validation, uncertainty and known failure modes

### 12.1 What each validation design establishes

| Design or diagnostic | Question addressed | Remaining limitation |
| --- | --- | --- |
| Random-row CV | Can related rows be predicted when chemistry/context commonly recur? | Can substantially overstate new-compound/new-study transfer |
| Exact-structure holdout | Does performance transfer to a different exact structure? | Close analogues/scaffolds and studies can recur |
| Scaffold/connectivity holdout | Does performance transfer across the declared protected chemistry groups? | Studies can recur; one large component can dominate a fold |
| Publication/reference holdout | Does performance transfer to held-out source groups? | Chemistry can recur; provider labels are not automatically original studies |
| Joint study–chemistry holdout | Does performance survive simultaneous transitive protection? | Often infeasible or sparse in the current plant tasks |
| Species holdout | Does a fitted model transfer to another declared species/taxon group? | Can share the same compounds and paper; answers a different question from chemical transfer |
| OOB diagnostics | How sensitive is a forest's prediction to features among rows with OOB votes? | No general study/scaffold independence or feature-level significance |
| Fixed-prediction cluster bootstrap | How variable is a metric/difference under resampling declared groups, conditional on these fits? | Omits retraining, selection and unresolved source-lineage uncertainty |
| External primary-paper probe | How did fixed profiles behave on the particular separately acquired paper? | Current aquatic probes have five or two compounds and cannot establish broad reliability |
| Untouched development-frozen decision test | Does a complete prespecified rule meet intended-use error/coverage requirements? | Not yet available for the full ensemble |

### 12.2 Metrics should follow the decision

Classification reports need macro-F1, class-specific precision/recall/support, confusion matrices and relevant baselines. Positive-class F1, macro-F1, balanced accuracy and AUROC measure different properties. AUROC does not specify performance at a review threshold. A score of 0.7 is not a demonstrated 70% chance of efficacy or safety without calibration.

Regression reports need native target units, MAE/RMSE, fold support, simple baselines and tail behavior. Log10 error is not percentage error. A lower mean log-dose error can coexist with more severe false reassurance at a class boundary. Cross-task MAEs in inhibition points, log10 mg/kg and log10 mg/L cannot be averaged into a meaningful overall model error.

Selective rules need coverage and all-case recall alongside scored-case metrics. Applicability flags and missing predictions must remain explicit. A predicted-low plant response is not a calibrated inactivity decision; a predicted-high LD50 is not clearance of a non-target hazard requirement.

### 12.3 Corrections and unsuccessful experiments that matter

| Issue | Current treatment | Why a reviewer should know |
| --- | --- | --- |
| ECOTOX percent of control initially treated as inhibition | `plant-v1`, associated `plant-models-v2`, screen/report-v2 and 120-way overlap retracted | Earlier large datasets and apparent joint support were invalid |
| Over-correction of bare INC comments | `plant-v3` and `plant-v4` superseded by `plant-v5`; explicit stimulation preserved, unresolved contradictions held | One direction/comment rule changes labels and apparent model performance |
| Old oral pre-aggregation counts | `toxicity-v1` superseded by `toxicity-v2` | 8,381 exact structures cannot be quoted as the current 8,375 cohort |
| Strong random-row plant scores | Publication and chemistry results retained beside them | Recurring chemistry and assay context explain part of apparent performance |
| Shared plant models fail best baselines | Negative comparisons remain visible | More context or model complexity is not automatically useful transfer |
| Daphnia external forest tests fail median | Fixed holdouts preserved; no automatic promotion | Internal gains did not generalize reliably to the external studies |
| Morgan oral average-error improvement worsens hazard-tail calls | Separate agreement/tail reports retained | Model selection solely by MAE could increase false reassurance |
| Original oral lineage unresolved | Eight provider labels kept separate from original studies | No valid publication holdout can be created by grouping URL hosts/catalog names |
| Rice-phenolic dose conflict and stock inconsistencies | Native values retained with explicit holds | Apparent assay compatibility is insufficient when dose is unresolved |
| Native source contradictions, including 2,4-D conversion cells | Reported values preserved; separate arithmetic flags/sensitivities | A calculation does not authorize rewriting a paper or frozen target |
| Catalog origin false positives | Source links require primary review; glyphosate/soybean counterexample retained | Taxon/reference association is not biosynthesis or natural isolation |
| Compound form mismatches | Full-key joins and source-material review; no silent salt/stereo merging | Convenient connectivity matches can transfer a measurement to the wrong material |
| Cornexistin cofactor/inhibitor confusion | UP0 verified separately from 8EL | A structure-page link is insufficient ligand identity evidence |
| Many new doses but few independent groups | Joint-group counts accompany rows/structures | Sample-size inflation would make unsupported fits appear feasible |
| Historical missing release directories | Results labeled historical and not freshly rebuilt | Software availability does not equal complete scientific reproducibility |

### 12.4 Multiple comparisons, curation bias and representativeness

The project has tested many profiles, representations and endpoints on related frozen folds. Even when no automated hyperparameter search is performed, repeated examination of those results can influence the next model or question. Reported conditional intervals generally have no multiplicity adjustment. Existing folds are diagnostic evidence, not a newly untouched test every time another profile is evaluated.

The original compound selection, catalog membership, availability of accessible papers and source assay choices are not random samples from all natural or commercial chemistry. Natural occurrence does not imply benignness, and commercial selection does not imply synthetic provenance or testing in the same plant assay. Dataset-level medians and class proportions therefore do not estimate population differences without additional design/support.

Historical human-adopted decisions, AI reviews and permissive assumption scenarios are separate evidence regimes. Later authorization to explore assumed labels does not retroactively turn the earlier strict audit's held sources into verified measurements. A reviewer should inspect both the scenario policy and the model result before comparing scores.

## 13. Reproducibility and verification

### 13.1 What is reproducible from a clone

A clone supplies maintained code, protocols, tests, lockfiles and preserved reference exports. The synthetic offline suites need no research credentials or real-data bundles. Environment setup can download dependencies. Cached scientific integration requires the exact ignored source/release files at recorded hashes; an API key or a fresh public download does not reconstruct manual adoption or a historical API response.

The default cached presentation primarily describes selection, trait/evidence coverage and historical exploratory classifiers. It is not automatically the complete current biological-group, binding and model-validation story. The 30 November focused delivery adds that synthesis without rewriting every notebook.

### 13.2 Exact setup and offline checks

Run from the repository root:

```bash
uv sync --project pipeline --locked
uv sync --project analysis --locked

UV_CACHE_DIR=analysis/.uv-cache uv run --project pipeline --locked --offline pytest pipeline/tests -q
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline pytest analysis/tests -q
UV_CACHE_DIR=analysis/.uv-cache uv run --project pipeline --locked --offline ruff check pipeline
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline ruff check analysis
git diff --check
```

The full suites were rerun for this review on 1 December: **1,078 pipeline tests and 521 analysis tests passed**. Both full component Ruff checks passed. Whitespace, Markdown structure and local links are checked with the final document. Passing tests verifies implemented software contracts, not the validity of every paper or a biological discovery claim.

### 13.3 Scientific build commands and prerequisites

The following commands illustrate maintained interfaces against existing exact inputs. Use fresh output directories and inspect each workflow's `--help` and owning contract for optional policies. They are not a substitute for restoring the source manifest and scientific data.

**Rebuild cached trait/evidence analysis:**

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/rebuild.py \
  --source experiments/data --output analysis/outputs/REVIEW-CACHED-NEW
```

**Publish reviewed plant evidence:**

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/plant_evidence_release.py \
  REVIEW_JSON SNAPSHOT_ROOT FRESH_RELEASE
```

**Evaluate protected quantitative tasks:**

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/plant_response_benchmarks.py \
  --release REVIEWED_RELEASE --medium 'filter paper' --family germination_emergence \
  --dose-axis mass_per_volume --output FRESH_BENCHMARK
```

**Build the current matched development panel:**

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/screening_panel.py \
  --release experiments/allelopathy-model-evidence-2026-11-25/angelini-release-v1 \
  --reviews analysis/resources/plant_angelini_selectivity_v1.json \
  --output experiments/REVIEW-SCREENING-NEW
```

**Rebuild the bounded synthesis without retrieval or fitting:**

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/goal_week.py \
  --output analysis/outputs/REVIEW-GOAL-WEEK-NEW
python3 analysis/outputs/REVIEW-GOAL-WEEK-NEW/verify_package.py \
  analysis/outputs/REVIEW-GOAL-WEEK-NEW
```

`goal_week.py` pins selected source manifests, scientific inputs and products, rebases historical repository paths through `--input-root`, and records historical code/lock drift. Rebuilding evidence integration reuses fitted historical diagnostics rather than refitting all models. Commands for fitting models, acquiring sources, oral agreement, lineage checks and binding remain in the linked workflow contracts. Do not treat every historical command as a supported clean-clone bootstrap.

### 13.4 Integrity checks for this review

The current review rehashed **449 product declarations across 50 selected local manifests**, including the principal current cohorts, model comparisons, source audits, imported additional endpoints, binding and final synthesis. All declared products in that selected check matched. The release register below identifies exactly which bundles were checked. Some declarations refer to copied or overlapping bytes; this is not 449 independent datasets or scientific confirmations.

This is a selected product-integrity check, not a recursive re-adjudication of all source reports or a rehash of every file in the workspace. The earlier goal-week build additionally verified 184 consumed input files against its own integration requirements. Its independent rebuild reproduced 67 unrendered products and its manifest byte for byte, and the isolated ZIP verification passed 89 product hashes. Those are dated delivery checks, not a claim that all historical models were freshly trained during this review.

Frozen manifests use different forms, including `products`, `output_hashes` and `outputs`, and some record absolute paths. Product bytes can remain valid while current generator code or a lock differs from the original run. Preserve old manifests and report drift; do not rewrite them to make provenance look current.

### 13.5 Access, licensing and preservation

Live PubChem/ChEMBL acquisition uses network access; CompTox requires credentials. Literature acquisition supports bounded PubMed/Europe PMC searches, versioned open JATS/supplements, checksum and identity checks, cache replay and failure ledgers. Successful acquisition is a review input, not automatic scientific admission. API keys and `.env` values do not belong in artifacts.

Raw provider snapshots, reviewed workbooks, manual decisions and primary papers are scientific inputs rather than disposable caches. Source-specific rights govern redistribution; retaining a lawful local copy does not authorize publishing it. The final derived handoff excludes primary papers, raw provider workbooks and private notes, while preserving references, hashes and access instructions. This Markdown review creates no new PDF or public upload.

The historical same-disk preservation archive and Git bundle were verified at their checkpoint. They are not an off-device backup or a new backup performed for this review. No verified shared download location or complete clean-clone real-data bootstrap is documented. The tracked legacy `notes/notebooks/findings.py` remains a housekeeping issue; unique evidence should not be removed merely to enforce an ignore convention.

## 14. Assessment against the goals and next work

### 14.1 Goal readiness

| Goal | Supported now | Missing for a stronger scientific conclusion |
| --- | --- | --- |
| Compare natural/commercial chemistry | Exact-form descriptive cohorts, raw properties, group sizes and associated model weights | Representative sampling or matched designs for population/causal claims |
| Compare toxicity and historical bins | Large measured-provider oral cohort; explicit exact/bound bins; group denominators and source ranges | Original tested forms/study lineage and comparable independent natural/commercial support |
| Distinguish biological groups | Policy-specific human labels and a separate matched active/weak/crop-injury example set | Multiple independent same-protocol studies and new chemistry, including intermediate/weak responses |
| Characterize natural herbicidal compounds | Source-linked assays, held cards, exact-form occurrence follow-up and liabilities | Exposure-relevant crop tolerance and hazard requirements satisfied together |
| Characterize known binding | Two supported structural case studies with protein/ligand/source distinctions | Verified residue/sequence mapping, original occurrence, density where available, weed orthologs and compatible affinity data |
| Deliver research outputs | Verified local results package, figures, source map, workflows and presentation | Lawful collaborator data transfer and future independent scientific review/experiments |
| Nominate a safer bioherbicide | Useful review hypotheses and explicit hold reasons | Validated end-to-end rule, independent evaluation and experimental confirmation |

The completed preliminary package is a scientific progress result even with zero nominations. The D+ ensemble grade identifies the gap between that completed descriptive deliverable and the ultimate discovery/advancement claim.

### 14.2 Highest-value next work

1. **Increase independent matched plant support.** Acquire or generate the declared weed/crop dose series with measured weak, intermediate and strong responses. Check joint chemical–study connectivity before transcribing or commissioning large numbers of additional doses. Keep raw dish-level outcomes and authenticated exact material.
2. **Resolve decision-changing original toxicity records.** Recover Jenner compound rows/methods and the charged 245 mg/kg material; reconcile source mirrors, tested salt/form, vehicle, sex, observation window and dose basis before a new source admission or correction. Preserve the original benchmark.
3. **Improve aquatic comparability and uncertainty.** Recover original raw concentration/immobility data, fitted confidence limits, solvent controls and analytical exposure profiles. Expand across independent studies and chemistry without combining nominal, measured, renewal/static or chronic/acute endpoints.
4. **Specify the use and error priorities.** Review field formulation/exposure scenarios and numerical costs/thresholds on development evidence. Required crop-injury and hazard concerns should remain explicit rather than compensated by unrelated favorable scores.
5. **Freeze and test a complete selection rule.** Compare a simple baseline, best supported single endpoint models, oral agreement and evidence-first rules at equal review budgets. Establish applicability/calibration before one untouched evaluation with protected studies and chemistry. Report misses, coverage and workload together.
6. **Extend binding characterization in its own evidence lane.** Verify paper residue numbering against construct/author-chain mappings, inspect deposited density where available, recover functional-assay SI and solution species, and add compatible binding/functional assays with distinct endpoint types.

A bounded next-assay proposal already exists for thymol (active-response example), 1,8-cineole (weak-response comparator), carvacrol (crop-injury/aquatic-liability comparator), and exploratory acyclic chemistry such as pelargonic acid. It specifies authenticated lots, matched species water/vehicle controls, a dose series bracketing effects, independent dishes/runs and exposure verification. The example six-dose series and starting replication scheme are **unrun, unpowered and subject to laboratory feasibility/review**. Repeated laboratory runs do not themselves create new independent studies for the existing validation contract. No new lethal-dose experiments are proposed merely to repair database lineage.

### 14.3 Work that would add little without new evidence

More model families, neural embeddings, LLM/protein-language-model scores, speculative docking or broad all-endpoint retraining do not supply missing matched efficacy, original source lineage or exposure thresholds. They could be evaluated later on common protected cases, but they should not displace source verification and independent test design. A catalog hit, a high LD50 prediction and a binding structure cannot be combined into a validated safe-herbicide conclusion by increasing the number of votes.

## 15. Questions for scientific review

These are unresolved project decisions and evidence checks, not requests to authorize a new action in this document.

| Reviewer question | Evidence or decision needed |
| --- | --- |
| Is the frozen laboratory task the right immediate biological question? | Confirm species, developmental stage, endpoint, vehicle, time and dose axis before changing the protocol version |
| Which outcomes count as useful weed suppression and unacceptable crop injury? | Development-only rationale, raw replicate uncertainty and explicitly frozen operating rules |
| What exposure scenario should govern hazard acceptance? | Intended formulation/application, relevant routes/taxa and numerical requirements; acute oral bins alone are insufficient |
| Should the three new occurrence records be human-adopted? | Independent review of Table 1 identification, exact forms and source methods; retain the existing AI ledger/version |
| Can original oral source lineage and test materials be established? | Original compound rows/reports, counterions/purity, dose basis, sex/window and mirror reconciliation |
| Are all compared models evaluated on the same cases and protected groups? | Saved memberships, target equality, baseline matches and split audit; avoid mixing original and later folds |
| Are probability-like scores calibrated and applicable? | Development-frozen calibration/domain design and independently evaluated error/coverage; currently unresolved |
| Does a new paper add independent support? | Prospective joint-group audit and source-lineage review, not just a row-count increment |
| Are source effects being confused with biological effects? | Assay/vehicle/dose controls, study-transfer diagnostics and selected-cohort bias assessment |
| What does the binding evidence actually establish? | Correct inhibitor/cofactor, parent/product, target organism/host, construct/numbering, endpoint quantity and structural-data quality |
| Can a collaborator reproduce the exact scientific result? | Authorized ignored input transfer with hashes, matching code/locks or saved historical source, and explicit missing-release limitations |
| Which conclusions are ready to present? | Descriptive comparisons, source-supported case studies and failed/support-limited validation are supported; field safety/efficacy and qualified nominations are not |

## 16. Canonical release and source register

### 16.1 How to read the register

The following 50 manifests were present and their declared products were rehashed for this review. Links now open [byte-for-byte manifest copies](data/manifests/README.md) included in the repository. Their referenced scientific files remain in ignored directories and require the corresponding authorized data bundle. Product counts count manifest declarations, including repeated/copy declarations across releases. They establish byte integrity for the declared products, not original scientific authenticity or independence.

Namespace abbreviations:

| Namespace | Repository-relative base |
| --- | --- |
| A | `analysis/outputs/` |
| S | `experiments/data_acquisition/2026-11-17-data-sprint/` |
| E | `experiments/data_acquisition/2026-11-17-accepted-experiments/` |
| F | `experiments/data_acquisition/2026-11-17-review-followup/` |
| P | `experiments/plant-evidence-2026-11-17/` |
| L | `experiments/allelopathy-model-evidence-2026-11-25/` |
| W27 | `experiments/screening-panel-2026-11-27/` |
| W28 | `experiments/screening-panel-2026-11-28/` |
| B | `experiments/binding-pilot-2026-11-12/` |
| I | `experiments/import-expansion/` |
| T | `data_imports/` |

| Namespace | Release manifest | Verified product declarations |
| --- | --- | ---: |
| A | [structure-2026-10-28-stress-baseline](data/manifests/analysis__outputs__structure-2026-10-28-stress-baseline__manifest.json) | 6 |
| A | [ablations-fixed-2026-10-29-final](data/manifests/analysis__outputs__ablations-fixed-2026-10-29-final__manifest.json) | 5 |
| A | [ablations-nested-2026-10-29-final](data/manifests/analysis__outputs__ablations-nested-2026-10-29-final__manifest.json) | 5 |
| A | [human-review-adopted-2026-11-11-final](data/manifests/analysis__outputs__human-review-adopted-2026-11-11-final__manifest.json) | 22 |
| A | [reviewed-cohort-models-2026-11-11-final](data/manifests/analysis__outputs__reviewed-cohort-models-2026-11-11-final__manifest.json) | 6 |
| A | [human-reviewed-progress-2026-11-11-verified](data/manifests/analysis__outputs__human-reviewed-progress-2026-11-11-verified__manifest.json) | 11 |
| A | [weekly-toxicity-2026-11-10](data/manifests/analysis__outputs__weekly-toxicity-2026-11-10__manifest.json) | 7 |
| A | [ecotox-approved-comparison-2026-11-11-verified](data/manifests/analysis__outputs__ecotox-approved-comparison-2026-11-11-verified__manifest.json) | 10 |
| A | [separate-evidence-2026-11-12-v2](data/manifests/analysis__outputs__separate-evidence-2026-11-12-v2__manifest.json) | 22 |
| A | [separate-evidence-models-2026-11-12-v3](data/manifests/analysis__outputs__separate-evidence-models-2026-11-12-v3__manifest.json) | 18 |
| A | [separate-evidence-comparison-2026-11-12-v3](data/manifests/analysis__outputs__separate-evidence-comparison-2026-11-12-v3__manifest.json) | 14 |
| A | [binding-structural-pilot-2026-11-12-final](data/manifests/analysis__outputs__binding-structural-pilot-2026-11-12-final__manifest.json) | 3 |
| A | [goal-week-2026-11-30-v1](data/manifests/analysis__outputs__goal-week-2026-11-30-v1__manifest.json) | 89 |
| S | [npass-v3](data/manifests/experiments__data_acquisition__2026-11-17-data-sprint__npass-v3__manifest.json) | 9 |
| S | [coconut-v2](data/manifests/experiments__data_acquisition__2026-11-17-data-sprint__coconut-v2__manifest.json) | 7 |
| S | [toxval-v2](data/manifests/experiments__data_acquisition__2026-11-17-data-sprint__toxval-v2__manifest.json) | 7 |
| S | [npass-context-v1](data/manifests/experiments__data_acquisition__2026-11-17-data-sprint__npass-context-v1__manifest.json) | 6 |
| S | [plant-inventory-v2](data/manifests/experiments__data_acquisition__2026-11-17-data-sprint__plant-inventory-v2__manifest.json) | 4 |
| S | [catalog-cross-v1](data/manifests/experiments__data_acquisition__2026-11-17-data-sprint__catalog-cross-v1__manifest.json) | 1 |
| E | [plant-v5](data/manifests/experiments__data_acquisition__2026-11-17-accepted-experiments__plant-v5__manifest.json) | 4 |
| E | [plant-models-v5](data/manifests/experiments__data_acquisition__2026-11-17-accepted-experiments__plant-models-v5__manifest.json) | 9 |
| E | [toxicity-v2](data/manifests/experiments__data_acquisition__2026-11-17-accepted-experiments__toxicity-v2__manifest.json) | 12 |
| E | [toxicity-models-v2](data/manifests/experiments__data_acquisition__2026-11-17-accepted-experiments__toxicity-models-v2__manifest.json) | 9 |
| E | [uncertainty-v2](data/manifests/experiments__data_acquisition__2026-11-17-accepted-experiments__uncertainty-v2__manifest.json) | 2 |
| E | [integrated-screen-v5](data/manifests/experiments__data_acquisition__2026-11-17-accepted-experiments__integrated-screen-v5__manifest.json) | 6 |
| F | [pilot-v2](data/manifests/experiments__data_acquisition__2026-11-17-review-followup__pilot-v2__manifest.json) | 19 |
| P | [experiments-v3](data/manifests/experiments__plant-evidence-2026-11-17__experiments-v3__manifest.json) | 21 |
| P | [assay-regression-v1](data/manifests/experiments__plant-evidence-2026-11-17__assay-regression-v1__manifest.json) | 5 |
| L | [plant-release-v1](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__plant-release-v1__manifest.json) | 5 |
| L | [angelini-release-v1](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__angelini-release-v1__manifest.json) | 5 |
| L | [angelini-benchmark-v1](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__angelini-benchmark-v1__manifest.json) | 5 |
| L | [carvacrol-release-v2](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__carvacrol-release-v2__manifest.json) | 5 |
| L | [carvacrol-benchmark-v2](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__carvacrol-benchmark-v2__manifest.json) | 5 |
| L | [momilactone-plant-v2](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__momilactone-plant-v2__manifest.json) | 5 |
| L | [momilactone-germination-v1](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__momilactone-germination-v1__manifest.json) | 5 |
| L | [daphnia-transfer-v2](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__daphnia-transfer-v2__manifest.json) | 7 |
| L | [daphnia-transfer-citations-v1](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__daphnia-transfer-citations-v1__manifest.json) | 7 |
| L | [daphnia-probe-v2](data/manifests/experiments__allelopathy-model-evidence-2026-11-25__daphnia-probe-v2__manifest.json) | 4 |
| W27 | [panel-v2](data/manifests/experiments__screening-panel-2026-11-27__panel-v2__manifest.json) | 7 |
| W28 | [cards-oral-v1](data/manifests/experiments__screening-panel-2026-11-28__cards-oral-v1__manifest.json) | 1 |
| W28 | [oral-fingerprint-v2](data/manifests/experiments__screening-panel-2026-11-28__oral-fingerprint-v2__manifest.json) | 6 |
| W28 | [oral-agreement-v2](data/manifests/experiments__screening-panel-2026-11-28__oral-agreement-v2__manifest.json) | 5 |
| W28 | [oral-lineage-v2](data/manifests/experiments__screening-panel-2026-11-28__oral-lineage-v2__manifest.json) | 5 |
| B | [curation-v1](data/manifests/experiments__binding-pilot-2026-11-12__curation-v1__manifest.json) | 4 |
| B | [figures-v1](data/manifests/experiments__binding-pilot-2026-11-12__figures-v1__manifest.json) | 1 |
| I | [other-toxicity-endpoints-v2](data/manifests/experiments__import-expansion__other-toxicity-endpoints-v2__manifest.json) | 8 |
| I | [nice-assay-model-v2](data/manifests/experiments__import-expansion__nice-assay-model-v2__manifest.json) | 5 |
| I | [npass-label-trusted-v2](data/manifests/experiments__import-expansion__npass-label-trusted-v2__manifest.json) | 7 |
| I | [catalog-joint-diagnostics-v1](data/manifests/experiments__import-expansion__catalog-joint-diagnostics-v1__manifest.json) | 4 |
| T | [plant-v5](data/manifests/data_imports__plant-v5__manifest.json) | 4 |
| **Total** | **50 selected manifests** | **449** |

### 16.2 Local raw import holdings

The local NICE directory has these fourteen source files, in addition to its provider-description Markdown. Only filtered subsets feed the models described above.

| File | Current role |
| --- | --- |
| `acute_oral.xlsx` | Frozen measured oral cohort, native source-cell review |
| `acute_dermal.xlsx` | Additional dermal source inventory; filtered target release preserves its actual source provenance |
| `acute_inhalation.xlsx` | Filtered 4 h rat inhalation target |
| `eye_irritation.xlsx` | Filtered rabbit irritation target |
| `skin_irritation.xlsx` | Filtered EpiDerm target |
| `skin_sensitization.xlsx` | Filtered human and LLNA tasks |
| `cancer.xlsx` | Filtered bacterial mutagenicity and rat feed bioassay tasks |
| `endocrine.xlsx` | Hershberger task and unsupported AR-agonist task |
| `dart.xlsx` | Filtered rat/rabbit oral fetal-malformation LOEL tasks |
| `cHTS_AllDownloadFiles.zip` | Assay-call/coverage features with QC and interference exclusions |
| `adme_parameters.xlsx` | Available source inventory; not an adopted ADME screening model in this review |
| `Exposure_Predictions.xlsx` | Available predicted exposure data; not measured risk qualification |
| `functional_use.xlsx` | Available functional-use source inventory; not an efficacy target |
| `ChemicalTaxonomies.zip` | Available structural taxonomy; not independent activity/occurrence evidence |

The NPASS directory holds eleven raw exports: `NPASS3.0_naturalproducts_generalinfo.txt`, `NPASS3.0_naturalproducts_structure.txt`, `NPASS3.0_naturalproducts_species_pair.txt`, `NPASS3.0_activities.txt`, `NPASS3.0_target.txt`, `NPASS3.0_species_info.txt`, `NPASS3.0_toxicity.txt`, and Coculture, Elicitation, Engineer and Symbiont TSVs. Special production-context exports should not be collapsed into unqualified wild natural occurrence. Source metadata/descriptions and versioned transformations retain their distinct scope.

`data_imports/plant-v5/` contains the current training CSV, source-yield CSV, compressed observation audit and manifest. `data_imports/structural_features.parquet` is an imported feature inventory. The external-evidence source root retains the OPERA ZIP, oral workbook/JSON, metadata/licensing, CATMoS article, stored TEST source context and a held 13,680-row author aggregation. The latter's pLD50 scale and source mixture remain unqualified; it is not automatically another experimental cohort.

### 16.3 Primary source and workflow reading list

Per-observation citations, raw locators, source digests and qualifiers remain in the corresponding release/audit tables. The following are principal experimental anchors and review entry points, not an assertion that every database reference has been independently adjudicated.

| Source | Role |
| --- | --- |
| [Angelini 2003, 10.1021/jf0210728](https://doi.org/10.1021/jf0210728) | Current matched germination, species-transfer panel and separate oil-component occurrence follow-up |
| [De Martino 2010, 10.3390/molecules15096630](https://doi.org/10.3390/molecules15096630) | Monoterpene root/germination tables; different task from the frozen Angelini pair |
| [2012 flavonoid primary paper, PMC3382788](https://pmc.ncbi.nlm.nih.gov/articles/PMC3382788/) | Continuous 324-row source and overlapping binary flavonoid subset |
| [Eugenol study, 10.3390/plants11233384](https://doi.org/10.3390/plants11233384) | Crop/weedy-rice source, dose-dependent contrasts and historical expansion |
| [Coumarin study, 10.3390/plants9040533](https://doi.org/10.3390/plants9040533) | Source-coded synthesized series and dose curves |
| [Cuscuta study, 10.3390/agriculture12101746](https://doi.org/10.3390/agriculture12101746) | Five exact primary growth-inhibition observations with unresolved sample mapping |
| [Phenolic callus study, 10.3390/plants8070233](https://doi.org/10.3390/plants8070233) | Separate callus fresh-weight task |
| [Carvacrol study, 10.3390/molecules25122832](https://doi.org/10.3390/molecules25122832) | Saturated sealed-dish weed germination series |
| [Rice-husk isolate study, PMC6631820](https://pmc.ncbi.nlm.nih.gov/articles/PMC6631820/) | Fixed dry-disc-load contrasts, separate media and form holds |
| [Yammine aquatic source, 10.1016/j.foodcont.2022.109317](https://doi.org/10.1016/j.foodcont.2022.109317) | Free thymol/carvacrol nominal Daphnia external evidence |
| [EFSA carvacrol summary, 10.2903/j.efsa.2020.6070](https://doi.org/10.2903/j.efsa.2020.6070) | Separate acute, chronic and other-taxon regulatory evidence/holds |
| [Küster external evaluation, 10.14324/111.444/ucloe.3037](https://doi.org/10.14324/111.444/ucloe.3037) | Five-compound conventional Daphnia test arm |
| [Fluorene source, 10.1520/STP35258S](https://doi.org/10.1520/STP35258S) | Citation-backed one-series aquatic expansion |
| [Gorzinski 1987, 10.1016/0272-0590(87)90025-X](https://doi.org/10.1016/0272-0590(87)90025-X) | 2,4-D material/acid-equivalent, sex and acute/subchronic source reconciliation |
| [Jenner 1964, 10.1016/S0015-6264(64)80192-9](https://doi.org/10.1016/S0015-6264(64)80192-9) | Precise original-report access lead for thymol/carvacrol; compound rows not recovered |
| [Tentoxin primary source, 10.1073/pnas.052546099](https://doi.org/10.1073/pnas.052546099) | 1KMH structural case study |
| [Cornexistin primary source, 10.1002/chem.202300199](https://doi.org/10.1002/chem.202300199) | 8CI0/UP0 structural and functional-assay case study |

Maintained navigation: [documentation index](README.md), [frozen result inventory](results.md), [data/provenance guide](data.md), [model status inventory](../analysis/docs/model-screening-status-2026-11-27.md), [source-first data sprint](../analysis/docs/data-sprint-2026-11-17.md), [human review](../analysis/docs/human-review.md), [latest delivery](../analysis/docs/goal-week-results-2026-11-30.md), and [binding evidence](../analysis/docs/binding-evidence.md).
