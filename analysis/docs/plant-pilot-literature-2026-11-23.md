# Root-length evidence for the radish and garden cress pilot

The separate `pilot-evidence-v1` release admits 163 treatment means,
up from 64 in the monoterpene release. It retains all 64 prior accepted
observation IDs. The 99 additions comprise 90 recovered flavonoid
measurements and nine observations from two additional studies. Each
target species now has three publication lineages and 24 exact
structures. The combined release has four lineages and 25 exact
structures.

| Source | Radish | Garden cress | Exact structures across both species |
| --- | ---: | ---: | ---: |
| De Martino et al., 2010 monoterpenes | 32 | 32 | 8 |
| De Martino et al., 2012 flavonoids | 45 | 45 | 15 |
| Villani et al., 2022 inuloxin A | 0 | 6 | 1 |
| Chum et al., 2012 2-benzoxazolinone | 3 | 0 | 1 |
| Total | 80 | 83 | 25 |

## What entered the release

- **Flavonoids.** Table 2 reports a complete 162-cell radicle-length
  grid, including responses in the middle of the inhibition range.
  The source cells reproduce all 135 legacy radicle-length values
  at their compound, species and dose locators. This release admits
  90 rows for the 15 achiral named compounds matched to the earlier
  structure crosswalk. The other 72 cells are held for tested-form
  review. Of the 90 admitted rows, 70 repeat measurements already in
  plant-v5 and 20 supply intermediate values omitted from its binary
  training CSV. The paper reports a water-versus-vehicle comparison
  but gives no per-compound solvent assignment. The release preserves
  that limitation and the original 120-hour endpoint.
  [Flavonoids Table 2 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC3382788/)
- **Inuloxin A.** Six cress means cover three concentrations and two
  exposure durations with duration-matched methanol controls. The
  assay starts with pre-germinated seedlings. At 100 µM, recomputed
  inhibition is 15.7% at three days and 41.3% at six days. Assignment of
  the natural isolate uses the assay’s identity citation, the primary
  absolute-configuration study and the corresponding ChEBI structure.
  [Inuloxin Table 1 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8869190/)
  [Absolute configuration](https://pubmed.ncbi.nlm.nih.gov/25817835/)
  [ChEBI structure](https://www.ebi.ac.uk/chebi/CHEBI:171660)
- **2-Benzoxazolinone.** The 1,000 µM stock treatment explicitly shares
  the reported 0.2% ethanol vehicle with the control. Three radish
  time-point means were admitted on the paper’s signed percentage
  scale. The ratios of the printed means reproduce those percentages.
  The table leaves length units unlabeled. Nine lower-dose means remain
  in quarantine because the methods give no ethanol concentrations for
  the working dilutions. [Radish Table 2 and Methods](https://www.jeb.co.in/journal_issues/201201_jan12/paper_04.pdf)
  [BOA identity](https://webbook.nist.gov/cgi/cbook.cgi?ID=C59494)

Both inuloxin A and 2-benzoxazolinone have exact keys absent from
plant-v5 and the prior pilot release. All nine observations come
from those two structures. The naphthoquinone radish paper's one exact
prose comparison is quarantined because the treatment uses
methanol-impregnated paper and the reported negative control is water.
Its supplement contains correlation tables. Ailanthone in both target
species and the six phenolic herbicides in cress remain leads for
original dose-level results. The published ailanthone dose series
are plotted, and the phenolic-herbicide table gives fitted EC50s.
[Naphthoquinone study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12473229/)
[Ailanthone data article](https://pmc.ncbi.nlm.nih.gov/articles/PMC6811969/)
[Phenolic herbicide study](https://iris.unive.it/bitstream/10278/3668210/2/Bettiol%20et%20al.pdf)

## What this enables for the pilot

| Species | Means | Low / intermediate / high | Exact structures | Scaffold/connectivity groups | Publication lineages | Joint groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Radish | 80 | 51 / 18 / 11 | 24 | 9 | 3 | 2 |
| Garden cress | 83 | 59 / 16 / 8 | 24 | 9 | 3 | 2 |

The protected five-fold joint benchmark returned `INFEASIBLE_SPLIT`
for both species and produced zero predictions. The flavonoid and
monoterpene studies share the benzene scaffold under the current
grouping rule, so the joint split keeps those studies together.
Different exposure durations and starting material also limit how
much of the admitted evidence can enter the current single-context
benchmark. The 733-row plant-v5 remains the frozen legacy comparison.
This pass adds reviewed evidence and supplies no new model scores.

For the next acquisition pass, prioritize study–chemistry groups with
measured radicle lengths, compatible exposure protocols and matched
controls. A paper testing many more doses on the same structure
improves response coverage within its assay but contributes no extra
study independence. Split grouping should be checked before spending
time on complete transcription.

## Local reproduction

`experiments/plant-pilot-literature-2026-11-23/` holds source downloads,
`build_pilot_review.py`, `pilot-reviewed.json`, `pilot-evidence-v1`, and
the two species-specific split and benchmark manifests. The builder
checks the prior release product and draft digests and verifies the
legacy training CSV hash. The existing publisher verifies snapshot
hashes and writes all acceptance and quarantine decisions. The previous
release manifest references an earlier publisher-code digest. The new
release was rebuilt from the prior verified draft with the current
publisher.

```text
uv run --project analysis --frozen python -X utf8 experiments/plant-pilot-literature-2026-11-23/build_pilot_review.py
uv run --project analysis --frozen python analysis/plant_evidence_release.py REVIEW REPO_ROOT FRESH_RELEASE
uv run --project analysis --frozen python analysis/plant_splits.py RELEASE FRESH_SPLITS --species "Lepidium sativum" --endpoint root_length
uv run --project analysis --frozen python analysis/plant_benchmark.py RELEASE SPLITS FRESH_BENCHMARK --protocol joint
```
