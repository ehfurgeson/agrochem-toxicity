# Review of low-LD50 catalog matches

The review covers the 702 exact COCONUT or NPASS matches in the integrated
screen's low ICE median bin. It exports the underlying ICE source identifiers and
qualifiers and keeps NPASS associations separate from adjudicated origin
evidence. The median-bin cohort is the same as in the
[import results](import-results-2026-11-18.md).

```powershell
$run = 'experiments/import-expansion'
uv run --project analysis --locked python -X utf8 analysis/catalog_hazard_review.py --root $run --integrated "$run/integrated-v5" --review analysis/resources/catalog_low_origin_review.csv --output "$run/catalog-hazard-review"
```

The 702 structures link to 1,221 eligible exact or censored ICE rows and
4,667 NPASS source associations. All eligible exact ICE reports fall in the
low bin for 656 structures. Exact reports cross the low-bin boundary for
46 structures. The review keeps all 702 outside the lower-acute-lethality
shortlist. Different ICE citation strings can still refer to the same
original study.

NPASS links 147 of the structures to a taxon and reference. A four-case
evidence review found primary biosynthesis support for caffeine and juglone.
The other two cases have documented pesticide uses and unresolved natural
origin in this review. The four cases were selected to examine the catalog
evidence and provide no estimate of natural-origin prevalence. Another 698
structures remain unreviewed. The
[review input](../resources/catalog_low_origin_review.csv) records structures,
conclusions and sources.

The three CSV files retain structure-level agreement, observation-level
toxicity context, and NPASS taxon and reference associations. Censored reports
remain separate from exact values. The run manifest hashes the inputs and
outputs.
