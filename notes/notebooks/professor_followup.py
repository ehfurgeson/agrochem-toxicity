"""Professor follow-up: halogen attribution, fingerprint classifiers and comparator review."""
# Serialized marimo cells use display expressions and explicit returns.
# ruff: noqa: B018, PLR1711

import marimo

__generated_with = "0.25.2"
app = marimo.App(
    width="full",
    app_title="Research findings · professor follow-up",
)


@app.cell
def _():
    import hashlib
    import json
    from pathlib import Path

    import altair as alt
    import marimo as mo
    import polars as pl
    from sklearn.metrics import balanced_accuracy_score, roc_auc_score

    root = Path(mo.notebook_location()).parents[1]
    diagnostic_dir = root / "analysis/outputs/professor-followup-2026-11-04-final"
    dietary_dir = root / "analysis/outputs/dietary-review-2026-11-04-final"
    return (
        alt,
        balanced_accuracy_score,
        diagnostic_dir,
        dietary_dir,
        hashlib,
        json,
        mo,
        pl,
        roc_auc_score,
        root,
    )


@app.cell
def _(mo):
    mo.md("""
    ---
    # Research findings in response to the professor's requests
    **Presentation overview · 5 November 2026**

    **Research question:** Can molecular formulas and chemical fingerprints help
    distinguish herbicides, allelopathic compounds and benign comparison compounds?

    **Current finding:** Formula and fingerprint models distinguish the selected
    herbicide and natural-product groups well. Prediction of actual plant activity
    or toxicity, and the proposed three-group ordering, remain unvalidated.
    """)
    return


@app.cell
def _(mo, model_metrics_verified, reports):
    assert model_metrics_verified
    _r = {r["profile"]: r for r in reports.to_dicts()}
    _formula = _r["formula_pca"]
    _without = _r["composition_without_halogens"]
    _logistic = _r["morgan_logistic"]
    _forest = _r["morgan_forest"]
    mo.md(f"""
    ## 1. Which features explain the strong formula result?

    The original result was reproduced on **171 compounds: 55 selected herbicides
    and 116 selected natural products**. All compared models used the same five
    test folds, keeping compounds with the same core structure (scaffold) together.
    Balanced accuracy uses a 0.5 classification cutoff; AUROC measures ranking across cutoffs.

    **Halogens contribute substantial signal:** F/Cl/Br/I occur in **37/55** selected
    herbicides and **1/116** natural products. Recalculating formula features without
    these elements reduced AUROC from **{_formula['roc_auc']:.4f} to {_without['roc_auc']:.4f}**
    and balanced accuracy from **{100*_formula['balanced_accuracy']:.2f}% to {100*_without['balanced_accuracy']:.2f}%**.
    The remaining separation shows that halogens are not the only useful information.

    The formula model uses 27 composition features. PCA compresses correlated
    variables before fitting. A separate logistic model without that compression
    had nearly the same AUROC. Its strongest standardized coefficients involved
    **nitrogen count, chlorine count, number of distinct elements, carbon count
    and oxygen count**. Nitrogen/chlorine counts were associated with selected
    herbicides; oxygen count was associated with natural products. These are
    statistical associations in this collection, not demonstrated causes of activity.

    ## 2. Chemical fingerprints and logistic/random forest classifiers

    RDKit generated **2048-bit Morgan fingerprints** from usable SMILES, encoding
    local atom neighborhoods. Fingerprints exist for **174/176 original compounds**
    (two multicomponent entries were excluded), all **154 assay candidates** and all
    **40 dietary candidates**. The model comparison below uses the same **171
    formula-eligible compounds** for fairness; three additional charged structures
    have fingerprints but unsupported formula features.

    | Model on the matched source-selection cohort | AUROC | Balanced accuracy |
    | --- | ---: | ---: |
    | Formula logistic regression, original PCA pipeline | {_formula['roc_auc']:.4f} | {100*_formula['balanced_accuracy']:.2f}% |
    | Morgan fingerprint logistic regression | {_logistic['roc_auc']:.4f} | {100*_logistic['balanced_accuracy']:.2f}% |
    | Morgan fingerprint random forest | {_forest['roc_auc']:.4f} | {100*_forest['balanced_accuracy']:.2f}% |

    The fingerprint models performed well but did not improve balanced accuracy
    over the formula baseline under these fixed settings. **They separate selected
    herbicides from selected natural products; they have not yet been tested as
    herbicide-versus-verified-benign classifiers.** The first recommended paper
    proposes MAP4, a different fingerprint that has not been benchmarked here.
    """)
    return


