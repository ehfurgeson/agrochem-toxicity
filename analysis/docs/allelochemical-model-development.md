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

## Structure models, calibration and selective rules

The bounded, prespecified comparison has 20 profiles across seven baseline/model
families: class prior, descriptor/Morgan/combined logistic regression, descriptor
and Morgan random forests, and Tanimoto nearest neighbors. Logistic C is 0.1, 1,
or 10; forests use 300 trees and minimum leaf sizes 1 or 3; neighbors use k=1, 3,
5 or 10. Two balanced logistic profiles are explicit sensitivity experiments.
Features use the existing structure processor and feature allowlists, including
radius-2, 2048-bit chiral Morgan fingerprints. Combined features include the
maintained formula features. No evidence, origin, source or toxicity metadata
enters predictors. Invalid exact forms abstain without changing their labels.

The main five outer folds compare each fixed profile on identical cases. Within
each outer training set, the other four frozen folds generate inner OOF scores.
Sigmoid mappings fit **only those inner training predictions and labels** and are
evaluated on the untouched outer fold. They are never evaluated on their own
fitting data as a generalization claim. Scaling and imputation stay inside each
training pipeline. Applicability uses only that fold's feature-supported training
references, retaining nearest positive/negative identities and similarities,
unseen scaffolds and descriptor-range violations.

A separate nested selector chooses a profile and screening rule using inner OOF
evidence only, then applies that choice to its outer test. Its pooled result is
the assessment of the selection procedure. Choosing the final candidate from
pooled development profiles remains exploratory; its best pooled score is not an
unbiased estimate of the final selected model. The calibration comparison and
family comparison remain development evidence, not qualification.

Negative screening requires score at most t and training similarity at least d.
The prespecified t grid is 0, .025, .05, .1, .15, .2, .3, .4, .5; d is 0, .3, .5,
.7. Threshold search uses deterministic, label-blind group representatives.
Coverage maximization first considers candidates meeting the descriptive 95%
upper-bound criterion; when none do, a clearly marked empirical-FOR-at-most-5%
fallback is evaluated. That fallback has no risk-control guarantee. All searched
rules are retained. Empty denominators stay undefined; invalid/out-of-domain cases
count in coverage and actual positives retained for review count in retention.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UV_CACHE_DIR=analysis/.uv-cache \
  uv run --project analysis --locked --offline python analysis/allelochemical_models.py \
  LABEL_RELEASE VALIDATION PRIMARY_JOINT_MODELS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UV_CACHE_DIR=analysis/.uv-cache \
  uv run --project analysis --locked --offline python analysis/allelochemical_models.py \
  LABEL_RELEASE VALIDATION CHEMISTRY_MODELS --protocol chemistry --no-nested
```

Outputs retain fixed-profile and nested-selected OOF predictions, per-fold/pooled
metrics, compound/group-representative denominators, all risk–coverage candidates,
inner selections, software versions and a full-development candidate artifact.
Candidate metadata pins training keys/groups, policy, feature conventions and
artifact hash. Artifacts are trusted local pickles; do not deserialize arbitrary
external files. Candidate selection does not freeze a deployable operating rule,
reserve future qualification cases or consume a qualification attempt.

## Policy and source-transfer sensitivity

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UV_CACHE_DIR=analysis/.uv-cache \
  uv run --project analysis --locked --offline python analysis/allelochemical_sensitivity.py \
  LABEL_RELEASE VALIDATION SENSITIVITY
```

Seven fixed canonical profiles evaluate P1-only, main P1/P2, permissive P1/P2/P3
and model-2 dietary-only cohorts on the frozen main memberships where supported.
Removing a positive route excludes that case; it never silently manufactures a
negative. Permissive labels remain separate from the main policy. The current
permissive cohorts have 56 positives. Dietary-only model 2 has 192 negatives;
tested-low-only has one and cannot support five folds. Primary-response-supported
positives number 12 in three protected components, also insufficient for five
folds. Their natural-occurrence support can still use secondary documentation;
the experiment is explicitly not an entirely primary-source-only evidence chain.
New permissive groups without existing main folds are reported rather than
silently assigned a favorable fold. Policy-specific scores have differing targets
or memberships and are not controlled evidence of model improvement.

The old all-sources design receives an explicit transfer stress: hold each
positive-bearing component out in full, retain every other source/chemical link,
and fit fixed profiles without tuning. The largest held component has 50 positives;
only three positives remain for training. These restricted, often single-class
holdouts are not five-fold validation or estimates of complete-cohort coverage.
Single-class discrimination metrics remain undefined. The stress preserves the
scientific consequence of the secondary ascertainment policy rather than hiding
it after obtaining more favorable chemistry folds.
