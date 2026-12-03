# From exact structures to a research review queue — 2 December 2026

The two membership classifiers, endpoint-specific hazard models and quantitative
plant path answer different questions. Their results can guide evidence review;
independent qualification remains unrun and no new compound is nominated.
[Explore the tables](../../docs/data/README.md) ·
[Reproduce an offline count](../../docs/data/example/README.md) ·
[Implementation and verification](ensemble-implementation-2026-12-02.md).

```mermaid
flowchart LR
    S[Exact structure plus source-linked evidence] --> A[Membership vs commercial and natural comparators]
    S --> B[Oral, aquatic and other endpoint hazards]
    S --> C[Plant response at declared dose and context]
    A --> R[Compound card: evidence, predictions, uncertainty and missing axes]
    B --> R
    C --> R
    R --> Q[Exploratory evidence-review queue]
    Q --> X[Independent experiments and qualification]
```

The [claim index](../../docs/data/claims.csv) records the release, file, filter,
denominator, split and evidence role behind the main numbers below. Open its
[model registry](../../docs/data/models.csv) to locate prediction tables,
features, memberships and no-fit records. Local full-table access requires an
authorized bundle; the small attributed source example is included in a clone.

## Do the two membership tasks find the same kind of evidence?

| Development quantity | Commercial-comparator task | Natural-comparator task |
| --- | ---: | ---: |
| Exact-form positives / task comparators | 77 / 60 | 77 / 189 |
| Nested selector macro-F1 | 0.891 | 0.729 |
| Nested selector AUROC | 0.988 | 0.787 |
| False omissions / screen-negative cases | 2 / 47 | 19 / 171 |
| Independent qualification | NOT_RUN | NOT_RUN |

These are the Tier A/B v4 cohorts, not the historical 53-positive cohorts. The
same positives enter both tasks; the comparator populations differ. Dietary N2
membership does not establish universal benignity, and tested-low N3 evidence
has an assay context. Among the 189 natural-task comparators, 188 have the N2
route and one the N3 route; these task-specific counts differ from all
source-ledger tier counts. Both routes remain separate in the label and evidence
ledgers. Model probabilities cannot be treated as independent or multiplied.

The nested selector can choose different profiles and rules in each outer fold.
Its scores do not evaluate the final full-cohort candidate on new chemistry.
The natural task's 19 omissions among 171 screen-negative cases give an observed
11.1% false-omission rate, not an independently qualified exclusion rule.
See [the release and exact reproduction recipe](allelochemical-tier-ab-additions.md).

## What do the hazard estimates mean?

Rat acute oral LD50 and static 48 h Daphnia immobilization EC50 are separate
adverse-effect endpoints. Higher comparable values mean lower potency for that
effect. Display log-space metrics with their units; individual predictions can
be back-transformed as `10**value`. Oral mg/kg, aquatic mg/L, inhalation mg/L,
dermal mg/kg, LLNA percent and repeated-dose LOEL mg/kg/day cannot be pooled.
Binary irritation or mutagenicity calls stay binary alerts.

| Held-out development comparison | Cohort / split | MAE in log10 native units |
| --- | --- | ---: |
| Oral training median | 4,234 exact frozen-A structures; chemical folds | 0.6494 |
| Oral descriptor forest | Same cases/folds | 0.6336 |
| Oral Morgan ridge | Same cases/folds | 0.5960 |
| Daphnia nominal median | 45 series / 44 structures / 14 study labels; joint folds | 1.4760 |
| Daphnia nominal forest | Same series/folds | 1.0691 |
| Daphnia external-study median | 5 observations / one held-out study | 1.0065 |
| Daphnia external-study forest | Same observations | 1.1140 |

Oral chemistry folds have large groups and unresolved original-study lineage.
Aquatic nominal and measured concentrations remain different cohorts; the external
study diagnostic does not establish general superiority. Favorable oral scores
supply no evidence about missing aquatic or other hazards. Sources and limits:
[oral and panel protocol](screening-panel.md),
[aquatic/model inventory](model-screening-status-2026-11-27.md),
[other-endpoint registry](../../docs/data/models.csv).

## Does combining models help within a task?