@app.cell
def _(deeper_audit, mo, release_audit, triage_manifest):
    _c = triage_manifest["counts"]
    _a = deeper_audit["conditional_counts_NOT_APPROVED"]
    _latest = release_audit["effective_conditional_counts_NOT_APPROVED"]
    mo.md(f"""
    ## 3. Benign comparison candidates and manual review

    A **40-compound pilot** was prepared, rather than a 200-compound verified list.
    The requested four-column TSV contains names, PubChem IDs, SMILES and InChIKeys.
    All 40 structures passed PubChem/RDKit identity consistency checks. That checks
    the structure records, not their biological safety.

    Preliminary review used **95 saved source requests**, food-use evidence,
    chemical-hazard records and selected toxicity/interaction passages. It yielded
    **{_c['provisional_dietary_shortlist']} provisional dietary candidates,
    {_c['priority_review']} priority-review cases and
    {_c['exclude_presumed_plant_negative']} exclusions from a presumed plant-inactive group**.
    These are review priorities: **none has an accepted high-dose-safety or
    plant-inactivity label**. Exact occurrence, exposure, population and source
    restrictions still require human verification.

    ## 4. Evidence for actual plant activity and the three-group comparison

    The deeper source review covers **154 compounds, 157 observations and 14
    publications**. The earlier package proposed {_a['active']} active and
    {_a['inactive']} low-response cases across three separate assay policies.
    **The new 5 November release flags a structure conflict for Li compound 7b
    (CHEMBL2253255): the reported source allyl group differs from the frozen
    cyclopropyl group.** Its activity must be held until the original drawing/SI
    and mapping are checked. Current scenarios therefore contain **{_latest['active']}
    conditional active, {_latest['inactive']} low response, {_latest['unknown']} gray,
    {_latest['not_assessed']} unassessed and {_latest['identity_hold']} identity hold**;
    none is approved for training.

    **What the new release adds:** independent retrieval reproduced **15 full
    database identity matches** (four fungal ophiobolins, 11 pesticide records)
    and one connectivity-only comparison with unresolved geometry. Of 24 Li
    compounds, 21 have reported substituent consistency, one has the 7b conflict,
    7w remains unresolved and the comparator needs a geometry check. All 24
    reported response bands agree with the old records; that does not prove the
    response belongs to the frozen structure. No original Li figures/SI were
    independently visually verified in this audit.

    The 11 additional natural-product names yielded **five PubChem identity
    candidates with new fingerprints and six unresolved name searches**. Source
    drawing matches and activity/occurrence labels remain unverified. The accessible
    2021 leaf study adds bounded weak/no-lesion leads, with punctured/intact leaves
    and dose recorded separately; these are not general plant-inactivity labels.

    **No new activity model was fitted.** Accepted labels remain zero. Even after
    excluding the identity hold, the proposed Li negatives span only two scaffolds
    and fail the current three-/five-fold checks. Existing selection-model results
    are unchanged: the held compound was not in that model cohort.

    **The herbicide–allelopath–benign comparison has not yet been completed.**
    Natural occurrence, allelopathic effects, dietary tolerance and plant inhibition
    are different attributes and can overlap. There is no evidence yet that the
    allelopaths occupy a numerical middle position. The four ophiobolin occurrence
    leads are useful candidates for a natural-active review, not established benign
    controls or a verified ecological allelopathy group.
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 5. Work still required

    1. **Define the study claims and groups.** Agree what counts as plant activity,
       low response, allelopathy and a benign dietary comparison, including the
       relevant species, dose, duration and endpoint. General toxicity needs its
       own measured endpoint and labels.
    2. **Verify the evidence and accept labels.** Resolve Li 7b first, then 7w and
       the comparator geometry; visually validate the other 21 Li assignments.
       Match each plant result to its exact source structure and table cell. Check the dietary candidates against
       exact occurrence and exposure evidence. Keep unresolved cases unknown.
    3. **Broaden independent chemistry.** Li 2006's proposed low-response cases
       span only two scaffolds; He's known subset spans two scaffolds altogether.
       Both fail the present three-/five-fold scaffold checks, even if the proposed
       labels are eventually verified. More independent negative-bearing families
       and publications are needed.
    4. **Evaluate the requested biological comparison.** Once labels and study
       roles are accepted, compare formula and fingerprint logistic/forest models
       on matched holdouts. Reserve independent compounds/publications, assess
       calibration and chemical-domain limits, and test the allelopath ordering
       without building that order into the labels.

    **Methods reading:** [MAP4 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7291580/),
    [fingerprint review](https://www.sciencedirect.com/science/article/pii/S135964462200349X),
    [RDKit fingerprint tutorial](https://greglandrum.github.io/rdkit-blog/posts/2023-01-18-fingerprint-generator-tutorial.html).

    ---
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    # Verification: exact next actions
    **Working instructions, separate from the presentation findings above.**

    An editable pack is ready at
    `analysis/outputs/manual-verification-2026-11-05/`.
    The full instructions are in `analysis/docs/verification-checklist.md`.
    Original source files remain unchanged; no human decisions have been filled in.

    **New priority:** resolve Li **7b / CHEMBL2253255** first. The latest release
    reports an allyl-versus-cyclopropyl discrepancy; keep activity unknown until
    original PDF/SI and chemistry review resolve it. Then check 7w and KIH-6127
    geometry. See `analysis/docs/verification-release.md` and the section 6c tables.

    **For the Li/He plant-assay compounds:**

    1. Start with `assays/li2006_source_mapping.csv` (24 rows), then review
       `he2011_source_mapping.csv` (58 rows) separately. Obtain each original PDF/SI.
    2. Compare the paper's structure with the matching computed SVG sheet in
       `assays/structure_drawings/`. Record the paper compound number, structure
       page and exact match/unresolved/conflict decision. Get chemistry help if unsure.
    3. Find that compound's exact result row and species/dose/application column.
       Save a cited excerpt and transcribe the original symbol, grade or inequality.
    4. Record species/stage, rate and units, application mode, duration, controls
       and replication from the methods. Record missing details and conflicts explicitly.
    5. Agree a source-specific decision rule with the research lead. Record human
       reviewer/date, the accepted policy and approval reference. Unresolved evidence
       remains unknown; a low response applies only to the declared assay conditions.
    6. Transfer only accepted decisions into separately versioned seven-column
       label files, one policy per file. Run `analysis/validate_activity_proposal.py`
       with the frozen latest audit (exact command in the release assessment).
       It checks the new hold as well as schema; passing does not verify scientific
       approval. Broaden scaffold support before activity modeling.

    **For the 40 dietary candidates:**

    1. Use `dietary/triage_reference.csv` to prioritize review; start with the 12
       provisional cases. Edit `dietary/review.csv`, not the frozen original.
    2. Define a specific population, oral amount/units, duration and endpoint.
       Match the exact compound/form and document occurrence in the claimed organism.
    3. Read the primary exposure evidence and each flag in context. Record the
       dose, route/time, restrictions, citation, reviewer and bounded decision.
       Food use and absence of warnings alone do not establish high-dose safety.
    4. Obtain separate suitable plant-assay evidence before calling any dietary
       candidate plant-inactive. The four natural-active occurrence leads likewise
       require their own identity, activity and ecological-role checks.

    ---
    """)
    return


