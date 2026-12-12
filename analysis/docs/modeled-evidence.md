# Experimental and predicted evidence

The evidence workflow keeps observations and external model predictions in
separate datasets. Use [collect_evidence_sources.py](../collect_evidence_sources.py)
to collect source files and [evidence_release.py](../evidence_release.py) to
prepare a bundle. Run either script with `--help` for its arguments.

Experimental oral data requires a rat, oral LD50 measurement with a positive
exact value in mg/kg, a source reference and a valid single-component structure.
Censored, missing, predicted and incompatible records remain separate. Repeated
records are deduplicated before per-structure aggregation.

Predicted data uses the provider's CATMoS LD50 estimate and applicability-domain
flag. Predictions are not treated as measurements or independent validation.
Chemical forms and source identifiers are preserved; missing values are not zero.

[evidence_models.py](../evidence_models.py) evaluates the two datasets separately
using grouped folds. Source records, exclusions and hashes are retained in each
bundle. See [data sources](../../docs/data/sources.md) for attribution.
