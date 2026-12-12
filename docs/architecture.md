# Repository structure

| Location | Purpose |
| --- | --- |
| `pipeline/` | Retrieve, cache and normalize data from chemical databases. |
| `analysis/` | Build datasets, evaluate models and present results. |
| `data/reference/` | Source text used in compound selection. |
| `data/provenance/` | Manifests and hashes for saved results. |
| `docs/data/` | Small example, compound list and source metadata. |
| `scripts/` | Download selected source files and prepare local inputs. |
| `herbicide_target_tables/` | Source tables for herbicides and targets. |
| `prototype/` | Earlier standalone PubChem script. |
| `notes/notebooks/` | Follow-up notebook. |

The pipeline produces source-linked evidence for the analysis scripts. Analyses
keep measured observations separate from predictions and retain chemical identity,
units and missing values. See [data](data.md) for sources and
[reproduction](reproducibility.md) for setup.
