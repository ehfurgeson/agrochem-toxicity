# Tier A/B additions to the two membership models

Navigation: [December research map](ensemble-results-2026-12-02.md) ·
[Release access and availability](../../docs/data/README.md).

The [current expansion tracker](model1-data-expansion-progress.md) records Model 1's
eligible additions, including the initial 79 positives / 89 comparators before
later source imports. Earlier performance-gated decisions are superseded.
The dated Tier A/B release and Model 2 results below remain frozen.

The original refit used the user-selected `data_imports/model_additions_tier_a_b/`
bundle. In the working checkout the verified dossier is available at
`automated_data/model_additions_tier_a_b/` and can be passed directly to the importer.
The importer verifies all 185 declared file hashes, all 29 source-XML hashes and
schema/source-grounding validation. It reconciles 77 dossiers containing 265
origin claims and 417 effect observations. Input code is read as provenance and
never executed. Original dossiers, prior labels, scientific holds and historical
model releases remain unchanged.

A/B is the user's dossier-selection tier, not the binary classifier target or
the policy P1/P2/P3 evidence tier. Individual source claims are interpreted under
the existing policy v2. A primary, exact-form natural occurrence plus supported
plant inhibition can supply P2. Fitted inhibitory potency stays potency; null,
stimulatory and nonplant observations remain in the ledger and do not manufacture
negative labels. Weakly supported inhibition remains P3 sensitivity evidence.
Missing duration alone does not reject a source-supported controlled inhibitory
response: unknown duration stays unknown, while the source control, dose, replication
and uncertainty are retained. Inhibition need not exceed 40%. Original analytical
and plant-study lineages are protected even when a particular
claim does not create a positive target. Shared secondary documentation retains
its separate ascertainment role.

Identity handling reuses the repository's structure processor and maintained
exact-name mappings. A matching full key is necessary; a lookup alone cannot pick
an enantiomer from a generic source name. Explicit stereochemical names and pinned
conventional natural-product forms retain their provenance and assumptions. The
import is not independent spectral/chemical re-identification. Missing structures,
unspecified stereochemistry and unsupported selected stereoisomers have specific
holds instead of being assigned proxy structures or parent molecules.

## Reconciled additions

| Disposition | Dossiers |
|---|---:|
| New strict-policy positives | 24 |
| Reinforce existing positives | 14 |
| Sensitivity-only support | 1 |
| Retained without a new training target | 1 |
| Held for exact identity | 37 |

The identity holds comprise 17 missing structures, 10 structures with unresolved
stereochemistry, and 10 selected stereoisomers not resolved by the source name.
All 77 dossiers and 682 claims are retained in the audit. The unchanged main
policy now yields **77 positives / 60 negatives for model 1** and **77 positives /
189 negatives for model 2**. Four prior natural comparators receive positive
precedence. Comparator ascertainment is refreshed on the combined repository
corpus, with old searches retained alongside it; it remains repository-only.

The new positive targets are (3R,4R,6S)-3,6-dihydroxy-1-menthene,
11-hydroxyvalenc-1(10)-en-2-one, 2-methoxy-1,4-naphthoquinone,
(E)-2-Hexenal, 1-Hexanol, D-limonene, diallyl sulfide, hexanal, L-fenchone,
medicagenic acid, palmitic acid, phthalic acid, protocatechuic acid,
stearic acid, carnosic acid, p-anisic acid, rosmarinic acid, γ-terpinene,
acetic acid, butyl palmitate, dibutyl phthalate, heneicosane, hexadecane and
pentadecane.
The release's exact-key compound audit governs the list and any overlap.

## Rebuild commands

Run from the repository root in the locked environment. Choose a fresh `BASE`.
All real input/output bundles remain ignored and local. No retrieval credentials
or network requests are needed.

```bash
BASE=experiments/data_acquisition/allelochemical-classification-2026-12-02/NEW_TIER_AB_RUN
BUNDLE=automated_data/model_additions_tier_a_b
PRIOR=experiments/data_acquisition/allelochemical-classification-2026-12-02/review-reconciliation-v4
OLD_LABELS=experiments/data_acquisition/allelochemical-classification-2026-12-02/reconciled-labels-v1
POLICY=analysis/resources/allelochemical_classification_policy_v2.json
export UV_CACHE_DIR=analysis/.uv-cache
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
uv run --project analysis --locked --offline python analysis/allelochemical_additions.py "$BUNDLE" "$PRIOR" "$BASE/reconciliation" --reviewed-at 2026-12-02
uv run --project analysis --locked --offline python analysis/allelochemical_labels.py "$BASE/reconciliation/candidate_evidence.json" "$BASE/labels" --policy "$POLICY"
uv run --project analysis --locked --offline python analysis/allelochemical_validation.py "$BASE/labels" "$BASE/validation"
uv run --project analysis --locked --offline python analysis/allelochemical_models.py "$BASE/labels" "$BASE/validation" "$BASE/primary-joint"
uv run --project analysis --locked --offline python analysis/allelochemical_models.py "$BASE/labels" "$BASE/validation" "$BASE/chemistry" --protocol chemistry --no-nested
uv run --project analysis --locked --offline python analysis/allelochemical_sensitivity.py "$BASE/labels" "$BASE/validation" "$BASE/sensitivity"
uv run --project analysis --locked --offline python analysis/allelochemical_addition_comparison.py "$OLD_LABELS" "$BASE/labels" "$BASE/validation" "$BASE/membership-comparison"
uv run --project analysis --locked --offline python analysis/allelochemical_development_report.py "$BASE/labels" "$BASE/validation" "$BASE/primary-joint" "$BASE/chemistry" "$BASE/sensitivity" "$BASE/report" --additions-reconciliation "$BASE/reconciliation" --training-comparison "$BASE/membership-comparison"
```

