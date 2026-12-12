# Data

The project uses chemical structures, toxicity observations, plant-response data
and published literature. See [source citations and access](data/sources.md).

## Included in the repository

- [Compound selection and source references](data/initial-selection/README.md)
- [Small offline example](data/example/README.md)
- [Herbicide target tables](../herbicide_target_tables/README.md)
- [Source metadata and manifests](data/README.md)

## Obtain more data

List the files available through the download helper:

```sh
python3 scripts/fetch_reference_data.py --list
```

Choose an ID from that list and a data directory:

```sh
python3 scripts/fetch_reference_data.py --id duke-archive --data-root "$PWD"
```

The helper verifies file size and SHA-256, and refuses to overwrite a different
file. For PubChem acquisition and a cached rebuild, see the
[reproduction guide](reproducibility.md).

The full inputs and model outputs are not in the repository. Obtain the relevant
source snapshots, input tables and manifests from the maintainer. Keep API keys
and `.env` files out of shared data. Live database responses can change.
