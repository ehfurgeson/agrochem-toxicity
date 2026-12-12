# Reproducing and extending the analyses

The repository contains the analysis code, locked environments, reviewed policy
files, the [original 178-row selection](data/initial-selection/README.md), and a
small [real-data example](data/example/README.md). It does **not** contain the
complete historical research data or frozen model outputs. There is currently no
published download location for those bundles. A fresh clone can inspect the
example or start a new data collection; it cannot reproduce every reported model
result until the matching reviewed data and snapshots are supplied.

## Choose a result

| Result / workflow | Start from a clone | Additional data and instructions |
| --- | --- | --- |
| Pulegone table and synthetic candidate cards | Fully included | [Offline example and commands](data/example/README.md); no network or scientific environment required. |
| Initial compound/PubChem analysis | The historical selection and endpoint policies are included | Follow [new acquisition](#start-a-new-pubchem-acquisition), or obtain the exact PubChem snapshots, descriptor cache and optional EPA identity decisions from the maintainer for historical reconstruction. |
| Current Model 1 membership refit | Code and source-specific reviews are included | The previous `ppis-sniff-v3` release and pinned ChEMBL/activity snapshots are local. See [current model inputs and command](../analysis/docs/model1-data-expansion-progress.md#chembl-source-membership-successor--current-model-1). Earlier book, Duke, Sukhoverkov and PPIS reviews form its dependency chain. |
| Model 1 PyCaret benchmark | Code and a separate Python 3.11 lockfile are included | Obtain the cited label release, original evaluation labels/partitions, and comparison release; see [benchmark commands](../analysis/docs/pycaret-model1.md#reproduction-and-local-artifacts). |
| Mammalian and Daphnia toxicity expansion | Source ledger and scripts are included | Supply the exact NICE workbooks, ECOTOX archive, earlier frozen cohorts and split memberships, plus reviewed source-stage exports and identity caches. See [toxicity sources and commands](../analysis/docs/toxicity-expansion-progress.md#reproduction-and-evidence-contract). The December 9 oral cohort has the [documented tested-form issue](repository-review-2026-12-10.md#oral-source-finding). |
| Toxicity formula/PyCaret comparisons | Code and both analysis and PyCaret locks are included | The historical endpoint cohorts, models' saved splits, aquatic releases and imported NICE files are required; follow the [formula benchmark guide](../analysis/docs/toxicity-formula-pycaret.md). |
| Plant responses, evidence cards and ensembles | Policies, reviews and illustrative example are included | Obtain the relevant reviewed releases, native observations, splits and saved predictions; see [plant reproduction](../analysis/docs/plant-response-modeling.md#reproducing-the-phase) and the [release register](data/README.md). |
| COCONUT/LOTUS catalog screen | Screening scripts are present | Supply the exact catalog files and frozen model/cohort inputs listed in [recent-releases.json](data/recent-releases.json); the current provider catalogs may have changed. |

For sources and citations see the [data source catalog](data/sources.md). For
older outputs use the [result inventory](results.md),
[release register](data/releases.csv) and [dependency table](data/dependencies.csv).
The [recent release index](data/recent-releases.json) records selected December
9–10 manifest input/product hashes, including the catalog screen. It replaces
historical absolute checkout prefixes with `{checkout}` and is **not** the
original manifest or a complete transitive graph. Hashes for the original
manifests let a custodian identify them; a null checkpoint means no producing
commit was recorded in that manifest. Product paths are relative to the named
release unless already qualified. Browse the
[byte-for-byte manifest copies](data/manifests/README.md) for full assertions.
For all runs retain original manifests, their recursive dependencies,
acquisition metadata and lockfiles.

## Set up the environments

Run commands from the repository root. Install [uv](https://docs.astral.sh/uv/)
and use Python **3.12 or later** for the pipeline and analysis projects. The
separate PyCaret benchmark requires **Python 3.11**. Sync only the environments
needed for your workflow:

```sh
uv sync --project pipeline --locked
uv sync --project analysis --locked
uv sync --project analysis/pycaret_benchmark --python 3.11 --locked
```

Syncing downloads packages; the maintained frozen-analysis commands generally
use `--offline` after setup. A historical run may require the code and lockfile
at its recorded commit, and some older manifests do not identify that commit.
Record platform, Python and dependency versions, thread counts, random seeds,
input hashes and exact commands when making a new release.

## Download selected pinned provider files

The standard-library helper lists ten explicitly identified files and fetches
only the ones requested. Its manifest gives each source, citation, recorded
destination, byte count and SHA-256. It needs Python 3.9+ and HTTPS access.

```sh
python3 scripts/fetch_reference_data.py --list
python3 scripts/fetch_reference_data.py \
  --id duke-archive --id duke-dictionary --id toxref-pod \
  --data-root "$PWD" > /tmp/agrotox-source-receipts.jsonl
```

Use another `--data-root` to keep sources outside the checkout; their recorded
repository-relative paths will be created below it. Choose the files relevant to
your task instead of fetching all ten. Each JSON line records the source and
verification outcome. A matching existing file is reused. A changed provider
response, HTML error, incomplete download or differing existing file is rejected;
no existing file is overwritten. A provider may remove a URL or regenerate an
archive, in which case obtain the original bytes through an authorized archive
and compare hashes. The helper does not unpack files, collect all source
snapshots, infer licenses or recreate manual reviews.

For Sukhoverkov, `--id sukhoverkov-dataset1` obtains the relevant
`RA-011-D1RA00914A-s002.xlsx` directly from the versioned PMC Open Access
archive. Its expected hash is checked against the source file documented in the
[source guide](../analysis/docs/compound_sources.md#sukhoverkov-commercial-reference-batch--2026-12-09).
Never use an archive's member paths without inspecting them first.

Other source access routes, including NICE, ECOTOX, NPASS, ChEMBL and EPA, are
listed in the [catalog](data/sources.md) and
[toxicity source ledger](../analysis/resources/toxicity_expansion_sources.json).
Current downloads may differ from historical responses, even when their names
and versions look similar.

## Start a new PubChem acquisition

This is a new collection using the historical query list, not a byte-for-byte
historical replay. It requires a network connection and the pipeline environment.
Choose a clean directory, then copy the tracked selection and request snapshots:

```sh
PROJECT_WORK="$(mktemp -d "${TMPDIR:-/tmp}/agrotox-new-run.XXXXXX")"
mkdir -p "$PROJECT_WORK/inputs"
cp docs/data/initial-selection/compounds.csv docs/data/initial-selection/compound_classes.csv "$PROJECT_WORK/inputs/"
uv run --project pipeline --locked python pipeline/examples/fetch_snapshots.py \
  --data "$PROJECT_WORK/inputs" --input "$PROJECT_WORK/inputs/compounds.csv"
```

The loader merges case-only duplicates. Acquisition logs each query and returns
a nonzero status for retrieval errors. Review unresolved identities and failed
requests before using the results. If the required validated snapshots exist,
the following performs a **new PubChem-only** cached rebuild into a separate
directory:

```sh
uv run --project analysis --locked python analysis/rebuild.py \
  --source "$PROJECT_WORK/inputs" --output "$PROJECT_WORK/outputs"
```

This acquisition does not supply the historical computed-descriptor cache, EPA
identity crosswalk, CompTox/ToxCast coverage, manual adjudications or later
modeling cohorts. Missing descriptors remain missing and optional EPA outputs
are absent. The new results will differ from the historical, EPA-enriched runs.
See the [cached analysis contract](../analysis/docs/cached-analysis.md) and
[data guide](data.md) before interpreting them.

## Recover and verify an exact historical bundle

1. Obtain an authorized transfer of the relevant release **and its recursive
   inputs** from the research maintainer. Ask for the original raw snapshots,
   source metadata, manual decisions, manifests, product tables, software and
   matching code/lockfiles. No shared archive URL is currently recorded.
2. Use the original manifest and explicit historical-to-local path mappings with
   [bundle_access.py](../analysis/bundle_access.py); the
   [verification guide](data/README.md#portable-verification) shows the command
   and mapping format. A verified result file is not proof that its entire
   analysis can be refitted.
3. Some source review JSON files themselves contain historical absolute paths.
   Manifest mappings apply to `bundle_access.py`, not automatically to every
   importer. After relocating the matching snapshots, create a **separate copy**
   of the review with the absolute paths rewritten. For example, replace the
   placeholders below with the prefix in the review and the root containing the
   transferred files:

   ```sh
   python3 scripts/relocate_review.py analysis/resources/duke_sniff_identity_review_2026_12_09.json \
     /tmp/agrotox-duke-review-relocated.json \
     --from-root /path/from/original/checkout --to-root "$PWD" --check-snapshots
   ```

   This checks recognized `path`/`sha256` pairs and absolute-path-to-hash
   entries, refuses a pre-existing output, and prints original and new review
   hashes. It does not validate every possible field in arbitrary reviews.
   Relative paths are interpreted from the command's working directory. Use the
   new copy only for a separately documented reconstruction; the original
   manifest's review hash will not match it. Where an importer or a local report
   driver is absent, recover its exact version from the maintainer or recorded
   Git history before claiming a replay.
4. Follow the result-specific command and use fresh output directories. Report
   missing files, mismatched hashes, unresolved identities or code/lock drift;
   do not silently substitute a similarly named current source file.

The existing [recovery map](data/recoveries.csv) can recover five specific old
locators from a pinned Git revision; it does not replace the remaining data.
Some source files have unknown or restricted redistribution terms. The tracked
book transcription itself contains an exclusive copyright notice, and no
redistribution permission is recorded. The transcription is tracked and is
therefore exposed wherever the repository is public. Confirm redistribution
rights with the maintainer for the repository and any source bundles.
