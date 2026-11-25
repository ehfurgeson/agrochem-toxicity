# Allelopathy model evidence — 2026-11-25

## Branch review

`feat/plant-response-expansion` started this pass at `85b1794`, aligned with its
local remote-tracking ref. Its [last benchmark](plant-response-modeling.md)
reports 419 admitted observations over 17 tasks, but the five-fold joint
study/scaffold split was infeasible (only three connected groups). On held-out
studies, the shared root-length model did not beat the best simple baseline for
cultivated radish (21.90 vs 21.69 percentage-point MAE) or garden cress (28.29 vs
22.60). The referenced November 23 release outputs and its pilot/biochar inputs
were not present in this checkout; these are reported results, not reruns.

The objective here is weed suppression at a dose that spares the crop, with
separate, exposure-relevant evidence of low effects on non-target organisms.
More dose rows from one paper do not add independent studies; a missing hazard
endpoint is unknown, not low. No frozen model, threshold, or shortlist changed.

## New experimental evidence

The keyed PubMed discovery pass screened 69 distinct publications, retrieved 33
versioned PMC full texts and surfaced 18 candidate tables. Candidate detection
is heuristic: the admitted callus table needed explicit review even though it did
not trigger the heuristic. Offline replay made zero network requests and
reproduced the extracted-evidence SHA-256
`bee983629663b725048278fc0e9fd6777f96353ed29bc5ad1d604f9361fc0e61`.

| Model lane | What the new review contributes | Boundary |
| --- | --- | --- |
| Foliar root increment | 17 juglone contrasts, six species, [Topal et al., Table 1](https://avesis.yildiz.edu.tr/yayin/40433dc0-d1a2-42fe-a445-085f503860c4/herbicidal-effects-of-juglone-as-an-allelochemical/document.pdf) | Within-species, Tween-matched ratios in turf. Seed-grown crops and field-transplanted weeds do not form a strictly matched selectivity test. The lethal high-dose poppy cell is not a root length, and 0.57 mM is not tabulated. |
| Callus fresh weight | 34 contrasts for salicylic, syringic, vanillic and p-hydroxybenzoic acids in three weed species, [Ghimire et al., Table 3](https://doi.org/10.3390/plants8070233) | 40-day callus assay with a shared 2,4-D background, not seedling or whole-plant response. Held 18 cells with unresolved ferulic/p-coumaric stereochemistry and two additional syringic cells with discordant percentages. Printed percentages within 0.5 percentage points of treatment/control means were retained as reported. |
| Aquatic invertebrate immobilization | Pure eugenol 48 h EC50 0.14 mg/L (SEM 0.01, measured exposure), [Brinkmann et al.](https://doi.org/10.1021/acs.est.5c03624), checked against its [erratum](https://doi.org/10.1021/acs.est.5c11991) | Candidate for the project 48 h task after existing-label and lineage checks. An independent FDA study summary reports 0.74 mg/L; [Ferrando et al.](https://doi.org/10.3390/ijms25137069) reports a separate 24 h nominal assay. Do not average across duration, dosing basis, or formulation. |
| Other aquatic and microbial endpoints | 2-methoxy-1,4-naphthoquinone 48 h *D. magna* mortality and chronic size; eugenol bacterial bioluminescence; separate algal and fish effects from [FDA study summaries](https://animaldrugsatfda.fda.gov/adafda/app/search/public/document/downloadEA/5728) | [Diller et al.](https://doi.org/10.1002/ece3.8781) report 2-MNQ mortality as EC50; neither this nor chronic size is immobilization. Reproduction and algal fits beyond the highest tested doses are held, and the follow-up paper's repeated acute value is not counted again. FDA summaries stay distinct from reviewed primary reports. |
| Rat oral hazard | [Syringic acid](https://doi.org/10.1016/j.heliyon.2019.e02129) acute limit-test lower bound `>2000 mg/kg` (0/5 deaths at 14 days); [vanillic acid](https://doi.org/10.4274/tjps.galenos.2019.92678) reports zero observed deaths in a dose-selection test | Syringic acid is a censored candidate, not a regression target or an unambiguous label under the frozen rat bins. Vanillic's limit-test duration/sample size are unstated. The repeated-dose results are separate context, not LD50 or NOAEL; vanillic serum sodium fell in males. |

The plant publisher accepted **51 of 72** cells across five exact structures and
two source lineages. The standalone inventory finds nine species–endpoint tasks,
all `shared_only_exploratory`. Neither study adds a cultivated-radish or garden-cress
root assay. The hazard ledger contains **18** records over eight study lineages
(five primary papers and three experiments seen via a regulatory summary). Its
two `benchmark_candidate` rows are endpoint matches for possible future use,
not additions to frozen training tables. The rest are endpoint-specific evidence,
protocol context, regulatory summaries or explicit extrapolation holds.
The local reviewed aquatic tables show no prior full-key match for eugenol.
The accepted oral table already contains an exact eugenol LD50 (1,930 mg/kg),
but neither syringic nor vanillic acid is in its source-asserted or all-accepted
compound tables. The syringic bound does not upgrade its separate predicted
catalog value to an exact experimental label.

## What to test next

- **Vanillic and syringic acids:** Exact structure IDs join the new callus and rat
  records. Prioritize matched whole-plant weed/crop assays and aquatic endpoints
  before ranking them. The two rat studies are from the same research group and
  do not provide independent replication for either compound.
- **Eugenol:** Join the aquatic records to the branch's existing rice/weed paper
  by exact structure. Its rice root selectivity reverses with dose, and the aquatic
  results make it a useful hazard-positive comparator, not a low-toxicity lead.
- **Juglone and 2-MNQ:** Keep them separate. Retrieve the original juglone aquatic
  pH series ([PMID 17970515](https://pubmed.ncbi.nlm.nih.gov/17970515/)); hold the
  published 2-MNQ radish contrast with unmatched solvent and water controls.
- **Protected benchmarks:** Prioritize independent same-protocol radish/cress
  data with exact test substances and raw dose–control pairs. Hold sabinene until
  stereochemistry and the oil-versus-standard table label are resolved. Keep
  fitted IC50/I50 endpoints separate from individual dose responses. Assess root, shoot,
  germination and whole-plant biomass separately; on the hazard side, retain species,
  exposure route, time, effect, formulation and censoring. Use separate study and
  scaffold checks, plus a joint holdout when supported, before ranking compounds.

## Reproduction and files

The query, PDF transcription, review builder, and toxicity ledger are tracked.
Local snapshots and output bundles are under the ignored directory shown below.
Start with the configured NCBI credentials; adding `--offline` replays the
populated cache without network access. The juglone PDF must be beside the cache;
its public URL and expected hash are in the transcription. For the hazard audit,
verify local source files against [`allelopathy_hazard_sources_v1.json`](../resources/allelopathy_hazard_sources_v1.json),
including the publisher PDF for vanillic acid (PMC Cloud did not supply it).
Use a fresh output directory or filenames for each invocation.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py \
  --queries analysis/resources/allelopathy_model_queries_v1.json \
  --cache "$work/cache" --output "$work/acquisition-v5" --limit 20 --fulltext-limit 35
uv run --project analysis --locked python -X utf8 analysis/allelopathy_plant_review.py \
  "$work/acquisition-v5" "$work/juglone-foliar.pdf" "$work/plant-review-v1.json" "$work/plant-release-v1"
uv run --project analysis --locked python analysis/plant_task_inventory.py \
  --release "$work/plant-release-v1" --output "$work/plant-inventory-v1"
```
