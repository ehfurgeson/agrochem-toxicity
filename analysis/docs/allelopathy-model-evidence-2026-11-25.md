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

## Transfer follow-up

The [second keyed query profile](../resources/allelopathy_transfer_queries_v1.json)
screened 59 distinct publications, retrieved 29 open full texts and surfaced
34 candidate tables. Offline replay used no network requests and reproduced
the extract SHA-256
`88389e1f873601c5dbe5d1798443d79c3be77dbeaf19c9ff60d7be92e8a176a5`.
The [source decisions](../resources/allelopathy_transfer_source_review_v1.csv)
retain holds as well as a new evaluation source.

- [Khang et al., Table 3](https://www.academicoa.com/ILNS.58.1.pdf) reports
  barnyardgrass root inhibition and rice root stimulation for vanillic acid,
  but Methods give the three doses in mM and Table 3 in ppm. Those units imply
  very different exposures. Preserve the direction as a lead, not a dose or
  a ranked selectivity result. In another
  [weed seedling study](https://doi.org/10.3390/toxins14080561) the preparation
  example disagrees with the quoted nominal concentration; do not repair it by
  silently choosing a value. Request original treatment records before admission.
- [Hossen et al.](https://doi.org/10.3390/foods9111591) and
  [Rob et al.](https://doi.org/10.3390/plants9010102) offer garden-cress and
  Italian-ryegrass phenolic acid assays. Their tables supply fitted I50
  readouts, not exact per-dose growth means. Keep them separate from the root
  response model.
- The local EPA record for vanillic acid links to
  [Kamaya et al.](https://pubmed.ncbi.nlm.nih.gov/15722097/), not an independent
  confirmation. An available [syringic acid study](https://doi.org/10.3390/w11020236)
  uses *D. pulex* mortality and reports a 48 h LC50 outside the tested range;
  it does not fill the *D. magna* immobilization endpoint. The conventional
  arm of [Küster et al.](https://doi.org/10.14324/111.444/ucloe.3037) is a
  primary-source candidate for aquatic transfer testing: preserve it outside
  training and exclude its miniaturised arm and secondary database aggregates.
  The local September 2026 EPA bulk archive contains 5,118 native *D. magna*
  EC50/ITX/IMBL results before any duration, identity, concentration, or quality
  filters. The 3,511 results with a native duration of 48 h or 2 d are a
  preflight count, not an eligible training cohort.

**Plant transfer baseline.** Applied the existing fixed ridge/median comparison
to all 34 accepted callus rows (four compounds, one shared scaffold, one study).
Only leave-species-out ran. In *Chenopodium album*, shared and dose-only MAE
were 17.05 and 17.03 percentage points; in *Pinellia ternata*, shared and
context-only were 14.59 and 14.62; in *Portulaca oleracea*, shared trailed the
median, 20.39 vs 11.57. The benchmark supplies no evidence for adopting a
shared model. Its species holdout sees the same chemistry and same study during
training; it is not a scaffold or publication test. This argues for new
independent comparable data rather than more doses from the callus paper.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py \
  --queries analysis/resources/allelopathy_transfer_queries_v1.json \
  --cache "$work/cache" --output "$work/transfer-acquisition-v1" --limit 25 --fulltext-limit 45
uv run --project analysis --locked python -X utf8 analysis/plant_response_benchmarks.py \
  --release "$work/plant-release-v1" --medium murashige_skoog_agar --family growth \
  --output "$work/transfer-callus-baseline-v1"
```

## Protected Daphnia benchmark

`analysis/daphnia_transfer.py` compares fixed median, seven-descriptor ridge,
ridge with calculated logP, and forest with logP for 48 h *D. magna*
immobilization EC50 in log10(mg/L). It never treats a modeled toxicity value
as an observation. The matching key is ECOTOX CAS plus DTXSID to original
CATMoS structure, not its desalted QSAR structure. Ambiguous structures,
mixtures, inorganic-only molecules and undefined stereochemistry are held.
These are programmatic identity joins, not manual identity approvals.

The pilot selects pre-2025 DOI-linked static freshwater/aqueous studies with
one usable exact 48 h active-ingredient measurement slot in mg/L or µg/L.
An explicit conflicting exposure duration is held; absent exposure time
remains absent even with a reported 48 h observation. Nominal/unmeasured
and measured test concentrations are never combined. Distinct values in
one study/compound/exposure basis contribute one log-median target; folds
give each training structure the same total fit weight. Scores are pooled
over held-out study/structure targets. Reported DOI is a lineage proxy;
republication with a new DOI is not resolved by this pilot.

Of 5,118 native endpoint records, 54 nominal and three measured observations
entered the pilot. These give 45 nominal study–compound series (44 structures,
14 DOIs, seven joint groups) and three measured series (two DOIs, no
supported five-fold split). In the independent [Küster et al. conventional
arm](https://pmc.ncbi.nlm.nih.gov/articles/PMC11804477/#tb002), the frozen
holdout consists of five scalar, organic, form-resolved results. The study
never enters training, nor do the holdout connectivity/scaffold groups.
Only nine training series remain after this chemical exclusion. The
miniaturised arm, secondary ECOTOX aggregates, non-scalar reported values
and unresolved forms are not external test labels.

| Nominal MAE in log10(mg/L) | Median | Ridge | Ridge + logP | Forest + logP |
| --- | ---: | ---: | ---: | ---: |
| Study holdout | 1.562 | 1.328 | 1.285 | 1.020 |
| Scaffold/connectivity holdout | 1.476 | 1.414 | 1.379 | 1.150 |
| Joint study and scaffold holdout | 1.476 | 1.311 | 1.273 | 1.069 |
| External paper and scaffold holdout | 1.007 | 1.191 | 1.132 | 1.114 |

The internal improvement did not transfer to the reserved study. One mostly
synthetic-chemical validation study cannot establish performance on natural
products; none of these fits is adopted for screening or risk inference.
The main acquisition priority is now original, endpoint-matched literature
on additional chemical families, especially measured concentrations, and
DOI/source recovery for held records. Do not loosen the exposure-gate or
choose a profile by reusing the external results.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/daphnia_transfer.py \
  experiments/data/raw/ecotox/2026-09-15/source.zip \
  analysis/outputs/separate-evidence-2026-11-12-v2/B_predictions.csv \
  "$work/cache/blobs/625a55ea05331e39d9bbe42623e259e5956dc4408a688e953f975cfd5e22c056.bin" \
  "$work/daphnia-transfer-v2"
```

The local bundle contains source-slot locators, compound/study targets,
fold memberships and support, held-out predictions, scores, and a manifest
with input and output hashes. Use a new output directory on replay.

## Plant–aquatic comparator follow-up

The next [keyed PubMed profile](../resources/allelopathy_bridge_queries_v1.json)
screened 43 distinct publications, recovered 22 full texts and surfaced 28
candidate tables. Offline replay made zero network requests and reproduced
the extract
`b1e6008597aca092a467ebbe1c415895013626e9d5bca696beaed2f8905a4a45`.

[Angelini et al.](https://pubmed.ncbi.nlm.nih.gov/14518938/) supplied 18
normal-germination measurements across six species for thymol, carvacrol
and 1,8-cineole. These are final 15-day counts reported as percentages,
not root growth or a fitted dose response. They were normalized against the
same-species Tween vehicle controls using the published means. The study
tested one nominal dose (250 mg/L). Six borneol cells are held for unresolved
stereochemistry; the first-germination-day growth table was not imported
because it does not define a common elapsed time.

Under the same incubation and vehicle, thymol inhibited barnyardgrass
normal germination by 89.0% relative to control and did not inhibit radish
(−6.4% inhibition), but it fully suppressed pepper germination. Carvacrol
fully suppressed barnyardgrass and pepper and inhibited radish by 40.5%.
These are descriptive contrasts for the tested seed lots, not paired
uncertainty estimates, crop-wide claims or field efficacy. Lettuce used a
different temperature regime. The single-study leave-species-out diagnostic
gave 23.94 percentage-point macro MAE for both chemistry-only and shared
ridge versus 45.64 for median; the chemistry and study were not held out
and all protected scaffold/study folds were infeasible.

The next aquatic review should target the exact thymol/carvacrol standards
in [Gan et al.](https://pubmed.ncbi.nlm.nih.gov/39491687/). PubMed indexed
the paper, but the pipeline did not recover a PMC full text. Do not infer
a 48 h result or its exposure basis from an abstract. The caffeine paper's
[reported acute EC50](https://pmc.ncbi.nlm.nih.gov/articles/PMC12553598/) pools
irregular swimming, immobility and death; raw categories are available but
the summary value is not a pure immobilization label. The
[camphor study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4168729/) does not
identify the camphor stereochemical form in its materials section. Keep
these holds separate from the plant results; no compound was promoted.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py \
  --queries analysis/resources/allelopathy_bridge_queries_v1.json \
  --cache "$work/cache" --output "$work/bridge-acquisition-v1" --limit 24 --fulltext-limit 40
uv run --project analysis --locked python -X utf8 analysis/angelini_plant_review.py \
  "$work/angelini-monoterpene.pdf" "$work/angelini-review-v1.json" "$work/angelini-release-v1"
uv run --project analysis --locked python -X utf8 analysis/plant_selectivity.py \
  --release "$work/angelini-release-v1" --reviews analysis/resources/plant_angelini_selectivity_v1.json \
  --output "$work/angelini-selectivity-v1"
uv run --project analysis --locked python -X utf8 analysis/plant_response_benchmarks.py \
  --release "$work/angelini-release-v1" --medium 'filter paper' --family germination_emergence \
  --dose-axis mass_per_volume --output "$work/angelini-benchmark-v1"
```

Use the public PDF URL and digest recorded in the
[germination transcription](../resources/plant_angelini_germination_v1.json).

## Independent carvacrol dose series

The [dose-series PubMed profile](../resources/allelopathy_dose_queries_v1.json)
screened 31 publications, recovered 16 open full texts and surfaced 32 tables.
The extract SHA-256 is
`97f1bae09791b874d7699e511935dfea2fed7509181a22ef68fba30106fb412e`.
In [Jouini et al.](https://doi.org/10.3390/molecules25122832), Table 2 and
Methods §3.2.2, the neat carvacrol arm reports eight 14-day germination
means across purslane and horseweed (table header uses *Conyza canadensis*;
Methods and the caption use *Erigeron canadensis*). Separate water controls
were positive. No seeds germinated at any of the four tested application
volumes. This confirms inhibition in that protocol but puts the entire
treated series on a plateau; it neither resolves an effective dose nor
shows crop selectivity.

The release uses `volume_per_volume` (µL applied per mL of water in a sealed
dish), not an inferred measured concentration. Oil arms and the greenhouse
carvacrol arm with an unmatched carrier control do not enter this release.
On this axis, all protected folds were infeasible (one chemical and study).
Leave-species-out reproduces the 100% inhibition plateau with a constant,
so it cannot validate a dose-response prediction. Lower doses and a
matched crop arm are more informative than additional saturated rows.
The [carrot seed treatment](https://doi.org/10.1371/journal.pone.0299105)
contains several doses, but its percent dose basis and vehicle match for
the phenolic seed treatments are not established; do not append its
Table 4 to the plant model. The [oregano study](https://doi.org/10.3390/molecules24142576)
reports relevant radish/cress assays in figures rather than numeric tables.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py \
  --queries analysis/resources/allelopathy_dose_queries_v1.json \
  --cache "$work/cache" --output "$work/dose-acquisition-v1" --limit 24 --fulltext-limit 36
uv run --project analysis --locked python -X utf8 analysis/carvacrol_plant_review.py \
  "$work/dose-acquisition-v1" "$work/carvacrol-review-v2.json" "$work/carvacrol-release-v2"
uv run --project analysis --locked python -X utf8 analysis/plant_response_benchmarks.py \
  --release "$work/carvacrol-release-v2" --medium 'filter paper' --family germination_emergence \
  --dose-axis volume_per_volume --output "$work/carvacrol-benchmark-v2"
```

## Natural monoterpene aquatic probe

[Yammine et al.](https://doi.org/10.1016/j.foodcont.2022.109317) report
nominal 48-hour *D. magna* immobilization EC50s of 19.81 mg/L for free
carvacrol and 19.18 mg/L for free thymol (§2.9 defines the non-swimming
readout; §3.7/Figure 7 identifies the free-compound arms). The abstract's
safety wording does not negate the observed effects. The source registry
uses the checksum-bound university PDF, not the capsule arms or a related
paper served by the alternate repository.

The [non-target ledger](../resources/carvacrol_non_target_review_v1.csv)
also separates [EFSA docket summaries](https://doi.org/10.2903/j.efsa.2020.6070)
from the primary probe. EFSA's 8.99 mg/L acute carvacrol result is on a
nominal scale checked by analytical measurements; it is not a measured-
concentration result. Its chronic Daphnia reproduction, algal growth
and earthworm mortality are distinct endpoints. The fish result remains
held because the narrative and summary table identify different species.
Do not derive a cross-species safety margin from any of these results or
from the sealed-dish plant application volumes.

The fixed probe kept both test compounds, their entire scaffold/connectivity
group, and their study out of the frozen nominal training cohort. This left
22 study–compound series for 21 structures. In addition to the old profiles,
it tests a fixed centered Tanimoto kernel ridge (2048-bit Morgan radius 2,
alpha 1) as a way to represent positional isomers. Nearest-training similarities
were 0.182 and 0.174. Held-study MAE in log10(mg/L) was 0.213 for seven-descriptor
ridge, 0.303 for median, 0.417 for ridge + logP, 0.682 for Morgan kernel ridge,
and 1.048 for forest + logP. All predictions were below the reported nominal
EC50s (they overstated acute potency on these two rows). The small single-study
probe does not support model selection, calibration, ranking or a new safety
claim; the Küster holdout remains separate and unchanged.

Follow-up discovery recovered an [OECD linalool dossier](https://hpvchemicals.oecd.org/ui/handler.axd?id=906FB255-E07E-4AEB-8023-C4955C362EFF)
(SHA-256 `1f726ba758801e8f54100a509b1ec96fe187a2776816b868597bc6af2cbf4829`).
Its 59 mg/L result is measured-concentration static immobilization but the
tested enantiomeric form is unresolved. The [EPA terpenoid assessment](https://chemview.epa.gov/chemview/proxy?filename=HC106252.pdf)
(SHA-256 `3f87450679e189c4ec32ca90a77b7d2941e7de91141b31966e793fe805e29976`)
reports 7.75 mg/L for geraniol on measured concentrations with renewal; this
is not the static training regime. These leads stay out of this probe.
Favor multiple independent publications within and outside the phenolic
family over tuning on either existing external study.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/daphnia_natural_probe.py \
  "$work/daphnia-transfer-v2/study_series.csv" "$work/yammine-2023.pdf" "$work/daphnia-probe-v2"
```

The probe verifies the original cohort and PDF hashes and writes train/test
membership, point predictions, the fingerprint-similarity diagnostic and scores.
The PDF URL and digest are in the [probe review](../resources/daphnia_monoterpene_probe_v1.json).

## Rice-husk isolate plant assays

The keyed targeted search screened 30 publications, retrieved six open full
texts, and found two candidate response tables. Offline replay reproduced the
extracted-evidence SHA-256 `33fbce979054dd7f9e81fd6024b53e4b8e0b34967cf757fbd98db07bee15fec1`.
The pinned [Quan et al. JATS](https://pmc.ncbi.nlm.nih.gov/articles/PMC6631820/)
Table 3 supplied 24 exact contrasts across momilactone A, momilactone B,
7-ketostigmasterol, and the 4-hydroxybenzoic acid comparator. The release
holds seven momilactone E contrasts pending full stereochemical mapping.
The mixtures, four unreported 7-ketostigmasterol cells and fitted IC50s in
Tables 1–2 stay outside the measurement release. Momilactone B uses the
fully specified [LIPID MAPS structure](https://lipidmaps.org/databases/lmsd/LMPR0104080013).

The 8-day assay reports inhibition against a matched methanol control and
marks stimulation with a plus sign. The release preserves the source text
and represents stimulation as negative inhibition. The 0.2 mL application
at 400 or 1,000 µg/mL gives 80 or 200 µg of nominal dry-disc load. Dissolved
concentration after rewetting was unmeasured. Lettuce grew on filter paper
without the agar backing used for barnyardgrass and tall goldenrod. At
80 µg/disc, momilactone A suppressed barnyardgrass germination by 78.57%
and its roots by 95.96%. Lettuce germination was unaffected in its own
assay, but lettuce root growth was suppressed by 52.38% under its separate
medium. Momilactone B fully suppressed germination in all three species at
that load. Table 3 reports no uncertainty on these individual contrasts.

On the same agar-backed medium, the six germination rows supported a
leave-species-out diagnostic. Shared-context MAE was 24.75 versus 36.06
percentage points for the median on barnyardgrass and 17.61 versus 21.17
on tall goldenrod. Only three compounds were tested in each fold and each
appeared in training on the other species. Growth only had one species in
that medium, and the protected chemistry and study splits for both endpoints
were infeasible. These scores leave model adoption unresolved.

In a separate dose-ranging experiment, [Kato-Noguchi and Ota](https://doi.org/10.4172/jrr.1000108)
reported fitted root I25 values in barnyardgrass and four rice cultivars
(Tables 2–3). Those fitted estimates inform source follow-up for pimarane
diterpenes. Their dose basis and effect level differ from the fixed-dose
Quan contrasts, and the rice arms began from different plant preparations.
The [rice and barnyardgrass amino-acid study](https://doi.org/10.1111/pbi.70611)
offers additional matched low-micromolar seedling assays, but the plant
means are presented in figures and some treatment-form names need checking.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py \
  --queries analysis/resources/allelopathy_low_dose_queries_v1.json \
  --cache "$work/cache" --output "$work/low-dose-acquisition-v1" --limit 24 --fulltext-limit 30
uv run --project analysis --locked python -X utf8 analysis/momilactone_plant_review.py \
  "$work/low-dose-acquisition-v1" "$work/momilactone-review-v2.json" "$work/momilactone-plant-v2"
uv run --project analysis --locked python -X utf8 analysis/plant_response_benchmarks.py \
  --release "$work/momilactone-plant-v2" --medium 'filter paper on agar' \
  --family germination_emergence --dose-axis mass_per_disc --output "$work/momilactone-germination-v1"
```

For the growth check, select `--family growth` with a fresh output directory.

## Daphnia citation recovery and non-target evidence

The keyed phenolics and archive citation search screened 49 publications,
retrieved 22 open full texts, and flagged 13 candidate response tables.
Offline replay reproduced extracted-evidence SHA-256
`ba5816047fdedfd344a6fd17b4b75718174e7812dc09cae534d2a21e0de709b8`.

The archive citation audit used the same exact active-ingredient, structure,
duration, endpoint and static-exposure filters as the original benchmark.
Of the 5,118 native endpoint rows, 14 pre-2025 results from ten references
passed all other gates and lacked a DOI. Ten use measured concentrations and
four use nominal concentrations. The CSV carries the archive titles,
authors and publication details next to stable observation identifiers.
Rows lack a verified study-lineage ID and cannot enter study aggregation.
The 2007 and 2009 propanil records report the same 2.109 mg/L value with
different concentration-basis codes, so both need lineage and protocol
verification. The keyed search found a related Cleuvers publication, but
matching a chapter to a journal article would not resolve the missing
formulation metadata on the archived rows.

One [recovered citation](../resources/daphnia_recovered_citations_v1.json)
matches the [original ASTM fluorene study](https://doi.org/10.1520/STP35258S)
by authors, year, page range, static exposure, test species, 48-hour endpoint
and exact result. Its archive row retains the nominal basis. The optional
expansion verifies the archive hash and matches the result ID, reference
number, basis and value before applying the DOI. It adds one study–structure
series. On the identical five-row Küster holdout, ten training series
replaced nine. MAE in log10(mg/L) was 0.996 for the median, 1.103 for the
forest with logP, 1.120 for ridge with logP and 1.192 for ridge. Both the median and
forest improved by about 0.01 log units, and the median retained the lowest
error. The measured lane still has three series. This sensitivity check
offers no basis for model promotion.

The [non-target evidence ledger](../resources/low_dose_non_target_review_v1.csv)
records six context-only findings tied to their keyed PubMed snapshots. A
[mouse reproductive study](https://pubmed.ncbi.nlm.nih.gov/30366071/)
reported an implantation effect with caffeic acid and a protocol-specific
NOAEL. The [zebrafish embryo study](https://pubmed.ncbi.nlm.nih.gov/42685884/)
reports a mortality LC50 of 134.3 µg/mL at 120 hours post-fertilization.
The abstract gives embryo age there, while the exposure interval and
concentration basis need full-text review. The [cyanobacterial study](https://pubmed.ncbi.nlm.nih.gov/36705822/)
reports a 96-hour growth EC50 of 5.8 mg/L for caffeic acid. The
[momilactone B](https://pubmed.ncbi.nlm.nih.gov/17326606/) and
[meta-tyrosine](https://pubmed.ncbi.nlm.nih.gov/16363993/) cell studies
support in vitro hazard flags. These findings leave the acute mammalian
and aquatic training endpoints unresolved for those compounds.

```bash
work=experiments/allelopathy-model-evidence-2026-11-25
archive=experiments/data/raw/ecotox/2026-09-15/source.zip
catalog=analysis/outputs/separate-evidence-2026-11-12-v2/B_predictions.csv
kuster="$work/cache/blobs/625a55ea05331e39d9bbe42623e259e5956dc4408a688e953f975cfd5e22c056.bin"
uv run --project analysis --locked python -X utf8 analysis/plant_literature.py \
  --queries analysis/resources/allelopathy_phenolic_queries_v1.json \
  --cache "$work/cache" --output "$work/phenolic-acquisition-v1" --limit 24 --fulltext-limit 36
uv run --project analysis --locked python -X utf8 analysis/daphnia_citation_audit.py \
  "$archive" "$catalog" "$work/daphnia-citation-audit-v1"
uv run --project analysis --locked python -X utf8 analysis/daphnia_transfer.py \
  "$archive" "$catalog" "$kuster" "$work/daphnia-transfer-citations-v1" \
  --citation-review analysis/resources/daphnia_recovered_citations_v1.json
```
