# Tier A/B additions to the two membership models

The user selected `data_imports/model_additions_tier_a_b/` for model addition.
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
PRIOR=experiments/data_acquisition/allelochemical-classification-2026-12-02/review-reconciliation-v4
OLD_LABELS=experiments/data_acquisition/allelochemical-classification-2026-12-02/reconciled-labels-v1
POLICY=analysis/resources/allelochemical_classification_policy_v2.json
export UV_CACHE_DIR=analysis/.uv-cache
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
uv run --project analysis --locked --offline python analysis/allelochemical_additions.py data_imports/model_additions_tier_a_b "$PRIOR" "$BASE/reconciliation" --reviewed-at 2026-12-02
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