@app.cell
def _(diagnostic_dir, dietary_dir, hashlib, json, mo, pl):
    mo.stop(
        any(not (p / "manifest.json").exists() for p in (diagnostic_dir, dietary_dir)),
        mo.md("""The local bundles are missing. Follow `analysis/docs/diagnostics-review.md`
        and `analysis/docs/compound_sources.md` to obtain or build the inputs.
        This notebook never retrieves identities, fits models or writes research data."""),
    )
    audit_rows = []
    for _directory in (diagnostic_dir, dietary_dir):
        _manifest = json.loads((_directory / "manifest.json").read_text())
        for _path, _expected in _manifest["output_hashes"].items():
            _file = _directory / _path.split("/")[-1]
            _ok = _file.exists() and hashlib.sha256(_file.read_bytes()).hexdigest() == _expected
            if not _ok:
                raise ValueError(f"Frozen output hash mismatch: {_file}")
            audit_rows.append({"bundle": _directory.name, "product": _file.name, "hash": "verified"})
    reports = pl.read_csv(diagnostic_dir / "reports.csv")
    oof = pl.read_csv(diagnostic_dir / "oof.csv")
    cohort = pl.read_csv(diagnostic_dir / "cohort.csv")
    coefficients = pl.read_csv(diagnostic_dir / "coefficients.csv")
    permutations = pl.read_csv(diagnostic_dir / "permutations.csv")
    dietary_review = pl.read_csv(dietary_dir / "review.csv")
    overlaps = pl.read_csv(dietary_dir / "overlaps.csv")
    return (
        audit_rows,
        coefficients,
        cohort,
        dietary_review,
        oof,
        overlaps,
        permutations,
        reports,
    )


@app.cell
def _(balanced_accuracy_score, cohort, mo, oof, reports, roc_auc_score):
    # Recompute metrics and audit fold/scaffold integrity independently of model code.
    _folds_by_id = {}
    _folds_by_scaffold = {}
    for _row in oof.to_dicts():
        if _folds_by_id.setdefault(_row["compound_id"], _row["fold"]) != _row["fold"]:
            raise ValueError("Profiles do not share folds")
        if _folds_by_scaffold.setdefault(_row["scaffold"], _row["fold"]) != _row["fold"]:
            raise ValueError("Scaffold leakage")
    for _report in reports.to_dicts():
        _rows = oof.filter(oof["profile"] == _report["profile"])
        if _rows.height != cohort.height or _rows["compound_id"].n_unique() != cohort.height:
            raise ValueError("Incomplete held-out cohort")
        if set(_rows["compound_id"]) != set(cohort["compound_id"]):
            raise ValueError("Mismatched held-out cohort")
        _y, _p = _rows["label"].to_numpy(), _rows["probability"].to_numpy()
        if abs(roc_auc_score(_y, _p) - _report["roc_auc"]) > 1e-12:
            raise ValueError("AUROC mismatch")
        if abs(balanced_accuracy_score(_y, _p >= .5) - _report["balanced_accuracy"]) > 1e-12:
            raise ValueError("Balanced accuracy mismatch")
    model_metrics_verified = True
    mo.md("""# Supporting analysis and source evidence
    The sections below document the methods, model comparisons, errors, dietary
    triage and deeper assay-review audit behind the presentation findings.

    Frozen model products passed their saved SHA-256 checks. All eight held-out
    AUROC/balanced-accuracy pairs were recomputed, shared compound/fold assignments
    checked and scaffold leakage rejected. The triage and deeper-review sections
    verify their own saved audit products. This notebook reads evidence; it does
    not retrieve compounds, fit models, assign labels or edit the working copies.
    """)
    return (model_metrics_verified,)


@app.cell
def _(mo):
    mo.md("""
    ## 1. Define exactly what the existing result measures

    The evaluation cohort is **55 selected herbicides and 116 selected natural
    products**, after the established identity/formula eligibility and deduplication
    policy. The prepared selection was larger (176); this diagnostic uses the same
    complete 171-compound cohort as the older ablations. Source membership=1 means
    selected herbicide; source membership=0 means selected natural product.

    Five fixed **scaffold-held-out** folds keep compounds with the same RDKit
    scaffold together. The same compounds/folds are used for every profile.
    Training-only preprocessing avoids exposing the held-out compounds to fitting.
    No seed/threshold/hyperparameter search was performed; the cutoff remains 0.5.
    All acyclic chemistry shares the ACYCLIC group under the existing policy.

    AUROC measures ranking; balanced accuracy averages sensitivity and specificity
    at the chosen cutoff. They answer different questions. High selection accuracy
    can reflect how the lists were assembled, rather than herbicidal efficacy.
    """)
    return


@app.cell
def _(cohort, mo):
    halogen_counts = cohort.group_by("label", "halogen_present").len().sort("label", "halogen_present")
    mo.vstack([
        mo.md("""## 2. Test the halogen hypothesis
        **37/55 selected herbicides have halogens, versus 1/116 natural products.**
        Presence alone reaches 83.21% balanced accuracy, so it is a strong clue.
        It does not recover all the original performance.

        Two ablations distinguish direct columns from indirect composition clues:
        (a) drop F/Cl/Br/I counts and fractions;
        (b) additionally recalculate element count, atom count and all remaining
        fractions without halogens. The stricter ablation still reaches
        **0.9130 AUROC / 82.15% balanced accuracy**. This supports additional signal.
        It does not establish causal elemental effects, or chemically simulate
        replacing halogens in real molecules.
        """),
        mo.ui.table(halogen_counts, selection = None),
    ])
    return


