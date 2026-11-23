# Allelopathic compound literature review, 23 November 2026

The focused PubMed and Europe PMC searches and two targeted follow-ups
screened 49 distinct publications and recovered 32 verified open full
texts, 29 absent from the prior acquisition runs. The extractor flagged
43 candidate response tables. Those flags
include mixtures, fitted endpoints, and statistical summaries. Four
publications received a complete source-cell audit of their selected
root-length tables, covering 27 individual-compound treatment means and
one mixture mean. A fifth supplied three native response indices for
separate review.

## Barley alkaloids and context dependence

The strongest response comparison is between two buffered assays of
gramine and hordenine. Each paper provides measured treatment and
control means. The table below uses the papers' reported percentages
with inhibition positive and stimulation negative. In the lettuce
paper, the column called inhibition is signed as change in growth, so
the signs were reversed for comparison. Ratios calculated independently
from the reported means agreed within one percentage point. [Lettuce Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7179892/) [Chamomile Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6023908/)

| Assay | Compound | Inhibition at 0.5 mM | Inhibition at 1 mM |
| --- | --- | ---: | ---: |
| Lettuce, 48 hours | Gramine | 5.38% | 14.90% |
| Lettuce, 48 hours | Hordenine | −0.10% | 25.03% |
| Lettuce, 48 hours | N-Methyltyramine | −5.86% | 6.39% |
| Chamomile, 7 days | Gramine | 62.9% | 72.6% |
| Chamomile, 7 days | Hordenine | 21.2% | 27.5% |

Hordenine had the larger effect at 1 mM in the lettuce assay. Gramine
had the larger effect in chamomile. Species, exposure duration and
incubation conditions differed, so the comparison does not isolate a
species effect. The chamomile mixture result remains separate from its
single-compound rows. The studies identify commercial compounds by
name. Lot or salt-form documentation remains a condition for assigning
exact tested-form training labels. [Lettuce study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7179892/) [Chamomile study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6023908/)

## Phenolic acids and low-response observations

- **Soybean.** The buffered 24-hour assay reports five phenolic acids
  at one concentration. Cinnamic acid reduced root elongation by 93.3%.
  The published sinapic acid percentage is blank because the difference
  was not statistically significant. Its reported mean corresponds to
  4.3% less elongation than the control. The reported root-length
  endpoint is change over the assay, and the single tested concentration
  limits dose-response interpretation. [Soybean Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3848980/)
- **Coix.** Table 2 gives a complete four-acid by three-level
  comparison with one water-control group displayed four times.
  Seven of the 12 treatment means exceeded the control. Salicylic
  acid increased root length by 80.6% at the lowest reported treatment
  concentration. At the highest level, p-hydroxybenzoic acid reduced
  total root length by 25.6% while cinnamic acid increased it by
  39.7%, based on the reported means. The latter result is more
  specific than the paper's general statement about high-concentration
  inhibition. This was a two-application pot assay. Total root length
  was measured 29 days after the first application and 21 days after
  the second. The audit keeps this context separate from single-exposure
  seedling tests. [Coix Table 2 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13364040/)
- **Codonopsis.** The acetic-acid series reports three Williamson
  root-length response indices. The index has a piecewise definition.
  Its published mean and spread do not recover the underlying root
  lengths or control replicates. All three points are retained on the
  native index scale. [Codonopsis Table 1 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11785337/)

## Matrix effects and unresolved source records

Facenda and colleagues compared umbelliferone in Petri dishes and two
soils. The fitted lettuce root-length IC50 values were 6, 68 and
334 mg/L, respectively. These are fitted endpoints. The study is a
strong lead for soil attenuation and supplies no measured dose rows
to this audit. [Hydroxycoumarin Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10053971/)

The original Rehmannia table image confirms that all three concentration
headings read 2 mg/L although the methods list three different doses.
The archived graphic named by the XML points to another table. The
correct image is identifiable by its printed table DOI. It also shows a
positive signed index for the first salicylic-acid value despite a
shorter radicle mean than the control. The existing hold on all 27
points remains appropriate. [Rehmannia Table 5](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0028806#pone-0028806-t004)

The isolated-compound ailanthone, loliolide, dehydrovomifoliol and
Croton studies remain useful leads. Their dose-level growth data in the
reviewed sources are primarily plotted, while tables report fitted
ED50 or I50 values. The native evidence retains those figures and
potency tables for review. [Ailanthone](https://pmc.ncbi.nlm.nih.gov/articles/PMC6811969/) [Polygonum](https://pmc.ncbi.nlm.nih.gov/articles/PMC10459323/) [Croton](https://pmc.ncbi.nlm.nih.gov/articles/PMC10574435/)

## Local evidence

The ignored `experiments/plant-allelopathy-2026-11-23/` directory
contains the three query files and their acquisition bundles.
`build_audit.py` verifies the bundles and reads the selected result and
control cells into `root-length-audit-v1.json`. The audit retains raw
cell text, source digests, reported percentages and any calculations
from rounded means. Its status is descriptive. The frozen training
cohorts and published reviewed releases retain their original scope.

The [context follow-up](plant-allelopathy-context-2026-11-23.md) examines
root shape, a matched mixture comparison, exposure and soil feedbacks
using the archived tables and additional primary sources.