The optional training-membership comparison uses identical expanded protected
folds and current corrected training labels in both conditions. Only training
membership differs. Evaluation uses shared cases with unchanged reference labels
(113 commercial-task cases and 242 natural-task cases). It isolates the effect of
additional membership and does not conflate label correction with model improvement.
It retains all seven fixed baseline profiles and risk–coverage rules.

Final local release:
`experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4/`.
The current report is `report/report.md`. Per-task research artifacts and their
exact training memberships are in `primary-joint/`. Addition dispositions, native
claims and retained source references are in `reconciliation/`. Earlier v1/v2
import passes and the first development report remain unchanged.

## Updated development results

Both tasks were refitted with the existing 20-profile, nested five-fold procedure,
including calibration, applicability diagnostics, policy sensitivities and the
all-sources transfer stress. Source-aware positive components now number 20 in
the primary-joint design, 45 for chemistry alone, and four in the all-sources
design. New original-study links can merge previously separate groups; counts
must be recomputed rather than adding the dossiers to old frozen folds.
These are graph components, not certified independent experiments.

| Quantity | Model 1 | Model 2 |
|---|---:|---:|
| Current development candidate | Balanced combined logistic, C=1 | Tanimoto k=5 |
| Nested selector macro-F1 | 0.891 | 0.729 |
| Nested selector AUROC | 0.988 | 0.787 |
| Nested screen-negative cases | 47 / 137 | 171 / 266 |
| Negative-screening coverage | 34.3% | 64.3% |
| False omissions | 2 | 19 |
| Observed FOR | 4.3% | 11.1% |
| Descriptive upper FOR bound | 12.8% | 15.9% |
| Allelochemical retention | 97.4% | 75.3% |
| Independent qualification | NOT_RUN | NOT_RUN |

The nested selector assesses model/rule selection and can use different profiles
in each outer fold; it is not a performance estimate of one final frozen rule.
No deployment or independent 5% FOR claim is established. The natural-comparator
screening rule also exceeds 5% **observed** FOR on this expanded development
cohort. Adding supported compounds exposes a harder classification problem and
does not guarantee uniformly better performance.

Matched evaluation helps distinguish added training support from cohort changes.
On the 242 unchanged natural-task evaluation cases, the fixed k=3 neighbor
baseline improves macro-F1 from 0.741 to 0.776 and the fingerprint forest with
minimum leaf size 3 from 0.553 to 0.612. Commercial-task combined logistic C=1
instead changes from 0.892 to 0.874 on its 113 shared cases. All seven canonical
profiles, including regressions, are retained. Both conditions use corrected
current labels and identical new protected folds; these are exploratory paired
membership comparisons, not comparisons to historical scores on different folds.

The report retains all searched rules, calibration and domain results, conditional
group uncertainty, 16 figures and source-linked review priorities. All supplied
and inspected cases remain development evidence; qualification attempts consumed
remain zero.

Verification passed 1,078 pipeline tests, 655 analysis tests and both Ruff checks.
All 185 supplied file hashes, release input/product/lockfile hashes and final
candidate artifact hashes were checked. The final report code hashes match the
current code; historical release products verify unchanged. All 417 native effect
values and units were checked against the original claim JSON. Sixteen rendered
figures were visually inspected. No source bundle, accepted historical label,
dependency lockfile or frozen output was edited, and no remote push was made.

## Later Model 1 expansion comparisons

`allelochemical_expansion_comparison.py PREVIOUS_LABELS EXPANDED_LABELS
ORIGINAL_VALIDATION NEW_OUTPUT` keeps the original development evaluation cases
and their original folds. Run it in the same locked offline analysis environment.
It fits only Model 1 and uses the seven existing canonical fixed profiles, with
raw scores and unchanged feature processing. New compounds contribute to training
only. Shared cases whose reference target changes are excluded from paired
evaluation; both training conditions use the current corrected labels.
`--include-profile PROFILE` adds an existing prespecified profile to the seven
canonical baselines; the commercial-reference batch includes the already selected
`lr-combined-balanced` candidate this way, without a new profile search.

For later batches, pass `--evaluation-labels ORIGINAL_LABELS` with the original
validation release. `PREVIOUS_LABELS` may then include earlier accepted additions
that have no evaluation fold. Those additions remain in baseline training wherever
expanded-component protection permits; they never acquire a new evaluation role.
Both conditions are evaluated only on the unchanged original reference cases.
Omitting this option preserves the first-batch behavior and rejects missing folds.

The command recomputes transitive primary-joint chemistry/study components on the
expanded evidence. Every original fold member, including members outside Model 1,
protects its entire expanded component. If a new link bridges original folds,
connected old training cases are removed in both conditions. Original evaluation
cases never move to another fold, and linked additions never train against them.
Missing old identities, missing folds, duplicate keys and inadequate training-class
support fail explicitly. A row-level training/evaluation audit records exclusions.

Each profile's screening rule is selected using only baseline out-of-fold scores
and is then held fixed for expansion. This is an exploratory paired membership
diagnostic, without new profile selection, calibration or automatic promotion.
Development rule searches and their pointwise confidence bounds cannot establish
independent qualification. The older membership comparison above remains the
historical expanded-fold analysis; its folds are not substituted for this fixed
evaluation protocol.