@app.cell
def _(alt, mo, reports):
    comparison_chart = alt.Chart(alt.Data(values = reports.unpivot(
        on = ["roc_auc", "balanced_accuracy"], index = "profile", variable_name = "metric",
        value_name = "score").to_dicts())).mark_bar().encode(
            y = alt.Y("profile:N", title = None),
            x = alt.X("score:Q", scale = alt.Scale(domain = [0, 1]), title = "Held-out score"),
            color = "metric:N", row = "metric:N", tooltip = ["profile:N", "score:Q"],
        ).properties(width = 720, height = 230)
    mo.vstack([
        mo.md("""## 3. Compare formula and fingerprint classifiers
        Morgan fingerprints describe local atom environments up to radius 2 in
        **2048 binary bits**, with chirality included. They use the existing RDKit
        generator; the first linked paper proposes **MAP4**, a different fingerprint.
        MAP4 was not added or benchmarked here.

        Raw Morgan logistic uses class-balanced L2 logistic regression, C=1, without
        scaling or PCA. The forest uses 500 trees, minimum leaf size 2, square-root
        feature sampling and class-balanced weights. These are fixed exploratory
        baselines. Both reach **88.66% balanced accuracy**; their AUROCs are
        **0.9467** and **0.9487**. Neither improves on the original formula result at
        cutoff 0.5. This does not show fingerprints are generally inferior: cohort,
        settings, sample size and operating point all matter.
        """),
        comparison_chart,
        mo.ui.table(reports, selection = None),
    ])
    return


@app.cell
def _(coefficients, permutations, pl):
    coefficient_summary = coefficients.group_by("feature").agg(
        pl.col("coefficient").mean().alias("mean_coefficient"),
        pl.col("coefficient").min().alias("min_coefficient"),
        pl.col("coefficient").max().alias("max_coefficient"),
        pl.col("coefficient").abs().mean().alias("mean_absolute_coefficient"),
    ).sort("mean_absolute_coefficient", descending = True)
    permutation_summary = permutations.group_by("feature").agg(
        pl.col("auc_drop").mean().alias("mean_auc_drop"),
        pl.col("auc_drop").std().alias("descriptive_sd"),
    ).sort("mean_auc_drop", descending = True)
    return coefficient_summary, permutation_summary


@app.cell
def _(alt, coefficient_summary, mo, permutation_summary):
    mo.vstack([
        mo.md("""## 4. Identify which formula features contribute
        The raw standardized formula comparator has nearly the same AUROC as the
        original PCA model. Its strongest mean absolute coefficients are **N count,
        Cl count, element count, C count and O count**. Positive means association
        with selected herbicides; negative means association with natural products.
        Coefficients are per training-fold standard deviation, under L2 regularization.

        Held-out permutation checks shuffle each feature ten times per test fold.
        A joint halogen shuffle keeps relationships inside that block together.
        Mean AUC drops are approximately **0.0543 (joint halogens), 0.0493 (N count),
        0.0304 (Cl count)**. Negative drops can occur through noise.

        **These explain the raw formula comparator, not the original PCA model.**
        Counts/fractions are correlated: coefficients can be redistributed and
        individual permutation effects masked. Shuffling can create impossible
        formulas. Fold ranges and permutation SD are descriptive, not confidence
        intervals, p-values or causal attribution. Do not sum the drops as variance
        explained or interpret larger coefficients as biological mechanisms.
        """),
        alt.Chart(alt.Data(values = coefficient_summary.head(12).to_dicts())).mark_bar().encode(
            y = alt.Y("feature:N", sort = "-x", title = None),
            x = alt.X("mean_coefficient:Q", title = "Mean standardized coefficient (5 folds)"),
            tooltip = ["feature:N", "mean_coefficient:Q", "min_coefficient:Q", "max_coefficient:Q"],
        ).properties(width = 720, height = 280),
        mo.ui.table(coefficient_summary, selection = None),
        mo.ui.table(permutation_summary, selection = None),
    ])
    return


@app.cell
def _(mo, reports):
    profile_selector = mo.ui.dropdown(
        options = reports["profile"].to_list(), value = "morgan_forest", label = "Inspect held-out model",
    )
    profile_selector
    return (profile_selector,)


@app.cell
def _(cohort, mo, oof, pl, profile_selector):
    inspected_predictions = oof.filter(pl.col("profile") == profile_selector.value).join(
        cohort.select("compound_id", "query", "halogen_present"), on = "compound_id",
    ).with_columns((pl.col("probability") >= .5).cast(pl.Int64).alias("prediction"))
    mistakes = inspected_predictions.filter(pl.col("prediction") != pl.col("label"))
    mo.vstack([
        mo.md(f"""## 5. Inspect the held-out errors
        **{profile_selector.value}: {mistakes.height} incorrect classifications at 0.5.**
        Fingerprint logistic and forest each have 43 TP, 12 FN, 115 TN and 1 FP.
        Scores are selection probabilities under this experiment; they are not
        calibrated probabilities of toxicity. The errors below are useful review
        leads, not automatically wrong biological labels.
        """),
        mo.ui.table(mistakes, selection = None),
    ])
    return


@app.cell
def _(dietary_review, mo, overlaps):
    mo.vstack([
        mo.md("""## 6. Build the third comparison group carefully
        The candidate list contains **40 names**: 20 amino acids, six sugars, five
        polyols, seven fatty acids and two organic acids. PubChem supplied the CID,
        isomeric SMILES and InChIKey; RDKit independently regenerated every InChIKey.
        All 40 agree, parse successfully and have fingerprints/descriptors.
        This verifies identity consistency, not correct stereoisomer choice or safety.

        **37 are pending human review; 3 are on hold; 0 have accepted high-dose or
        plant-negative labels.** Caprylic/capric acids occur in registered herbicide
        products even though they have edible-source food-use provisions. Lauric
        acid is held conservatively for biological-activity review. Xylitol has a
        dog-toxicity warning. Fructose/maltose source provisions concern mixtures;
        an isolated compound's exposure must be checked separately.

        The source overlap audit finds **L-proline already in the natural-product
        selection**. It cannot be assigned opposite roles or split across folds.
        **29/40 candidates share ACYCLIC**, so this pilot has substantial chemical
        family bias. More names alone will not create independent chemistry.
        Dose, population, route/duration and natural-occurrence references remain
        blank for human review. No candidate was inserted into model training.
        """),
        mo.ui.table(dietary_review.select(
            "name", "pubchem_cid", "family", "review_status", "review_caveat",
            "food_source_url", "caution_source_url", "existing_matches",
        ), selection = None),
        mo.ui.table(overlaps, selection = None),
    ])
    return


