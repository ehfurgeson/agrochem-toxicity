# Agrochemical toxicity and allelochemical evidence

This project brings together chemical structures, toxicity data and plant-response
measurements to explore potential bioherbicides. Its models are research tools;
natural origin or a model score does not establish safety or field effectiveness.

## Start here

- [Set up and reproduce an analysis](docs/reproducibility.md)
- [Find data and source citations](docs/data.md)
- [Understand the repository](docs/architecture.md)
- [Use the data pipeline](pipeline/README.md)
- [Use the analysis scripts](analysis/README.md)

A clone includes code, an initial compound list and a small offline example. The
full research inputs and model outputs are not included; obtain the relevant
bundles from the maintainer to reproduce a particular result.

## Try the offline example

From the repository root, run:

```sh
python3 analysis/bundle_access.py docs/data/example/manifest.json
python3 analysis/cleanup_example.py docs/data/example
```

The example contains a cited plant-data table and synthetic demonstration records.
See the [example guide](docs/data/example/README.md) for details.
