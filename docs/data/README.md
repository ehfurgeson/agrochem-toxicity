# Access and reproduce the December research map

Start with the [reproduction guide](../reproducibility.md),
[data sources and citations](sources.md), [initial selection](initial-selection/README.md),
[recent release hashes](recent-releases.json), [historical manifest copies](manifests/README.md),
[offline example](example/README.md),
[dated presentation view](../../analysis/docs/ensemble-results-2026-12-02.md),
[release register](releases.csv), [file inventory](files.csv),
[dependency findings](dependencies.csv), [model registry](models.csv) and
[field dictionary](dictionary.md). The register records local inspection on
2 December 2026; it is not a published data archive.

| Reader goal | Available now | Access route and limit |
| --- | --- | --- |
| Inspect without Python | Tracked real CC BY pulegone Table 2 plus source XML; synthetic classifier/hazard/plant/card CSVs | Open [example](example/README.md) offline. Synthetic integration rows demonstrate wiring only. |
| Analyze real model results | Versioned local classifier OOF tables, oral/Daphnia predictions, other-endpoint scores and memberships; per-file sizes and digests in the register | Obtain an authorized copy of the exact bundles from the research maintainer. No stable public release asset exists. Provider rights are unknown unless explicitly documented. Model score inspection and full fit replay are separate. |
| Recompute from curated inputs | Both locked projects, exact classifier recipe, plant source adapter and endpoint recipes | Supply the data root, validate consumed products, then rebuild into a fresh output directory. Local replay outcomes are in the [implementation audit](../../analysis/docs/ensemble-implementation-2026-12-02.md). |
| Recreate original curated inputs | Recursive dependency assertions, source registries, acquisition adapters and provider locators | Recover original versioned snapshots and manual review decisions. Missing or mismatched dependencies remain named in the register; a live query is a new acquisition, not the historical bytes. |

No input is selected because its directory has the newest date. Both classifier
cohorts share 77 positives but have different comparator populations. The
original adoption and later classification scopes remain linked in
[trace.csv](trace.csv). Held records, historical products and unsupported model
tasks remain visible. Additional endpoint archives mix numeric targets and binary
alerts; do not pool them as a safety score.

## Portable verification

The standard-library [bundle_access.py](../../analysis/bundle_access.py) verifies
products by default. `--dependencies` checks input/code/lock assertions separately;
`--recursive` also traverses hash-linked upstream manifests. It never rewrites a
manifest, executes imported code or loads a pickle. Missing files, hash mismatches,
absolute paths without mappings and escaping paths produce a nonzero exit.

```sh
python3 analysis/bundle_access.py docs/data/example/manifest.json
python3 analysis/cleanup_example.py docs/data/example
python3 analysis/bundle_access.py /supplied/data/RELEASE/manifest.json \
  --data-root /supplied/data --mapping /tmp/research-roots.json --dependencies
```

A mapping file has this structure; replace the example roots with explicitly
approved locations and the prefix actually recorded in the supplied manifest:

```json
{
  "roots": {"/archive/historical-checkout": "/supplied/data"},
  "files": {
    "/archive/other-location/source.csv": {
      "root": "/supplied/provider-snapshots",
      "path": "version-1/source.csv"
    }
  }
}
```

Relative inputs resolve from `--data-root`; relative products from their manifest
folder. Absolute references need a matching historical root or exact file mapping,
even when they exist locally. Duplicate basenames never establish equivalence.
Digest assertions must match the mapped bytes. Code/lock drift cannot be waived
by verifying a scientific product; restore the original code/environment for exact
historical replay, or make a separately versioned reconstruction.

## Refresh the metadata from an authorized data root

Use a fresh output folder for each command; publication and transfer are separate
custodian actions. Supply each original root explicitly. Neither command packages
source bytes. Keep original manifests and unknown producing commits intact.

```sh
python3 analysis/release_registry.py docs/data/release-seeds.json /tmp/new-register \
  --data-root /supplied/data --historical-root /archive/historical-checkout
python3 analysis/ensemble_report.py /tmp/new-presentation-data --data-root /supplied/data
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/within_task_ensemble.py docs/data/ensemble-comparisons.json \
  /tmp/new-comparisons --data-root /supplied/data
```

The first command inventories selected seed bundles and recursive declared inputs,
including unmanifested bundle members. It cannot discover undeclared dependencies
or establish redistribution terms. The second verifies the particular products
used for model/claim indices and the original-to-scoped trace; it does not claim
upstream replay. The third compares fixed equal means against their two component
profiles on common saved development cases; it cannot promote a predictor.
Daphnia intervals resample whole saved joint folds, a deliberately coarse grouping.

## Recovery queue

The dependency table gives expected digests and all affected manifests. Five canonical locators were missing in the initial audit. All five were then
recovered byte-for-byte from the pinned sibling revision; [recoveries.csv](recoveries.csv)
records the exact Git commit, path and expected digest. The canonical register
keeps its original location findings; the recovery map resolves them explicitly.
The affected locators are:

* `analysis/resources/natural_rescreen_evidence.csv` → historical natural rescreen
  and downstream joint catalog diagnostics; recover the original reviewed ledger.
* `analysis/resources/annona_primary_review_2026-11-18.csv` and
  `analysis/resources/limonene_primary_review_2026-11-18.csv` → reviewed public
  panel and its downstream screens; recover the original adjudications.
* Bare `evidence_release.py` and `public_toxicity.py` in `public-cohorts-v2` →
  exact producing code is unmapped. The basename `analysis/evidence_release.py`
  is not an automatic substitute; `feat/import-coverage` is a recovery lead.

Recreate the local recovery without changing any maintained module or ledger:

```sh
python3 analysis/recover_release_inputs.py docs/data/recoveries.csv /tmp/recovered-inputs
```

This reads Git blobs, verifies all expected digests before writing, and emits an
exact-file `mapping.json` for `bundle_access.py`. Add explicitly approved root
mappings for any other historical absolute references. The pinned revision must
be present in the supplied Git history; otherwise obtain an authorized copy from
the maintainer. Recovered Python files are not imported or executed. Source
recovery does not establish replay of a historical estimator.

These are missing **locators**, not missing bytes after the verified recovery.
Historical code and lock mismatches are listed independently. The catalog's
three sibling-branch generators were compared by path; none was ported for this
release. Broad catalog inference awaits frozen task rules, support and a pinned
catalog archive. Unknown rights and restricted upstreams block public packaging
of the affected real tables, not access to the tracked example.
