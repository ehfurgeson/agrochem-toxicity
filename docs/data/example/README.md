# Offline example: real source cells and synthetic review wiring

Open the CSV files in a spreadsheet; Python is optional for inspection.

* [pulegone-table.csv](pulegone-table.csv) contains the **18 real Table 2 slots**,
  including 16 fitted IC50 values and two missing cells, from the pinned
  [PMC9143748.1.xml](PMC9143748.1.xml). `source_locator` resolves a table row and
  cell offline. Rows 3–5 are the three species; columns 2/3, 4/5 and 6/7 are R/S
  germination, root-length and shoot-biomass IC50, respectively.
* [identities.csv](identities.csv), [predictions.csv](predictions.csv),
  [observations.csv](observations.csv), [policy.json](policy.json) and
  [candidate_cards.json](candidate_cards.json) are **entirely synthetic biological
  examples**, labeled `synthetic=true` and `SYNTHETIC-v1`. Realistic structure keys
  are used only as join identifiers; no example estimate is a claim about those
  chemicals. The policy's model names, applicability and thresholds are invented.

The synthetic example contains two classifier outputs per complete form, oral
and aquatic hazards, weed/crop responses, a measured plant observation and a
conflicting measured hazard. Five native rows yield three valid exact-form cards:
one selected for evidence review, two held and **zero qualified**. An alias and
an invalid identity demonstrate catalog accounting. One held form lacks the
natural-comparator score and aquatic axis; the other has an adverse oral
measurement despite a favorable prediction.

Classifier probabilities are positive-oriented for different comparator cohorts.
Higher LD50 (mg/kg) or comparable EC50 (mg/L) means lower adverse potency for
that endpoint. Weed inhibition is favorable upward; crop inhibition downward.
Blank is unknown, never zero. Prediction uncertainty is explicitly unavailable.
Pulegone errors are fitted-potency SEs, not dose-response uncertainty. No
cross-task probabilities are multiplied and no candidate is experimentally qualified.

From a checkout, using only the Python standard library:

```sh
python3 analysis/bundle_access.py docs/data/example/manifest.json
python3 analysis/cleanup_example.py docs/data/example
```

Copy the repository to another folder, or copy `docs/data/example/` and the three
scripts `bundle_access.py`, `ensemble_review.py`, `cleanup_example.py` together.
Run `python3 cleanup_example.py /path/to/copied/example`. No historical data root,
credentials, network or fitted artifact is needed. Expected real totals: 18
slots, 16 fitted potencies, two missing, zero dose-response training rows.

## Attribution and access

The unmodified XML is *Enantiomer-Selective Characterization of the Adsorption,
Dissipation, and Phytotoxicity of the Plant Monoterpene Pulegone in Soils*,
Jose Antonio Galán-Pérez, Beatriz Gámiz, Ivana Pavlovic and Rafael Celis,
Plants 11(10), 1296 (2022), [DOI 10.3390/plants11101296](https://doi.org/10.3390/plants11101296).
Copyright © 2022 the authors; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The license is recorded in the XML permissions section. Source version
PMC9143748.1 was acquired 1 December 2026 from the
[versioned PMC archive](https://pmc-oa-opendata.s3.amazonaws.com/PMC9143748.1/PMC9143748.1.xml).
XML SHA-256: `3c26edb30056c3c1e0809addf903d231098b86dafdeb0f9636114908d4b9d1a6`.
The CSV is a derived extraction of Table 2 with exact-form key annotations; it is
not the original source format. All file digests and sizes are in
[manifest.json](manifest.json). Other research bundles are not redistributed here.
