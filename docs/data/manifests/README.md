# Historical manifest copies

This folder contains byte-for-byte copies of selected local release manifests
and one import reconstruction record. They make the original input/product
assertions available on GitHub; they do not contain the research datasets,
trained models or output tables. [index.csv](index.csv) maps each flattened
filename to its original repository-relative location, SHA-256 and size.

The originals retain paths from the machines on which they were created. Some
manifest fields are relative to the original release folder; copying a manifest
here does not relocate its inputs or products. Obtain the corresponding data
bundle and its original directory layout before using the
[verification workflow](../README.md#portable-verification). Several older
manifests do not identify a producing commit; do not infer one from this copy.

The [December 1 project review](../../comprehensive-project-review-2026-12-01.md#16-canonical-release-and-source-register)
links its 50 selected manifests individually. The
[December 9–10 index](../recent-releases.json) points to additional copied
manifests and summarizes their declared inputs and products. The
[source catalog](../sources.md) and [reproduction guide](../../reproducibility.md)
explain access and scientific provenance.
