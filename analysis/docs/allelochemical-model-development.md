# Development of the two allelochemical membership models

The accepted policy-v2 labels, source cells and remaining holds in
`review-reconciliation-v4/` are the source of truth. The cohorts contain 53
positives and 60 commercial comparators (model 1), and 53 positives and 193 natural
comparators (model 2). Development is justified; independent qualification remains
unrun. Repository-only comparator searches do not certify universal inactivity.

## Provenance and validation

`allelochemical_validation.py` audits every protected documentation edge against
the evidence ledger. An edge is classified as secondary only when all its ledger
records explicitly carry `reviewed_traceable_secondary`. Unknown source dependence
remains protected. No edge is removed because of a model score or favorable fold.
The original labels, source ledgers and old grouping releases remain unchanged.

Three complementary global protocols are frozen before fitting:

- `primary_joint`: exact identity, connectivity, nonempty/non-acyclic scaffold,
  original-study lineages and unresolved source dependencies remain protected.
  Verified secondary documentation is retained as ascertainment metadata.
- `chemistry`: identity/connectivity/scaffold protection only; a development
  sensitivity that can share experimental sources across folds.
- `all_sources`: the previous full connected-component design, including both
  secondary references. Its five-fold support deficit remains reported.

The audited book edge joins 46 positive structures, and the 2013 review supplies
a second secondary-documentation edge. Chemistry-only grouping has 27 positive
components; primary-joint grouping has 22; all-sources grouping has three.
Removing the book edge alone yields the previously reported 21, whereas the
provenance audit classifies both secondary sources. These are protected graph
components, **not certified independent experiments**. Missing original-study
lineage stays unknown. Both main tasks have both classes in all five main
training and validation folds. Assignment is shared globally across tasks, using
one deterministic seed (20261202); folds are not searched for favorable scores.

Run from the repository root, with fresh output directories:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/allelochemical_validation.py LABEL_RELEASE VALIDATION
```

Products include source edge types and reasons, all three group registries,
explicit support counts, fold memberships and a hashed validation design. All
current compounds are development data; no untouched qualification membership
or independence claim is created by this protocol.