The new [fixed comparison configuration](../../docs/data/ensemble-comparisons.json)
compares a simple equal mean against both components on common saved development
cases. Classifier inputs use their existing within-fold sigmoid calibrations;
threshold 0.5 is a fixed diagnostic, distinct from the nested screening rule.
No new weights, calibration, operating rule or predictor is fitted or promoted.

| Task | Left component | Right component | Equal mean | Common / eligible |
| --- | ---: | ---: | ---: | ---: |
| Commercial membership, macro-F1 | 0.9241 | 0.7368 | 0.9089 | 135 / 137 |
| Natural membership, macro-F1 | 0.7316 | 0.7476 | 0.7259 | 266 / 266 |
| Rat oral MAE, log10(mg/kg) | 0.6336 | 0.5960 | 0.5802 | 4,234 / 4,234 |
| Daphnia nominal joint MAE, log10(mg/L) | 1.0691 | 1.2728 | 0.9567 | 45 / 45 |

The classifier components are combined balanced logistic and k=5 Tanimoto; the
oral components are descriptor forest and Morgan ridge; aquatic components are
forest/logP and ridge/logP. Every value is in
[ensemble-metrics.csv](../../docs/data/ensemble-metrics.csv), with paired-source
manifests and residual dependence in
[ensemble-comparison.json](../../docs/data/ensemble-comparison.json).
Missing component scores abstain rather than become negatives. The oral
mean-minus-Morgan conditional 95% group interval is −0.0421 to +0.0005 log units;
the Daphnia mean-minus-forest interval also crosses zero. Daphnia resampling uses
whole saved joint folds, a coarse conservative grouping. These retrospective
conditional intervals do not account for retraining or selection uncertainty.
The means have not earned use as independently tested frozen catalog models.

## Which plant quantities are actually available?

The corrected ECOTOX v8 inventory has 486 retained provider observations over
224 native contexts; none has five proxy joint groups. Primary methods, tested
forms and original-study lineage remain holds. Result 2063905 stays held. These
provider observations are not a newly admitted primary training cohort.

Pulegone Table 2 contains 18 slots: 16 fitted IC50s in mg/L and two absent cells.
Those potencies add zero dose-level response training rows. In contrast, the
historical eugenol release retains 18 germination ratios with a shared-panel
control assumption. A fresh strict-v2 publication holds its blank review decisions
and returns a reasoned no-fit inventory. Old accepted views remain unchanged.

The common strict context includes species/cultivar, tissue, medium, vehicle,
control basis, exact duration, native response basis and dose units. Dose is a
predictor within that declared context. The strict benchmark compares median,
dose-only, chemistry-only and chemistry-plus-dose profiles under frozen
chemistry, study or joint splits; insufficient independent support stops fitting.
[Plant workflow](plant-response-modeling.md) · [worked trace](ensemble-trace-2026-12-02.md).

## Why does a promising card stay held?

The existing barnyardgrass/radish panel has three compound contrasts from one
study and cannot support a five-fold joint comparison. The oral-linked cards
remain held under a draft protocol with unresolved numerical hazard thresholds
and no independently qualified models. The synthetic integration example makes
these failure modes directly inspectable: missing natural-comparator and aquatic
scores survive as unknown axes, and an adverse measurement survives beside a
favorable prediction. It has zero qualified cards. Synthetic selection is not a
scientific nomination or a run of the real catalog.

[Open the cards](../../docs/data/example/candidate_cards.json) and
[their measured evidence](../../docs/data/example/observations.csv).
The integration adapter retains observations separately, checks task units and
join cardinality, preserves invalid native catalog IDs, and ranks comparable
complete profiles by Pareto fronts with a fixed budget and deterministic key
ordering. It exports evidence-review decisions only. Qualification needs a
declared scenario, acceptable crop injury, required exposure/hazard thresholds,
false-omission tolerance, protected independent cohort and experimental budget.

## Historical appendix

The November [presentation and claim index](goal-week-results-2026-11-30.md),
selection/availability classifiers and [binding case studies](binding-evidence.md)
remain separate historical questions. The old multi-catalog diagnostic is not a
COCONUT run of the current three-path ensemble. Its files and downstream counts
have distinct denominators and some unrecovered dependencies. The presentation
plan's 166 count differs from the current historical joint manifest's 167;
neither is reused here as a current candidate count. Recover the exact generator,
filter and upstreams before reconciling that discrepancy. No historical manifest
or denominator was edited to force agreement.
