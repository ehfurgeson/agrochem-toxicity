# Offline example

This example includes a cited plant-data table and synthetic demonstration records.
Open the CSV files directly or run from the repository root:

```sh
python3 analysis/bundle_access.py docs/data/example/manifest.json
python3 analysis/cleanup_example.py docs/data/example
```

[pulegone-table.csv](pulegone-table.csv) extracts table cells from the included
[XML source](PMC9143748.1.xml): 18 cells, including 16 values and two missing
entries. The source is Galán-Pérez and coauthors,
[DOI 10.3390/plants11101296](https://doi.org/10.3390/plants11101296), licensed
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The identity, prediction, observation and candidate-card files are synthetic.
They demonstrate data handling and do not describe real chemical effects.
[manifest.json](manifest.json) records the file hashes.
