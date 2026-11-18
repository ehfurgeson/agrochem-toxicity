# Corrected compound-candidate audit — 17 November 2026

We have hypotheses with relatively high predicted LD50 and plant-response scores,
but no validated claim of selectivity for plants over humans or other animals.
This audit supersedes plant-derived results in the original accepted sprint.

## Corrected response interpretation

Candidate inspection exposed an ECOTOX normalization error: percentages of control
were treated as percentages of inhibition. For example, (Z)-3-hexen-1-ol,
`UFLHIIWVXFIJGU-UHFFFAOYSA-N`, has a Taxus biomass response of 70% of control
(DOI 10.3389/fpls.2018.00335). This means 30% inhibition, which is intermediate
under our policy, rather than a high-response label of 70% inhibition. We now
require an explicit response basis, convert control percentages as `100 − value`,
reverse inequality qualifiers, and leave undocumented scales unknown.

The corrected `plant-v3` contains 733 observations, 211 structures and 76 references:
335 ECOTOX, 24 ChEMBL, 294 flavonoid and 80 accepted categorical observations.
There are 208 high and 525 low responses; 32 structures have outcomes in both bands.
The original raw source records, earlier runs and frozen toxicity labels persist.

`plant-models-v3` forest results, with equal total weight per structure:

| Training pool | Random-row macro-F1 | Publication-held-out | Chemical-group-held-out |
| --- | ---: | ---: | ---: |
| Quantitative only | 0.727 | 0.573 | 0.552 |
| Including accepted categories | 0.668 | 0.570 | 0.533 |

These results support exploratory screening, with weak transfer to unseen chemistry.
The screen fits all accepted training rows; these candidate scores are separate
from held-out evaluation, and toxicity predictions can include training compounds.
Seven descriptors also give identical scores to several stereoisomers.

The corrected `integrated-screen-v3` has 2,908 candidates, 13 Pareto-front members,
2,637 catalog-plus-exact-toxicity structures, 69 plant-plus-exact-toxicity structures,
and **49 structures with all three axes**. These replace the earlier 2,985, 15,
185 and 120 counts respectively. Toxicity-only evaluations are unchanged.

## Illustrative shortlist

These four were selected for interpretable names and joint model scores, rather
than by a newly validated threshold. They are not an exhaustive or validated ranking.

| Compound | Predicted LD50, mg/kg | High plant-response score | Labeled plant observations in current pool |
| --- | ---: | ---: | ---: |
| Butyl stearate (butyl octadecanoate) | 7,491 | 0.825 | 0 |
| Borneol | 3,009 | 0.811 | 0 |
| Linoleic acid | 4,921 | 0.694 | 0 |
| Citral | 2,899 | 0.688 | 0 |

LD50 predictions target the accepted rat acute oral endpoint, including explicitly
accepted context assumptions for sources with missing metadata. The plant score is
an uncalibrated response-band classifier output; 0.82 does not mean 82% inhibition.
The models do not estimate a dose-matched plant/animal selectivity ratio.

Citral has the strongest direct phytotoxic literature support among these checked
leads: [Dudai et al., Weed Science](https://www.cambridge.org/core/journals/weed-science/article/abs/phytotoxic-potential-of-the-terpenoid-citral-on-seedlings-and-adult-plants/283BD0C10FFCD575EE53A9535AFDA535)
report effects on seedlings and adult plants. That evidence is outside the current
labeled modeling pool and does not validate our exact structure/form prediction.
[Bundit et al.](https://doi.org/10.26651/allelo.j/2021-54-1-1345) report linoleic-acid
phytotoxicity in lettuce assays. Butyl stearate and borneol remain prediction-led
hypotheses in this audit. Butyl stearate has an accepted exact aggregate LD50 of
32,000 mg/kg, distinct from its model prediction; source acceptance does not make
that value proof of human safety. Its nearest plant-training descriptor distance
is 2.09 standardized units, indicating extrapolation without calibrated uncertainty.
The unspecified-stereochemistry borneol row has no exact LD50 aggregate; related
stereoisomer rows must not be silently substituted.

A high acute LD50 leaves chronic, developmental, reproductive and nonmammalian
hazards unanswered. DEHP illustrates the problem: it also scores favorably on this
screen, despite [ATSDR's documented reproductive and developmental concerns](https://wwwn.cdc.gov/TSp/ToxFAQs/ToxFAQsDetails.aspx?faqid=377&toxid=65).
Thus the supported outcome is a research shortlist. Establishing selectivity needs
plant dose-response evidence alongside relevant animal endpoints and exposure.

## Reproduction and artifacts

Run the documented plant builder and evaluator into fresh directories. Then:

```bash
uv run --project analysis --locked python analysis/accepted_screen.py \
  --accepted experiments/data_acquisition/2026-11-17-accepted-experiments \
  --sprint experiments/data_acquisition/2026-11-17-data-sprint \
  --plant-bundle plant-v3 --plant-models plant-models-v3 \
  --output experiments/data_acquisition/NEW_RUN/integrated-screen
```

Local canonical bundles: `plant-v3`, `plant-models-v3`, `integrated-screen-v3`.
Each retains input/output hashes and reproduction code. The local
`candidate-audit/candidate_shortlist.csv` preserves exact keys and unrounded scores.
The historical `results-v2` report and its generator still describe the old run;
they must not be used as the corrected plant report.

Verification: all corrected bundles pass hash verification; independent CSV checks
confirm counts, unique candidate keys, response-scale labels and shortlist conversion.
Analysis tests: 372 passed; pipeline tests: 1,078 passed; both Ruff checks passed.