@app.cell
def _(hashlib, json, mo, pl, root):
    triage_dir = root / "analysis/outputs/dietary-triage-2026-11-04-final"
    mo.stop(
        not (triage_dir / "manifest.json").exists(),
        mo.md("Automated review bundle is missing; see `analysis/docs/dietary-triage.md`."),
    )
    triage_manifest = json.loads((triage_dir / "manifest.json").read_text())
    for _path, _hash in triage_manifest["output_hashes"].items():
        _product = triage_dir / _path.split("/")[-1]
        if hashlib.sha256(_product.read_bytes()).hexdigest() != _hash:
            raise ValueError(f"Triage product hash mismatch: {_product.name}")
    triage_rows = pl.read_csv(triage_dir / "triage.csv")
    triage_leads = pl.read_csv(triage_dir / "curated_leads.csv")
    triage_text_hits = pl.read_csv(triage_dir / "text_flags.csv", infer_schema_length = None)
    if triage_rows.height != triage_manifest["n"]:
        raise ValueError("Triage cohort count mismatch")
    if triage_rows.filter(
        (pl.col("plant_activity") != "unknown") | (pl.col("high_dose_safety") != "unknown")
    ).height:
        raise ValueError("Automated review must not create accepted biological labels")
    for _category, _n in triage_manifest["counts"].items():
        if triage_rows.filter(pl.col("triage") == _category).height != _n:
            raise ValueError("Triage category count mismatch")
    return triage_leads, triage_manifest, triage_rows, triage_text_hits


@app.cell
def _(mo, triage_manifest, triage_rows):
    _shortlist = triage_rows.filter(
        triage_rows["triage"] == "provisional_dietary_shortlist",
    )["name"].to_list()
    mo.vstack([
        mo.md(f"""## 6a. New: automated preliminary review

        **12 provisional dietary candidates · 26 priority review · 2 exclusions
        from a presumed plant-inactive group.** This is a review queue, not a new
        biological label file. All high-dose and plant-activity labels remain unknown.

        **Provisional list:** {', '.join(_shortlist)}.

        The process saved 95 requests: 40 PubChem hazard sections, 40 toxicity
        sections and 15 food-use documents. Ninety-four returned HTTP 200;
        xylitol's hazard section returned 404. Food checks used **2025 annual CFR
        XML** or FDA GRAS pages. Thirty-eight names have conditional food-use leads;
        fructose/HFCS and maltose/malt syrup remain mixture-scoped. Verify current
        conditions, exact compound form and exposure before accepting a comparator.

        The rules separate GHS handling warnings from systemic codes, known
        population/dose cautions, prior holds, identity overlaps and family-specific
        exposure questions. They also scan selected human-toxicity/interaction
        passages. This promotes **tryptophan, methionine, lysine and glutamine** out
        of the simpler 16-candidate pilot shortlist. Eleven candidates have text
        review hits in the final run.

        **A text hit is not a harmful-effect finding.** Matches can describe null
        results, contamination, co-exposures, historical evidence or other species.
        GHS reports can vary across suppliers and conditions. Absence of a trigger
        does not clear the compound; the provisional group merely has fewer
        flags under this bounded policy. This is not an exhaustive literature
        review or a validated automated safety classifier.

        **Missingness stays visible:** five rows have gaps, even though the standalone
        evidence-gap category has zero entries (priority flags take precedence).
        These include unavailable/missing xylitol, lactose and L-malic-acid sections
        or extracted text, plus the two mixture-scoped food references.
        """),
        mo.ui.table([
            {"category": k, "count": v} for k, v in triage_manifest["counts"].items()
        ], selection = None),
    ])
    return


@app.cell
def _(mo, triage_rows):
    triage_filter = mo.ui.dropdown(
        options = ["All", *sorted(triage_rows["triage"].unique().to_list())],
        value = "All", label = "Candidate review group",
    )
    triage_candidate = mo.ui.dropdown(
        options = sorted(triage_rows["name"].to_list()), value = "L-Tryptophan",
        label = "Inspect evidence for one candidate",
    )
    mo.hstack([triage_filter, triage_candidate])
    return triage_candidate, triage_filter


@app.cell
def _(mo, pl, triage_filter, triage_rows):
    _queue = triage_rows if triage_filter.value == "All" else triage_rows.filter(
        pl.col("triage") == triage_filter.value,
    )
    mo.vstack([
        mo.md("""### Preliminary review queue
        `priority_review` includes logistics/identity and exposure questions as
        well as hazard leads. It does not mean every flagged compound is dangerous.
        Review the reason, gaps and original source context before making a decision.
        """),
        mo.ui.table(_queue.select(
            "name", "triage", "flags", "preliminary_reason", "evidence_gaps",
            "ghs_systemic_codes", "ghs_handling_codes", "ghs_aquatic_codes",
            "food_support", "next_review_action",
        ), selection = None),
    ])
    return


