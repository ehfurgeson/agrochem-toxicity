# Manifests

[index.csv](index.csv) maps original locations to stored manifest copies and
SHA-256 hashes. Manifests list inputs and outputs; they do not include the full
research data. Identical files can share one copy.

Use `python3 analysis/bundle_access.py --help` to verify a supplied bundle. Some
original paths and code versions require explicit mappings or files from Git
history. See the [reproduction guide](../../../docs/reproducibility.md).
