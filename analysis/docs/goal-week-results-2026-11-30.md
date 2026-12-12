# Research-week delivery — 30 November 2026

Navigation: [December research map](ensemble-results-2026-12-02.md) ·
[Release access and availability](../../docs/data/README.md).

The [one-week roadmap](../../docs/one-week-goal-roadmap-2026-11-28.md) is complete
as a **bounded preliminary research package**: three held dossiers, two structural
case studies, descriptive group/property/toxicity comparisons and a ten-slide
presentation. No compound qualifies for nomination. This checkpoint does not
claim seven elapsed days or 20 hours of human research, field efficacy, safety
validation or successful independent model transfer.

## Local deliverables

The ignored package is
`analysis/outputs/goal-week-2026-11-30-v1/`. It includes:

- Local `results_summary.md`, reproduction `README.md`, input/source index and
  `manifest.json`; a [copy of the manifest](../../docs/data/manifests/analysis__outputs__goal-week-2026-11-30-v1__manifest.json)
  is available in the repository.
- Local ten-slide `presentation.pdf`, editable HTML, per-slide PNGs and
  source-linked speaker notes.
- Exact-form group membership, explicit empty groups, raw descriptors and
  min/median/max/missingness, endpoint evidence, bounds, bins and coverage tables.
- All 18 existing-format plant audit observations, six matched observations,
  three contrasts, the unchanged protocol and the failed split/support audit.
- Three candidate cards and hold decisions, the separate AI occurrence ledger,
  six-lead plant search ledger and precise original-source access requests.
- Two interactions, three construct sequences, 15 author-reported contacts,
  parent/bound form comparison and separately typed reported quantities.
- Saved model metrics, class precision/recall/F1, standardized formula-logistic
  weights and forest OOB repeat diagnostics, plus the next-experiment proposal.

These real-data products require local ignored inputs. They are not included in a
clone. A sibling local ZIP contains the derived handoff without primary papers,
raw provider workbooks, credentials or private notes. Its isolated-copy verification
is recorded alongside the package. Nothing was pushed or uploaded.

## What each work block delivered

| Roadmap block | Result | Scientific boundary retained |
| --- | --- | --- |
| 1. Lock question and inputs | Exact-key membership, frozen laboratory protocol, input hashes and source map | Historical K1998 policy remains separate from the matched task |
| 2. Plant and occurrence | Three source-linked AI occurrence reviews, six bounded source leads, existing-format plant audit | No new compatible study admitted; no human labels overwritten |
| 3. Toxicity sources | Native ICE oral links, charged-case identity check, reopened aquatic primary source, original-report request ledger | Original oral lineage/form remains unresolved; no benchmark correction |
| 4. Comparisons | Raw/summarized descriptors, exact/bound oral evidence and denominators, model and tail diagnostics | No unsupported three-class fit or pooled safety inference |
| 5. Binding | Tentoxin/1KMH and cornexistin/UP0/8CI0 case studies with constructs and reported contacts | Affinity, residue mapping, density/ortholog limitations stay explicit |
| 6. Dossiers and follow-up | Three held cards and a small diverse matched-dose experiment proposal | No nomination or laboratory execution/approval claim |
| 7. Delivery | Ten rendered slides, notes, summary, offline commands, hashes and portable verification | Source access and scientific holds remain visible |

## Main findings

The historical stratum remains 5 natural active, 14 natural activity-unknown,
**0 natural tested-low**, and 58 selected commercial-herbicide comparator forms.
The separate matched task has two active-response forms and one measured
tested-low form. It contains only one study and one joint chemistry–study group,
so the unchanged five-fold model-support contract still fails.

The primary plant comparison is normal-seedling germination at nominal 250 mg/L,
15 days, with species-matched Tween controls. Thymol shows 89.0% barnyardgrass
inhibition and −6.4% radish inhibition. Carvacrol shows 100.0% and 40.5%.
1,8-cineole shows −33.3% and 4.3%. These are signed ratios of reported means,
with native SE retained and joint uncertainty unavailable. A weak germination
response does not establish universal inactivity or exclude growth/timing effects.

New occurrence records map named achiral components in Angelini Table 1 to the
three full structures, using the paper's GC/authentic-standard and GC-MS methods.
They retain **AI experimental** review status independently of historical human
adoption. Manufacture of the tested standard remains unknown. The accessible
De Martino primary study has a different species pair, vehicle, endpoint and
duration and cannot enlarge this frozen task. The rice-phenolic dose conflict
stays held. See the versioned
[review resource](../resources/goal_week_review_v1.json).