@app.cell
def _(mo, pl, triage_candidate, triage_leads, triage_rows, triage_text_hits):
    _chosen = triage_rows.filter(pl.col("name") == triage_candidate.value)
    _leads = triage_leads.filter(pl.col("name") == triage_candidate.value)
    _hits = triage_text_hits.filter(pl.col("name") == triage_candidate.value)
    mo.vstack([
        mo.md(f"""### Evidence drill-down: {triage_candidate.value}
        The first table is the automated summary. Agency-source leads below are
        separately curated rules with checked dates; text matches are automatically
        found passages with no inferred polarity. Inspect the linked primary source.

        Quantities have **different meanings**: sorbitol/mannitol values are labeling
        triggers, erythritol's is an ADI, and arginine's is a supplement warning
        context. None is a proposed dose or a plant-inactivity threshold.
        """),
        mo.ui.table(_chosen, selection = None),
        mo.ui.table(_leads, selection = None),
        mo.ui.table(_hits.select(
            "signal", "interpretation", "section", "text", "source_name", "source_url",
            "snapshot_url", "retrieved_at",
        ), selection = None),
        mo.md("""Full records and all extracted source text are retained under
        `analysis/outputs/dietary-triage-sources-2026-11-04/` and
        `analysis/outputs/dietary-triage-2026-11-04-final/`.
        Reproduce with the commands in `analysis/docs/dietary-triage.md`.
        Review a new versioned decision copy; do not alter the frozen outputs or
        automatically feed this queue into model training.
        """),
    ])
    return


@app.cell
def _(hashlib, json, mo, pl, root):
    deeper_audit_dir = root / "analysis/outputs/deeper-review-connection-2026-11-05"
    mo.stop(
        not (deeper_audit_dir / "manifest.json").exists(),
        mo.md("Deeper source-review integration audit is absent; see `analysis/docs/deeper-assay-review.md`."),
    )
    _manifest = json.loads((deeper_audit_dir / "manifest.json").read_text())
    for _path, _expected in _manifest["output_hashes"].items():
        _product = deeper_audit_dir / _path.split("/")[-1]
        if hashlib.sha256(_product.read_bytes()).hexdigest() != _expected:
            raise ValueError(f"Deeper audit hash mismatch: {_product.name}")
    deeper_audit = json.loads((deeper_audit_dir / "audit.json").read_text())
    deeper_files = pl.read_csv(deeper_audit_dir / "file_inventory.csv")
    deeper_support = pl.read_csv(deeper_audit_dir / "hypothetical_support_NOT_APPROVED.csv")
    deeper_overlaps = pl.read_csv(deeper_audit_dir / "identity_overlaps.csv")
    deeper_studies = pl.read_csv(deeper_audit_dir / "study_inventory.csv")
    return deeper_audit, deeper_files, deeper_overlaps, deeper_studies, deeper_support


@app.cell
def _(deeper_audit, deeper_files, deeper_overlaps, deeper_studies, deeper_support, mo):
    mo.vstack([
        mo.md(f"""## 6b. Connecting the deeper compound review · 5 November 2026

        `notes/compound_review_deeper_2026-10-29/` is useful source-review work on
        the **same 154 ChEMBL compounds, 157 observations and 14 publications**
        already in the frozen assay bundle. It does not add another independent
        dataset or replace the dietary comparator review.

        The audit checked all **{deeper_audit['source_files']} files**, verified all
        15 listed release hashes and all 154 packet structures/observation IDs,
        and confirmed that the original 16 source columns were preserved across
        all 157 log rows. Both the index and compound packets are byte-identical
        to the earlier handoff. All working activity/origin labels remain unknown.

        **Historical package:** the newer section 6c supersedes one of these
        conditional actives with an unresolved identity hold; these counts preserve
        what the older package said.

        **What is useful:** 47 conditional active and 31 conditional low-response
        scenarios, 8 gray-zone rows and 68 not assessed. The low-response cases
        (10 Li 2006, 21 He 2011) are leads for an actual plant-activity dataset,
        whereas the new dietary list addresses a different exposure question.
        Four separate ophiobolin occurrence proposals are natural-active review
        leads; they do not establish safe compounds or an ordinal middle group.

        **What blocks training:** exact source structure/table matching and
        policy/quality approval are still missing. Li and He have different doses,
        thresholds and assay contexts. Under the current scaffold policy, Li's
        proposed negatives span only two scaffolds; He's 50 proposed known
        outcomes span only two total scaffolds. Both fail three-/five-fold support.
        No classifier was fitted during this audit.

        **Important importer limit:** the provisional seven-column CSVs parse
        successfully. `NOT_FOR_TRAINING` filenames and proposed policy names are
        not a scientific-approval gate in the importer. Do not give those CSVs to
        `screen.py --labels` as accepted labels or pool the separate policies.

        There are **five exact original-selection overlaps** and **no exact or
        additional connectivity-key overlaps with the 40 dietary candidates**.
        The measured plant and dietary evidence complement each other; neither
        supplies the other task's missing negative labels.

        **Next:** obtain original Li/He PDF/SI, map the 82 in-study compounds to
        exact frozen structures and table columns, agree source-specific quality/
        label rules, then add independent negative-bearing chemical families.
        The source package also flags ordinal/binned responses, g/kg unit issues,
        detached-leaf mm endpoints, missing outcomes and repeated-study conflicts.
        Some copied links/access summaries are stale; use the maintained label
        guide and observation-level log. Preserve the original directory unchanged.

        Full file-by-file assessment, source checks and reproduction commands:
        `analysis/docs/deeper-assay-review.md`. The tables below are an integrity
        and hypothetical support audit, not newly approved biological evidence.
        """),
        mo.ui.table(deeper_support, selection = None),
        mo.ui.table(deeper_overlaps, selection = None),
        mo.ui.table(deeper_files, selection = None),
        mo.ui.table(deeper_studies, selection = None),
    ])
    return


@app.cell
def _(hashlib, json, mo, pl, root):
    release_dir = root / "analysis/outputs/verification-release-audit-2026-11-05-final"
    mo.stop(
        not (release_dir / "manifest.json").exists(),
        mo.md("Verification-release audit is absent; see `analysis/docs/verification-release.md`."),
    )
    _manifest = json.loads((release_dir / "manifest.json").read_text())
    for _path, _expected in _manifest["output_hashes"].items():
        _product = release_dir / _path.split("/")[-1]
        if hashlib.sha256(_product.read_bytes()).hexdigest() != _expected:
            raise ValueError(f"Verification-release output hash mismatch: {_product.name}")
    release_audit = json.loads((release_dir / "audit.json").read_text())
    release_references = pl.read_csv(release_dir / "reference_checks.csv")
    release_priority = pl.read_csv(release_dir / "review_priority.csv")
    release_readiness = pl.read_csv(release_dir / "model_readiness.csv")
    release_leads = pl.read_csv(release_dir / "new_lead_identities.csv")
    release_case = json.loads((release_dir / "identity_case.json").read_text())
    release_svg = (release_dir / "identity_case.svg").read_text()
    return (
        release_audit, release_case, release_leads, release_priority,
        release_readiness, release_references, release_svg,
    )


@app.cell
def _(
    mo, release_audit, release_case, release_leads, release_priority,
    release_readiness, release_references, release_svg,
):
    mo.vstack([
        mo.md(f"""## 6c. New verification release · 5 November 2026

        **Highest priority: Li 7b / CHEMBL2253255 has an unresolved source-identity
        conflict.** The release reports N-allyl in the source; the frozen SMILES
        encode N-cyclopropyl. Keep activity unknown. Obtain original PDF/SI, expand
        the R-group table, check the exact result row and seek a chemistry review.
        This audit did not independently visually adjudicate the original figure.

        The illustrated alternative below was constructed only to explain the
        problem. Both structures have formula **{release_case['formula']}**, but
        different full InChIKeys and **{release_case['different_morgan_bits']} different
        Morgan bits** (Tanimoto {release_case['morgan_tanimoto']:.3f}). This shows a
        limitation of formula representation; it does not validate the alternative
        structure or prove fingerprints predict activity.
        """),
        mo.Html(release_svg),
        mo.md(f"""**Integrity and progress:** all 16 release files were inventoried,
        all 15 listed hashes agreed and all {release_audit['n']} unique RDKit keys
        reproduced. Original source fields for all {release_audit['observations']}
        observations were unchanged. Independent public-reference retrievals confirm
        15 full-key matches and one connectivity-only comparison. Full keys establish
        database representation agreement, not paper-isolate or activity mapping.
        Manufacturing provenance is not proof that natural occurrence is impossible.

        Li's 24-row crosswalk has 21 substituent-consistency leads, the 7b hold,
        unresolved 7w and comparator geometry. Matching all 24 response bands alone
        cannot resolve these structure questions. The release does not include the
        original source PDFs/SI; three claimed context files remain only in the
        earlier package. All working activity/origin labels remain unknown.

        The old conditional file still has 47 active scenarios. This audit's
        `effective_conditional_screen.csv` takes precedence: **46 active, 31 low
        response, 8 gray, 68 unassessed and one identity hold**, all unapproved.
        `identity_holds.csv` and the hold-aware proposal checker guard against
        inadvertently importing the historical active assignment. The generic
        importer and old worksheet validator do not automatically enforce this hold.

        **Training decision:** no classifier fitted. The readiness table below
        checks hypothetical support only. Excluding the held structure or restricting
        to the 21 consistency leads still leaves just two negative-bearing scaffolds.
        The 15 provenance proposals also lack the required class/scaffold support.
        """),
        mo.ui.table(release_readiness, selection = None),
        mo.md("""### External identities and source-review priorities
        Read the comparison/status columns before interpreting a match. Resolve
        7b first, then the remaining Li uncertainties and He source mappings.
        """),
        mo.ui.table(release_references, selection = None),
        mo.ui.table(release_priority, selection = None),
        mo.md("""### Additional natural-product leads
        Five of the 11 names resolved to single PubChem identity candidates with
        internally consistent SMILES/keys; their fingerprints are in the separate
        `new_lead_features.parquet`. Six 404 name searches remain unresolved, not
        discarded. Every target remains null. Match original paper/SI structures
        before accepting identities; assess occurrence and plant response separately.

        The [2021 primary leaf study](https://www.jstage.jst.go.jp/article/mycosci/62/1/62_MYC515/_html/-char/en)
        reports lesion diameters on punctured/intact detached green-foxtail leaves.
        Ophiobolin I has weak punctured-leaf response at the highest concentration
        and no intact-leaf lesions in Table 1; two other congeners have no lesions
        under the tested conditions. Record dose, leaf treatment and duration before
        considering bounded low-response labels. Keep mixture synergy and anticancer
        endpoints separate from individual herbicidal activity.

        Full file-by-file assessment, sources, reproduction command and hold-aware
        label-check command: `analysis/docs/verification-release.md`. These findings
        supplement the dietary review; they establish neither benign high-dose
        controls nor the proposed herbicide–allelopath–benign ordering.
        """),
        mo.ui.table(release_leads, selection = None),
    ])
    return