Historical exact oral coverage is **1/5 natural active forms versus 26/58
commercial comparators**, with an additional 1 and 10 censored-only forms.
Thymol/carvacrol retain provider-reported rat oral LD50 values of 980/810 mg/kg,
below the descriptive historical 1,080 mg/kg boundary. Original experiments,
test purity/form, observation windows and overlaps remain unresolved. The
dual-high/observed-low charged case retains its 245 mg/kg provider target.
PubChem identity agreement does not identify its tested counterions.

The reopened aquatic primary source reports nominal free-carvacrol/thymol
48 h Daphnia EC50 values of 19.81/19.18 mg/L. Analytically verified nominal
regulatory evidence, chronic reproduction and other liabilities remain separate.
No source-specific value was averaged into a supposed safer-compound score.

The oral Morgan model's lower observed MAE accompanies 116 actual low-bin cases
called high, versus five for the descriptor forest. Strict bin agreement scores
56.0% and still includes one actual low case in its full high-bin pool.
Original-study testing and calibrated agreement remain unsupported. Cohort F1,
weights and OOB diagnostics retain their actual provenance-comparator target.
OOB repeat SD describes stability, not feature-level statistical significance.

Tentoxin preserves exact parent/TTX identity and spinach alpha/beta constructs
in the 3.4 Å 1KMH complex, with released-data flag N. Cornexistin parent and
bound diacid UP0 retain separate keys in the 1.902 Å maize transketolase complex.
E. coli is the expression host. Functional IC50 50 ±5 µM and preparation
concentrations do not fill affinity fields. All 15 contacts retain paper numbering
without guessed sequence mappings or new geometric distances.

## Reproduction

From the repository root, after restoring the exact ignored inputs:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/goal_week.py --output analysis/outputs/goal-week-NEW-RUN
/opt/anaconda3/bin/python analysis/render_goal_week.py \
  --package analysis/outputs/goal-week-NEW-RUN
python3 analysis/outputs/goal-week-NEW-RUN/verify_package.py \
  analysis/outputs/goal-week-NEW-RUN
```

Use a fresh output directory. `--input-root` rebases historical paths. The builder
pins eleven source manifests, verifies their **56 declared products** and consumed
upstream files, rejects scientific drift, and explicitly records historical
code/lock drift. It reuses fitted results without replaying historical training.
The saved AI review pins its inspected source bytes. The unavailable historical
419-row plant expansion and sibling catalog are not claimed freshly reproduced.

The analysis lock covers scientific integration and SVG rendering. PDF rendering
uses the host's separate Playwright/Chromium/PyMuPDF environment, with versions
and source hash recorded in `render_receipt.json`. The dedicated presentation
artifact runtime was unavailable, so the deliverable is HTML/PDF. It is fully
local, has no network dependency when viewed, and includes speaker notes.

## Verification of this delivery

- Code checkpoint: `23607b4`; all 184 consumed input files hashed. Eleven frozen
  manifests pin 56 upstream products. Scientific inputs/products matched.
- A second offline integration build reproduced all **67 unrendered products and
  the manifest byte for byte**. Historical fitted models were reused, not refitted.
- The final rendered package verifies **89 product hashes**. All ten final PDF
  pages and all six figures were visually inspected. Automated layout checks
  found no overlap/overflow and the PDF has exactly ten pages.
- The ZIP was extracted into an isolated temporary directory and its portable
  verifier passed. Changing only a disposable extracted toxicity table caused
  the expected verification failure. The source checkout was not overwritten.
- Locked offline pipeline suite: **1,078 passed**. Analysis suite: **521 passed**,
  including seven new scope/hash/coverage contract tests. Both full component
  Ruff checks passed, as did `git diff --check`.

The local sibling
`analysis/outputs/goal-week-2026-11-30-v1-verification.json` records the manifest
and ZIP hashes, reproduction/copy checks and visual-review result. The ZIP SHA-256
is `1cda1b22c11107970a1fc6437b996067239c0dbf88aac6cc0fea2ab9d5184c7a`.

## Remaining review and work after this delivery

All acceptance-gate failures use the roadmap's specified hold paths. No human
adoption, field threshold, nomination, original-study admission or laboratory
approval was needed to deliver the preliminary package. Those decisions remain
separate future work. The new occurrence ledger is concrete and reviewable if
the researcher later chooses to adopt it.

Next priorities are the original Jenner 1964 compound rows and methods, the
charged 245 mg/kg test material, measured aquatic exposure/raw uncertainty,
independent matched plant studies/chemistry groups and verified binding residue
mapping. The follow-up proposal is unrun, unpowered and subject to laboratory
review. There is no pending message, purchase, public release or external action.