@app.cell
def _(
    alt,
    cohort,
    diagnostic_dir,
    dietary_dir,
    dietary_review,
    hashlib,
    json,
    mo,
    pl,
    root,
):
    _manifest = json.loads((diagnostic_dir / "manifest.json").read_text())
    _source = root / "analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet"
    _expected = next(iter(_manifest["input_hashes"].values()))
    if hashlib.sha256(_source.read_bytes()).hexdigest() != _expected:
        raise ValueError("Structural input hash mismatch")
    _original = pl.read_parquet(
        root / "analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet",
    ).join(cohort.select("compound_id"), on = "compound_id").with_columns(
        pl.when(pl.col("selection_target") == 1).then(pl.lit("Selected herbicides"))
        .otherwise(pl.lit("Allelopathy-source natural selection")).alias("source_group"),
    )
    _dietary = pl.read_parquet(dietary_dir / "features.parquet").join(
        dietary_review.select("compound_id", "review_status", "existing_matches"), on = "compound_id",
    ).filter(pl.col("existing_matches").is_null() | (pl.col("existing_matches") == "")).with_columns(
        pl.when(pl.col("review_status") == "hold").then(pl.lit("Dietary candidates · HOLD"))
        .otherwise(pl.lit("Dietary candidates · unreviewed")).alias("source_group"),
    )
    _columns = ["compound_id", "query", "mw", "logp", "source_group"]
    chemical_space = pl.concat([_original.select(_columns), _dietary.select(_columns)])
    mo.vstack([
        mo.md("""## 7. What would “allelopaths in the middle” mean?
        The professor's proposal is a testable hypothesis, not an ordering built
        into these labels. An allelopath may be a potent herbicide; a human food
        compound may injure plants. The natural selection also contains response
        markers, so it is not a fully reviewed set of allelopaths.

        This descriptive molecular-weight/logP view displays the source selections
        and new review candidates. The shared proline identity is omitted from the
        dietary points. **It is not an activity axis or a statistical test of a
        midpoint.** Pan/zoom and hover to inspect family/size differences that a
        future model could exploit. A validated middle-group claim requires
        independent reviewed labels and a declared score/endpoint/contrast.
        """),
        alt.Chart(alt.Data(values = chemical_space.to_dicts())).mark_circle(size = 65, opacity = .75).encode(
            x = alt.X("mw:Q", title = "Molecular weight (g/mol)"),
            y = alt.Y("logp:Q", title = "RDKit calculated logP"),
            color = alt.Color("source_group:N", title = "Source/review role"),
            tooltip = ["query:N", "compound_id:N", "mw:Q", "logp:Q", "source_group:N"],
        ).properties(width = 820, height = 410).interactive(),
    ])
    return


@app.cell
def _(mo):
    mo.md("""
    ## 8. What you must do before calling this an activity/safety model

    1. **Agree the target with your professor.** A source-group classifier, a
       human dietary-safety classifier and a plant-inhibition classifier are three
       different questions. For plant activity, predeclare species, endpoint,
       concentration, duration, controls and active/inactive thresholds. Record
       natural occurrence and non-target hazard separately.
    2. **Review the dietary worksheet** in a new versioned copy of
       `analysis/outputs/dietary-review-2026-11-04-final/review.csv`. Check the exact
       structure, occurrence in plant/animal sources, primary safety evidence,
       dose/unit, population, route/duration and exceptions. Sign every accepted
       decision with references. Reject caprylic/capric acids as assumed inactive;
       resolve all holds and the proline overlap. The four-column TSV alone has
       no safety labels. Do not overwrite the frozen template.
    3. **Review actual plant assays.** Existing frozen ChEMBL material has 157
       measurements from 14 assays/publications but no accepted activity labels.
       Start with `analysis/docs/label_review_guide.md`; review the original paper
       and assay methods. Low response in one assay is not universal inactivity.
       Keep unknown/conflicting outcomes explicit.
    4. **Then compare the three groups.** Obtain diverse reviewed herbicides,
       allelopaths and suitable comparators, reserve independent chemistry and
       publications, deduplicate overlaps, and evaluate formula and fingerprint
       logistic/forest models using matching holdouts. A three-class classifier
       has no inherent ordinal “middle”; alternatively train a declared binary
       contrast and assess an independent allelopath score distribution.
    5. **Validate before screening.** Report AUROC, balanced accuracy, confusion,
       precision–recall, calibration and similarity/domain limits. Keep an
       independent test set out of profile/threshold choices. Confirm efficacy
       and non-target hazard separately before proposing safer bioherbicides.

    **What you can tell your professor now:** “The halogen hypothesis is supported
    (37/55 versus 1/116), but non-halogen composition also separates the selection.
    I reproduced the formula result and tested raw Morgan logistic and forest
    models on the same scaffold folds. A 40-compound dietary candidate pilot has
    verified identifiers and explicit review flags. Actual activity prediction
    and the three-group ordering still depend on reviewed biological labels.”
    """)
    return


@app.cell
def _(audit_rows, mo):
    mo.vstack([
        mo.md("""## Reproduce and inspect the evidence

        From the repository root:

        ```bash
        UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis marimo run notes/notebooks/professor_followup.py
        ```

        Use `edit` instead of `run` to change the notebook. A static export is at
        `notes/notebooks/professor_followup.html`; selectors need the live notebook.
        Implementation/reproduction commands and input/output contracts are in
        `analysis/docs/diagnostics-review.md` (professor follow-up) and
        `analysis/docs/compound_sources.md` (dietary pilot). Dated scientific results
        are in `analysis/FINDINGS.md`. Research outputs/raw snapshots remain local
        and ignored; the requested notebook is selectively committed under notes.
        Output hashes verify integrity, not scientific validity. Historical
        manifests are preserved and current code may evolve separately.

        **Professor's reading list and primary source checks (4 November 2026):**

        - [MAP4 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7291580/): proposes a
          different fingerprint combining circular environments with atom-pair
          distances. It is an alternative to benchmark later, not a prerequisite
          for the RDKit Morgan baseline.
        - [Fingerprint review / PubMed](https://pubmed.ncbi.nlm.nih.gov/36113834/)
          ([publisher](https://www.sciencedirect.com/science/article/pii/S135964462200349X)):
          overview of fingerprint concepts/applications. Publisher access was
          restricted; no claim of a full-text implementation from that paper.
        - [RDKit fingerprint generator tutorial](https://greglandrum.github.io/rdkit-blog/posts/2023-01-18-fingerprint-generator-tutorial.html):
          generator configuration and bit-environment explanations.
        - [Amino-acid food-use conditions](https://www.ecfr.gov/current/title-21/section-172.320),
          [edible-source fatty-acid conditions](https://www.ecfr.gov/current/title-21/section-172.860),
          [EPA herbicide-active table](https://downloads.regulations.gov/EPA-HQ-OPP-2021-0336-0002/content.pdf),
          [FDA xylitol warning](https://www.fda.gov/animal-veterinary/animal-health-literacy/paws-xylitol-toxic-dogs).
          Food-use provisions do not establish plant inactivity.
        """),
        mo.ui.table(audit_rows, selection = None),
    ])
    return


if __name__ == "__main__":
    app.run()
