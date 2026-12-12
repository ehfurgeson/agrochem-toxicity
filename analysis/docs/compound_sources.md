# Compound expansion evidence

Sources checked 2026-10-27. This is an acquisition assessment, not a claim that
unreviewed database membership supplies activity ground truth. The present
176-compound selection has no separate reviewed activity/origin label file.

## Herbicide identities

### ChEMBL source-membership successor — 2026-12-09

The [curated review](../resources/chembl_2026_sniff_review.json) reassesses every
cached activity under the current sniff test. The previously failing endpoints
recovered: complete `CHEMBL4235789` and `CHEMBL4235790` bundles now contain two
activities each, with terminal pagination. Together with the 20 existing bundles,
the review covers **22 assays, 201 unique activities, 183 molecule IDs and 20
publications**, all retrieved under ChEMBL_37. Earlier failures and the old strict
audit below remain frozen historical evidence, not current access blockers.

Five publications support **23 S1 membership claims**, all directly mapped from
native molecule graphs without a separate CAS or identity-provider prerequisite:

- [Fungal ophiobolins](https://doi.org/10.1021/jf052843l): all four named fungal
  phytotoxins, including the two without numeric necrosis values.
- [Ligularia eremophilanes](https://doi.org/10.1021/jf072548w): the cached
  eremophilane record `CHEMBL2252623`. Two fatty acids have antifungal context;
  this source does not newly assign their positive role solely from testing.
- [Chenopodium apocarotenoids](https://doi.org/10.1021/np049857q): all five cached
  natural-apocarotenoid records, including low and missing responses. Source
  molecule IDs suffice as names; publication compound numbers are not invented.
- [Lariciresinol stereoisomers](https://doi.org/10.1021/jf203222w): the two named
  natural-product prototypes, with an inferred plant-inhibitory role. Test materials
  were synthesized. Optional [plus](https://pubchem.ncbi.nlm.nih.gov/compound/332427)
  and [minus](https://pubchem.ncbi.nlm.nih.gov/compound/23815394) provider context
  resolves the natural-prototype versus experimental-stereoisomer distinction,
  with matching full keys. The five unnamed synthetic variants retain experimental
  context without a natural or explicit allelochemical designation.
- [Natural and synthetic podolactones](https://doi.org/10.1021/jf990321y): all
  eleven explicitly described as allelochemicals. That designation suffices even
  for synthetic members; it does not assert all eleven occur naturally. The two
  assays join one claim per publication/molecule. LOGRAN controls do not inherit
  the eleven-member positive designation.

The newly recovered canthin-analogue assays describe germination rates for a
synthetic antibacterial compound and glyphosate. Their assay title alone does
not establish natural allelochemical membership, and germination is not converted
to percent inhibition. The remaining synthetic discovery series and assay controls
retain source context and existing roles. Every one of the 201 native activity
records is retained in the release summary with its reviewed membership scope.
No quantitative response, primary full text or independent natural-occurrence
confirmation is required after a source membership qualifies.

`allelochemical_chembl_sniff.py` checks hashes, complete pagination, unique activity
IDs, version and assay/document/DOI joins. It keeps native endpoints, values,
stereo and names, with no counterion, parent or constituent substitution. Missing
or conflicting graphs would retain accepted membership as unresolved. DOI study
edges remain protected in primary-joint validation; verified metadata joins do
not claim independent primary-study review. ChEMBL's catalog edge is separately
protected in the full-source sensitivity.

The cumulative cohort gains **23 positive identities**, reaching **262 positives /
634 commercial comparators**, with all **734** feature-supported structures fitted
and 162 feature abstentions. Previous evidence, accepted unresolved claims and
Model 2 targets remain unchanged. The [progress tracker](model1-data-expansion-progress.md#chembl-source-membership-successor--current-model-1)
owns current releases and matched diagnostics. The derived review and membership
records retain ChEMBL attribution and CC BY-SA 3.0 terms; publication abstracts
and supplementary provider content retain separate rights. Raw exports stay ignored.

### PPIS sole-listed-ingredient membership successor — 2026-12-09

The [EPA PPIS downloads](https://www.epa.gov/ingredients-used-pesticide-products/ppis-download-product-information-data)
provide product classification, formulation and chemical vocabularies. The
successor reuses the unchanged 2026-12-07 Section 3 XML and accompanying ASCII
snapshots through the verified `ppis-inventory-v4/` source joins. All 526 PC codes
with a sole-listed-ingredient herbicide registration are reviewed: **487 compound
membership claims qualify as C1**, while 39 explicit organisms/preparations or
variable-composition materials retain reference context without an invented
constituent target. The 133 codes occurring only in combinations remain separate
role-discovery leads. No label is assigned to every coingredient by association.

The sole-listed-ingredient context reasonably implies commercial-reference
membership under the user's sniff test. Regulatory classification is a noisy
proxy: other pesticidal roles and source errors can coexist, and active/cancelled
buckets do not certify current marketing. Those limits remain on each record;
no independent marketing or assay prerequisite is added. Every accepted claim
cites the XML product ID, native formulation row and chemical-name locator.

The [review](../resources/ppis_2026_sniff_identity_review.json) retains aliases,
CAS alternatives, provider mappings, source-form conflicts and failed lookups.
470 claims have mapped graphs and 17 remain accepted without usable identities.
Known multicomponent and inorganic forms retain exact identities with feature
abstention under [policy v5](../resources/allelochemical_classification_policy_v5.json).
No salt parent or mixture constituent is selected. EPA's Vinegar display name is
mapped through its explicit PC 044001 acetic-acid/ethanoic-acid aliases and CAS
64-19-7; this represents the declared ingredient rather than characterizing the
whole preparation. Five overlapping claims retain positive precedence.

The cumulative cohort gains **270 comparator identities**, reaching **239 positives /
634 commercial comparators** with 711 fitted structures and 162 feature abstentions.
All prior evidence and Model 2 targets remain unchanged. Worse protected AUROC,
recall and false-omission results are retained without filtering data. Commands,
exact coverage, current `ppis-sniff-v3/` artifacts, compatibility fixes and tests
live in the [progress tracker](model1-data-expansion-progress.md#ppis-sole-listed-ingredient-successor--preceding-model-1).
Official EPA exports remain ignored; agency attribution accompanies derived
references, without asserting a CC license. Earlier registration-only reviews
below remain frozen historical evidence.

### Asparagus autotoxic-table membership successor — 2026-12-09

All seven entries of the [Kato-Noguchi and Kato review](https://doi.org/10.3390/biology15070537),
Table 1 (`biology-15-00537-t001`), qualify through its explicit **Autotoxic Substance**
column. The unchanged publisher XML and CC BY 4.0 terms are retained. This source
context suffices under the sniff test; prior strict holds do not apply automatically.
`allelochemical_asparagus_sniff.py` imports every row as S1 without inventing a
primary assay or independently validated mechanism. Exact source names, row
numbers, mechanism text and reference IDs remain present.

The [identity review](../resources/asparagus_2026_sniff_identity_review_v2.json)
reuses documented existing graphs or standard-name PubChem responses. Explicit
trans-cinnamic acid retains its E graph; unspecified caffeic/coumaric/ferulic and
methylenedioxycinnamic forms do not select E/Z geometry. Generic tryptophan does
not choose L-tryptophan. Source `3.4-` punctuation is retained while its query uses
`3,4-`. Iso-agatharesinol resolves to PubChem CID 15558522 (title Agatharesinol);
its [synonyms](https://pubchem.ncbi.nlm.nih.gov/compound/15558522) explicitly include
Isoagatharesinol. That provider synonym mapping is documented, not a claim of
independent tested-lot stereochemical identification. Review v1 remains frozen.

All seven claims are accepted and mapped; four identities gain positive Model 1
eligibility. The cumulative cohort is **239 positives / 364 comparators** with
589 fitted structures and 14 feature abstentions. Model 2 and earlier evidence
remain unchanged. The [progress tracker](model1-data-expansion-progress.md#asparagus-source-table-successor--preceding-model-1)
records reproduction commands, current `asparagus-sniff-v2/` outputs, fixed
original-rule diagnostics, source stress and remaining queue. The 5% upper FOR
bound is still unmet; eligible data remain included independently of scores.

### Duke source-category membership successor — 2026-12-09

**All 139 plant-activity claims accepted** under policy v4: 33 explicit
Allelopathic records, 103 Herbicide and three Phytotoxic annotations. The latter
106 reasonably imply plant-inhibitory phytochemical membership in this source
context; they do not imply commercial use or strict primary-assay review. The
[official catalog](https://catalog.data.gov/dataset/dr-dukes-phytochemical-and-ethnobotanical-databases)
describes the chemical/plant/bioactivity context, links file 43363335 and states
CC0 reuse. The unchanged archive/hash and row/AGGNO locators identify every claim.
Two Herbicide-Safener entries are retained as outside this positive group.

`allelochemical_duke_sniff.py` reuses the exact source joins and accepts categories
as S1 evidence. Missing or composite reference codes and zero exported occurrence
rows do not reinstate old primary-paper gates. All native reference, dosage and
occurrence fields remain visible. Standard-name provider mappings or documented
existing corpus mappings resolve 109 names/117 rows; 22 unresolved claims remain
accepted without a fabricated identity. The
[review input](../resources/duke_sniff_identity_review_2026_12_09.json) pins all
responses, failures, mapping rationales and discarded provisional candidates.
Generic volatile/phenylpropenoid names use unspecified stereo; conventional named
natural products retain standard provider representations without tested-lot
certification. Successful graph/key checks are computational consistency, not
independent biological validation.

The complete cohort gains 91 positive identities, reaching **235 positives /
364 comparators**, with 585 feature-supported fitted structures and 14 explicit
feature abstentions. Every previous evidence record and Model 2 target is
unchanged. The [progress tracker](model1-data-expansion-progress.md#duke-source-category-import--preceding-model-1)
owns reproduction commands, actual artifacts, fixed original-rule diagnostics,
uncertainty and remaining representation leads. The earlier one-record P1 batch
below remains frozen historical evidence; its strict holds do not reject these
new source-supported membership claims.

### Complete Sukhoverkov source membership — 2026-12-09

**Accepted: all 360 membership claims**, under source-based policy v4. This
supersedes the bounded 30-row identity-crosscheck scope below, while preserving
that review and its frozen results. The article explicitly identifies ESI Dataset 1
as 360 commercial herbicides (Results, physicochemical-properties opening
paragraph). Each claim cites that context and its exact `Data!Arow:Jrow` location.
The unchanged CC BY 3.0 workbook and article XML are hash-pinned by the
[successor review](../resources/sukhoverkov_2021_sniff_review.json).

`allelochemical_commercial_sniff.py` imports the full collection through
`allelochemical_source_import.py`: C1 denotes the permissive commercial route,
and S1 remains the permissive positive route. One source is sufficient. Supplied
salts and unspecified stereochemistry are retained without selecting another
form, and a truncated CAS alone is not an automatic rejection. Seven concrete
conflicts remain accepted memberships with unresolved representations: acid/anion
flupropanate, oleic-acid E/Z disagreement, vernolate's prior CAS disagreement,
and both names in the cyclopyrimorate/tiafenaci and tioclorim/tolpyralate copied
structure pairs. Literal source SMILES, derived keys, formulas, CAS, IUPAC and
mechanism annotations remain available alongside the unresolved mapping reason.
No conflicted depiction is used to assign a different named compound.

The source provides 353 mapped rows and **275 newly eligible Model 1 identities**
relative to the completed book import. The complete cohort is 144 positives /
364 commercial comparators; 495 structures are fitted and 13 multicomponent
identities abstain. All previous evidence is preserved and Model 2 targets are
unchanged. The new fixed-fold comparison records worse AUROC, recall and FOR;
these observations do not filter data. Commands, exact counts, diagnostics,
artifacts and verification are maintained in the
[progress tracker](model1-data-expansion-progress.md#complete-sukhoverkov-sniff-test-import--preceding-model-1).
Historical crosschecking results and performance gates below describe earlier
releases and are not requirements for source-based membership.

### User-verified book-review tables — 2026-12-09

The user reviewed all chapters, tables and bibliographies of *Allelopathy:
Potential for Green Agriculture* (Mushtaq, Siddiqui and Hakeem, 2020),
[book DOI](https://doi.org/10.1007/978-3-030-40807-7), and verified the compounds
in local `notes/ALLELOPATHIC_REVIEW.md` as allelopathic. That attestation supplies
membership for every in-scope row, including bibliography-derived entries.
The EMA diatom qualifier remains visible. The user subsequently skipped
o-Coumarin and both acid/salt entries and identified Samphene as camphene with
an explicit full key.

The [current import and reproduction contract](model1-data-expansion-progress.md#verified-book-review-import--preceding-model-1)
records 115 accepted rows, full-key deduplication, 65 positive additions,
policy v3 and the fixed Model 1 refit. The ignored bundle
`experiments/data_acquisition/book-review-2026-12-09/` retains provider responses,
failed/conflicting lookups, source XML/images, identity mappings, transcription
scripts and hashes. The user's review supplies membership; the sources below
resolve particular molecular representations:

- Standard named graphs use PubChem property snapshots and full-key checks.
  Generic names retain stereochemical limits. No connectivity-only matching,
  inferred salt counterion or enumeration of extra isomer examples is used.
- [OPSIN](https://opsin.ch.cam.ac.uk/) resolves the systematic LNA and bicyclic
  dimethanol names. Its flavone graph agrees with PubChem ombuin CID 5320287.
  The explicitly named 3-O-sulfate uses the hydrogen sulfate ester, with its
  oxygen attachment documented.
- [SpectraBase C2CMctE6v51](https://spectrabase.com/compound/C2CMctE6v51) supplies
  beta-davanone-2-ol's InChI. [TCM-ID ingredient TCMC7207](https://bidd.group/TCMID/herb.php?herb=TCMH1466)
  links Hamanasic Acid A to the cited Flourensia publication and PubChem
  CID 101678943; the named neutral acid is retained. These direct requests did
  not expose complete pages, so retained web-extracted identity fields are
  explicitly distinguished from raw full-page snapshots.
- [ANPDB Mol_01080](https://phabidb.vm.uni-freiburg.de/anpdb/compound_card/?comp_id=Mol_01080)
  identifies the spelling variant 17alpha-hydroxycabralealactone and PubChem
  CID 102066396: the hydroxy-ketolactone, rather than reduced or unhydroxylated
  relatives.
- [Tuyen et al. 2018, Figure 1](https://doi.org/10.3390/molecules23020345) gives
  the numbered 2alpha,3beta,7beta,23-tetrahydroxyurs-12-ene-28-oic acid structure.
  Transcription adds only C7 beta hydroxylation to the asiatic-acid skeleton,
  retaining ring stereochemistry and matching C30H48O6. Its reverse
  transformation reproduces the exact parent key. Source and rendered graph
  were visually compared; the mapping is a documented transcription.
- [El-Ayouty et al. 2024, Figure 1 compound 4](https://doi.org/10.1039/D4RA04496G)
  resolves the acetylbrachycarpone derivative. Numbered C11 O-acetyl, C22=C23
  and C1 stereochemistry were transcribed; C31H44O8 agrees with compound 5 in
  Ladhari 2013. The derived complete key `CNJHAUNKFRJISW-DVAMAWJFSA-N`
  matches PubChem CID 21592399. The figure draws acetoxy despite its abbreviated
  acetyl name.
- Earlier methyl-jasmonate name lookups returned a C12 carboxylate skeleton
  and a conflicting epi-jasmonate side-chain isomer. Those inventory records
  remain unchanged and unpromoted. The import uses C13 methyl jasmonate
  CID 5281929 and epi-jasmonate CID 6427970, the latter agreeing with
  [NIST WebBook R600507](https://webbook.nist.gov/cgi/cbook.cgi?ID=R600507).

These documented source-name mappings do not independently re-identify tested
lots or measure optical rotations. Papers and database responses retain their
respective rights/attribution; raw snapshots and research inputs remain ignored
local files. Source acquisition has resumed; the full Sukhoverkov reassessment is recorded above.

### Current acceptance and progress — 2026-12-09

The latest user instruction adopts a **one-source membership sniff test**:
one cited source that states or reasonably implies the desired group suffices,
with its supporting location and a brief inference rationale. Primary full text,
quantitative assays and independent confirmation are not prerequisites. See the
[policy](decisions.md#model-1-source-based-membership-sniff-test--9-december-2026)
and [progress tracker](model1-data-expansion-progress.md) for the rule, implementation
status and source-by-source user-action explanations. Earlier performance gates
are already superseded by the [preceding acceptance decision](../resources/model1_expansion_acceptance_2026_12_09.json).
Before the book import above, all 29 verified Sukhoverkov commercial forms joined
the two new positives: **79 positives/89 commercial comparators**, 168 full keys
and 79 ring scaffolds. That cohort remains frozen. The complete Sukhoverkov successor above now uses
the sniff test; Duke now also has a source-based successor above; remaining queues await reassessment.
Licensing, provenance, duplicate handling and positive precedence still apply.
Scores diagnose the complete cohort; they do not filter it. Qualification stays
separate. The [progress tracker](model1-data-expansion-progress.md) records the
current releases, source queue, commits, checks and unfavorable diagnostics.
Source acquisition is active under the current user instruction.

### Targeted ChEMBL expansion check — 2026-12-09

Historical strict/access checkpoint, superseded by the [source-membership successor](#chembl-source-membership-successor--2026-12-09) above. Its failed responses and old decisions remain frozen.

**New complete-assay acquisition: `BLOCKED_ACCESS`; cached evidence eligibility:
`INCONCLUSIVE`. Zero new verified identities or training additions.** Local
holdings were checked first: the October 14-assay collection and November
six-assay collection together contain 20 distinct complete assays, 197 unique
activity IDs, 182 source molecules/derived full keys and 19 publication DOIs,
all acquired under ChEMBL_37. Counts, terminal pagination, activity uniqueness
and assay/document foreign keys were rechecked. All 197 source SMILES have valid
features. Ninety-nine derived keys already occur in the accepted evidence
ledger; only six are currently eligible for Model 1. Eighty-three are absent
from that ledger. These are inventory counts, not 83 verified new positives.

New official API queries targeted `description__icontains=allelopathic` and
`phytotoxic`, each with `limit=100`. The first query succeeded on its bounded
retry, returning exactly two metadata records with terminal pagination:
`CHEMBL4235789` (Raphanus sativus) and `CHEMBL4235790` (Triticum aestivum), both
linked to document `CHEMBL4229520`. The phytotoxic query returned EBI's
unavailable-service HTML on both attempts. A separate status request returned
JSON `UP`; this does not establish that other endpoints worked. The maintained
`agrotox.chembl.fetch_assay` client was tried for both discovered assays, with
a 500-activity bound. After approved network access resolved sandbox DNS failure,
both calls failed with HTTP 500 at the status endpoint. Direct official document
and activity requests also returned unavailable-service HTML. No complete new
assay bundle was published; failed bodies remain separate from valid JSON.

The older snapshots retain promising ophiobolin, eremophilane, apocarotenoid and
podolactone literature leads, alongside synthetic series and controls. A leaf
necrosis diameter, qualitative across-dose summary or synthetic stereoisomer
panel does not independently establish natural occurrence and exact tested-form
P1/P2 support. The existing shared accepted plant-response assumptions remain
unchanged; they are not automatically new classification labels. No commercial
status is inferred from experimental herbicidal activity.

The ignored `chembl_acquisition.json` records URLs/parameters, bounded failures,
source version, licensing, procedures, sizes and response hashes. The
[official license documentation](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/general-questions)
specifies CC BY-SA 3.0; attribution is ChEMBL, `https://www.ebi.ac.uk/chembl/`,
version ChEMBL_37. Primary publication rights remain separate. Under the local
expansion root, `chembl-targeted-audit-v2/` pins all 20 cached bundles, valid and
failed new responses, current label file and the executed `inspect_chembl.py`.
It retains 197 candidates and the assay registry with no model fit. The v1 audit
was an intermediate before the successful metadata retry; v2 is authoritative.
Retry the two explicit assay IDs when those API endpoints are available, then
review the tested forms and primary publications before any label promotion.

### TPPT targeted evidence discovery — 2026-12-09

**Outcome: `INCONCLUSIVE` for allelochemical evidence; zero verified eligible
or training additions.** No local TPPT holdings were found. The
[official Agroscope release](https://www.agroscope.admin.ch/en/toxic-plants-phytotoxin-tppt-database)
was acquired as a native SQLite archive, dated 25 June 2018. Its 11 actual tables
contain 1,586 phytotoxins, 844 plant species, 6,268 occurrence links, 288
bibliographic entries and 318 measured animal-toxicity records. All occurrence
foreign-key joins resolve. The measured test organisms are mouse (185), rat
(75), cat (31), guinea pig (22), dog (4) and frog (1); there is no compound-level
plant-inhibition assay table. ECOSAR green-algae endpoints are predictions.
Neither toxicity nor the word phytotoxin creates an allelochemical label.

The [NORMAN S29 mirror](https://doi.org/10.5281/zenodo.15758276) explicitly licenses
its corrected identity CSV CC BY 4.0. That 27 June 2025 version fixes duplicate
CAS headers, incorporates 2019 InChIKey corrections and 2022 merged SMILES.
It is used for identity inventory rather than silently replacing structures
from the older SQLite file. Seven source keys differ between versions.
The official SQLite redistribution terms were not independently established;
raw records remain ignored. The CC BY mirror supplies a reusable identity source,
not verified plant activity.

Acquisition on 2026-12-09 used `curl -sS -L --max-time 60 URL -o PATH`, retained
native bytes, inspected the ZIP member list, extracted its sole `tppt-db.db`
member and opened SQLite read-only. The ignored `tppt_acquisition.json` records
all URLs, dates, source versions, sizes, attribution, license limitations and
hashes. The principal snapshots are:

| Snapshot | Bytes | SHA-256 |
| --- | ---: | --- |
| Official `tppt-db.zip` | 1,188,682 | `8c16c7c5f8032ddd20ebcbb06f35ed1d9fb94ee10a91bd1384cc504465a47b85` |
| Extracted `tppt-db.db` | 3,624,960 | `6c32630af478dda1ad4365200b1fcffe9c377e757b75d8d09e78f07ac39cef05` |
| `S29_PHYTOTOXINS.csv` | 871,097 | `11c9d0e147341abcac14617edbe2db78dd990dcb932af9824e1618eaa2c1e218` |
| Zenodo record metadata | 5,678 | `582079f0bb10538d0ad06d2631fe6510787625e0f49c76ffe3a05a94bc11ab53` |

The maintained processor produces 1,579 valid single-component structures and
seven multicomponent abstentions. Among valid structures, 11 source keys disagree
with the structure-derived key; there are 1,568 internal agreements. Examples
include stereochemical disagreement, absent stereochemistry and connectivity
disagreement for eupatoriopicrine and hyperforin. Agreement is an internal check,
not independent identity verification. Of the 1,579 valid derived keys, 43 match
the accepted evidence ledger exactly and 64 match connectivity. These overlaps
do not establish 1,536 eligible new compounds; natural-product membership alone
is insufficient.

Seven bibliography titles match allelopathy/phytotoxicity discovery terms. Five
have unstructured reference-string links to 50 chemical IDs (52 links): 29
Allium sulfur-compound leads, 18 Adonis cardiac-glycoside leads, one ailanthone
lead and two Impatiens naphthoquinones linked twice. Forty-nine candidate IDs
are absent from the current evidence ledger by the derived exact key.
These are unreviewed literature leads, not verified experimental joins. A direct
check of the [Adonis study](https://file.scirp.org/Html/2-2750133_56454.htm)
shows hot/cold water extracts as the tested materials; their root-growth and
cytogenetic effects cannot be assigned to all 18 listed compounds. No compound
is admitted from those whole-extract results.

`allelochemical_tppt.py` retains source IDs/names/SMILES, native versus corrected
key changes, source disagreements, overlaps, complete schema counts and separate
plant-reference candidates. It rejects duplicate CSV headers and IDs and never
creates training targets. The final `tppt-inventory-v2/` release under the local
expansion root pins inputs/products; the earlier v1 is retained as an intermediate.
No supervised model was fitted, and both accepted model cohorts remain unchanged.
Independent exact-form and compound-specific primary-reference review is the
next useful step. Rebuild offline into a fresh directory:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/allelochemical_tppt.py NATIVE_SQLITE CORRECTED_CSV \
  ACCEPTED_EVIDENCE ZENODO_METADATA NEW_INVENTORY_RELEASE
```

### Exact trans-cinnamic P1 literature designation — 2026-12-09

**Outcome: `PARTIALLY_ACCEPTED`; one existing exact identity gains eligible P1
support and is `ACCEPTED_TRAINING` for Model 1 development.** The
[Kato-Noguchi and Kato asparagus review](https://doi.org/10.3390/biology15070537)
explicitly designates trans-cinnamic acid an autotoxic substance in Table 1.
Section 5 links that form to asparagus rhizosphere/root exudation and the
[2018 isolation study](https://doi.org/10.1016/j.jplph.2018.03.005).
This is reviewed secondary P1 designation; primary full text, quantitative
controls and new experimental P2 support were not reviewed or admitted.

The unchanged native XML was acquired on 2026-12-09 from
`https://mdpi-res.com/d_attachment/biology/biology-15-00537/article_deploy/biology-15-00537.xml`:
306,740 bytes, SHA-256 `2f7f6b527db76d7235a8421a8e9c9970407aaa5f3e443d58f83e0843ca9c26ce`.
Permissions specify CC BY 4.0. The [review input](../resources/asparagus_2026_p1_review.json)
records attribution, dates, URLs, procedure and identity-response hash. Native
March publication date, April collection field and issue 7 remain as given.
The parser reads all seven actual table rows without treating mechanism
references as the original isolation references.

The source trans designation agrees with PubChem CID 444539 and the maintained
processor's E free-acid key `WBYWAXJHAXSJNI-VOTSOKGWSA-N`. All 5,509 previous
evidence records and older generic-name identity holds remain unchanged.
Six other source-table entries remain unaccepted: generic E/Z phenolic acid
names, tryptophan without an enantiomer, a native punctuation anomaly and
iso-agatharesinol requiring exact-form review. None is a negative label.
The 2018 DOI supplies the primary lineage; the review DOI remains protected
as a secondary ascertainment source.

The gate was frozen before provisional results. Comparing accepted Duke
training membership with this addition on the **original 137 evaluation cases
and folds**, the current fixed balanced logistic profile has AUROC
0.985893 → 0.986117, balanced accuracy 0.883565 → 0.883565 and Brier
0.064477 → 0.064092. Paired protected-group bootstrap intervals (500 draws)
for expanded minus previous are AUROC [−0.003516, 0.002937], balanced accuracy
[0, 0] and Brier [−0.001577, 0.000029]. The fixed baseline rule retains 2 false
omissions among 48 screened negatives (4.17%; descriptive one-sided 95% upper
bound 12.54%). The development gate passes; the 5% qualification target remains
unmet. Relative to the original pre-expansion cohort, AUROC changes from
0.986565 to 0.986117 and Brier from 0.063985 to 0.064092, with unchanged
classification metrics. No profile was selected or retuned from these outcomes.

The accepted cohort is **79 positives/60 commercial comparators, 139 full keys,
138 connectivity groups, 63 nonempty ring scaffolds and 137 feature-compatible
structures**, plus two multicomponent abstentions. This adds no ring scaffold
or halogen atoms. The new positive trains in folds 0, 2, 3 and 4 only; fold 1
protects its full transitive component. The separate all-sources stress trains
on 5 positives/42 comparators and holds 74/18: AUROC 0.825826, balanced accuracy
0.690691 and recall 0.770270. This severe source/chemistry-shift stress is not
independent qualification. Shared label construction exposes extra Model 2
eligibility; its accepted cohort, model and operating rules remain frozen.

Under `experiments/data_acquisition/model1-expansion-2026-12-09/`, releases are
`asparagus-reviewed-v1`, `asparagus-labels-v1`, `asparagus-comparison-v1`,
`asparagus-cumulative-comparison-v1`, `asparagus-acceptance-v1` and
`asparagus-source-stress-v1`. Acceptance/stress scripts are pinned as manifest
inputs. The raw refit is a development candidate without new calibration or
screening-rule promotion. Rebuild into fresh directories:

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/allelochemical_asparagus.py SOURCE_XML DUKE_EVIDENCE \
  analysis/resources/asparagus_2026_p1_review.json NEW_REVIEW_RELEASE
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/allelochemical_labels.py NEW_REVIEW_RELEASE/candidate_evidence.json \
  NEW_LABEL_RELEASE --policy analysis/resources/allelochemical_classification_policy_v2.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UV_CACHE_DIR=analysis/.uv-cache \
  uv run --project analysis --locked --offline \
  python analysis/allelochemical_expansion_comparison.py DUKE_LABELS NEW_LABEL_RELEASE \
  ORIGINAL_VALIDATION NEW_COMPARISON --include-profile lr-combined-balanced \
  --evaluation-labels ORIGINAL_LABELS
```

### Model 1 expansion checks — 2026-12-09

The expansion starts from `61cb260`, using the frozen
`experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4/`
labels and primary-joint development folds. The cohort contains 77 P1/P2 positives
and 60 commercial comparators: 137 full keys, 136 connectivity groups, 63 distinct
nonempty ring scaffolds and 19 acyclic compounds. The latter are not one shared
chemical family. Two multicomponent commercial forms abstain under the unchanged
feature pipeline; 135 compounds have valid features. The Model 1 nested baseline
was rerun offline without fitting Model 2. Its `metrics.csv` is byte-identical to
the frozen result (SHA-256
`d54a6fbafec0828ffbf8a018042e988f5805088cd8a8a3b7013f805ef2f68e7f`).
The new local baseline is
`experiments/data_acquisition/model1-expansion-2026-12-09/baseline-v1/`.
This reproduces development results; independent qualification remains unrun.

**HRAC outcome: `BLOCKED_LICENSE`.** The unchanged local workbook
`experiments/import-expansion/raw/hrac-2026.xlsx` has 365 active-ingredient rows
on `Master List` (rows 2–366), including the five trailing additions. Its five
columns contain mode of action, family, active name, current group and legacy
group, without CAS or machine-readable molecular structures. The original
acquisition record dates it to 2026-11-19 and records 28,496 bytes and SHA-256
`44f7b0727c5eb8a726a8631e5a266055b31c849e72f046795d0f94582848b1a2`.
The archived acquisition URL is
`https://hracglobal.com/getdoc.php?file=2026-Herbicide-MoA-Classification-Master-List-without-Molecular-Structures.xlsx`.
The live page now links differently named downloads, so this cached workbook is
not asserted to be a newly acquired current export.

The existing `public-panel-reviewed-v1/panel.csv` offers 274 name-to-key leads,
81 unresolved names and 10 ambiguous names for these rows. Of the 274 leads,
103 full keys occur in the current evidence ledger and 171 do not. These are
candidate overlaps, not verified commercial eligibility or net training additions.
The [HRAC terms](https://hracglobal.com/terms), inspected on 2026-12-09, restrict
reproduction, storage and modification without prior written consent. An open
dataset reuse license was not established. No HRAC export or derived compound
list is committed, and no training labels are added from this source. Consent or
an independently usable source is needed before further integration. The current
source page and terms were retained locally under the expansion's `raw/` folder.

The preceding 2026-10-27 assessment remains a dated source-discovery assessment.

### Sukhoverkov commercial reference batch — 2026-12-09

**Historical initial outcome: `ACCEPTED_EVIDENCE_ONLY`, 29 new exact
commercial-reference identities. Superseded: all 29 are now `ACCEPTED_TRAINING`
under the user's eligibility-only acceptance instruction; see the progress
tracker above.** The primary article is
[Sukhoverkov et al., RSC Advances (2021), 11, 8459–8467](https://doi.org/10.1039/D1RA00914A),
with CC BY 3.0 recorded in its machine-readable permissions. The complete
[Europe PMC supplementary archive](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8695207/supplementaryFiles)
contains 1,780 members, including three workbooks. Only
`RA-011-D1RA00914A-s002.xlsx`, **Dataset 1**, supplies the commercial reference
population; the other two workbooks concern experimental antimalarial compounds.
The article's methods describe a historical commercial collection, not current
registration or universal plant efficacy.

The unchanged Dataset 1 workbook is 1,427,781 bytes, SHA-256
`af65fe7b56f26376f07ddb6924eaf2b5223bfd93109763d16b2c36678a186e85`.
Its `Data` sheet has 360 names at rows 6–365, with explicit SMILES, CAS numbers,
formulas, IUPAC names and mechanism annotations. The 358 source-derived full keys
include two suspicious name pairs: cyclopyrimorate/tiafenaci and
tioclorim/tolpyralate share depicted structures. There are 348 feature-compatible
rows and 12 multicomponent forms; no counterions are stripped. Seventy-eight
single-component rows have unassigned potential stereochemistry. Source errors
include a formula mismatch for flupropanate, a truncated trifludimoxazin CAS
number and a trans depiction in the oleic-acid row. These rows are not accepted.
Among all source rows, 117 exact-key and 122 connectivity matches occur in the
baseline evidence ledger. Those are inventory overlaps, not new reviewed labels.

The initial review deliberately spans mechanisms and precedes provisional model
results. Of 30 individually reviewed candidates, 29 source structures agree with
their source formulas, valid CAS checksums and CAS-resolved PubChem full keys and
formulas. Vernolate's CAS lookup returns a different identity and stays unresolved.
The [review records](../resources/sukhoverkov_2021_commercial_review.json) preserve
literal source SMILES, row locators, record-specific form rationales, PubChem CIDs,
cached-response hashes, anomalies and the prespecified promotion gate. This is
Codex source review, not a new human attestation or spectral identification.
The other 330 records were not included in this bounded CAS-review batch.

`allelochemical_commercial.py` reads literal identity columns only, rejects
formulas/errors in those columns and ignores source-calculated descriptors and
charts. It requires explicit reviewed decisions before adding N1 evidence, checks
the workbook/publication/identity-response hashes and full keys, and preserves all
5,508 prior evidence records unchanged. New comparator ascertainment searches the
combined declared repository corpus using the existing reconciliation function.
Positive precedence remains global by full key; no existing holds are rewritten.
Source-derived modes of action are metadata, never predictors. No Model 2 fit is run.

With source snapshots transferred to the ignored local cache, reproduce from the
repository root in the locked offline analysis environment:

```sh
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OLD=experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4
export UV_CACHE_DIR=analysis/.uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
uv run --project analysis --locked --offline python analysis/allelochemical_commercial.py \
  "$BASE/raw/RA-011-D1RA00914A-s002.xlsx" "$OLD/reconciliation/candidate_evidence.json" \
  "$BASE/NEW_REVIEW" --review analysis/resources/sukhoverkov_2021_commercial_review.json \
  --reviewed-at 2026-12-09
uv run --project analysis --locked --offline python analysis/allelochemical_labels.py \
  "$BASE/NEW_REVIEW/candidate_evidence.json" "$BASE/NEW_LABELS" \
  --policy analysis/resources/allelochemical_classification_policy_v2.json
uv run --project analysis --locked --offline python analysis/allelochemical_expansion_comparison.py \
  "$OLD/labels" "$BASE/NEW_LABELS" "$OLD/validation" "$BASE/NEW_COMPARISON" \
  --include-profile lr-combined-balanced
```

Use fresh output names. Acquisition is separate: the complete XML and archive were
downloaded with `curl -sS -L --fail --connect-timeout 10 --max-time 240 URL -o FILE`;
the workbook was extracted by its exact member name after ZIP integrity checks.
`sukhoverkov_acquisition.json` records publisher/version, acquisition date,
URLs, checksums, sizes, attribution and procedure. CAS verification uses the
maintained `agrotox.sources.pubchem.PubChemClient`, with one retry, 0.4-second
pacing and unchanged raw HTTP-response snapshots. All acquisition products stay
ignored, and ordinary parser/model tests remain offline.

Final local source and provisional products are `sukhoverkov-reviewed-v2/`,
`sukhoverkov-labels-v2/` and `sukhoverkov-comparison-v2/` under `BASE`. The
provisional labels contain 77 positives / 89 commercial comparators, with
29 new connectivity groups and 16 new ring scaffolds. The two original invalid
forms still abstain; all 29 additions have valid features. Existing Model 2
targets remain 77 positives / 189 comparators. These provisional counts are
distinct from the unchanged promoted Model 1 cohort of 77 / 60.

The comparison keeps the original 137 evaluation cases and all original folds,
protecting expanded chemistry and study components. Eight prespecified profiles
include the seven canonical baselines and the existing balanced combined logistic
candidate. For that candidate, balanced accuracy changes from 0.8836 to 0.9224,
AUROC from 0.9866 to 0.9704 and Brier score from 0.0640 to 0.0627. At the unchanged
baseline-selected threshold 0.5/domain 0, false omissions change from 2/48 to 0/49
and screening coverage from 35.0% to 35.8%. The expanded one-sided 95% upper FOR
bound is **5.93%**, so the 5% criterion is not established even before accounting
for development rule selection and source dependence.

The source-review JSON freezes a conservative development promotion gate before
provisional outcomes: paired protected-group intervals must exclude losses greater
than 0.02 in AUROC/balanced accuracy and an increase greater than 0.02 in Brier,
with observed FOR at most 5% at the fixed baseline rule. The 500-draw conditional
AUROC-difference interval is −0.0522 to 0.0022; the Brier-difference interval is
−0.0093 to 0.0224. The gate fails, so the valid commercial evidence is retained
separately and no expanded model is promoted. These intervals condition on fixed
OOF predictions and exclude retraining/selection uncertainty. Structural membership
performance does not establish herbicidal activity, safety or commercial viability
of natural candidates. Prior releases remain unchanged.

`sukhoverkov-evaluation-v2/` retains paired intervals, extended metrics,
descriptor/composition diagnostics and a full-source transfer stress. Commercial
halogen prevalence among feature-supported forms rises from 63.8% to 65.5%,
versus 1.3% for positives; the strong collection-composition shortcut remains.
Protecting all secondary-source and chemical links holds out 74 positives and
55 comparators and leaves only three positives and 34 comparators for training.
The fixed balanced combined candidate has AUROC 0.717 and positive recall 0.514
on that severe 129-case stress. This is conditional development evidence under
source/chemistry shift, not an independent estimate of population performance.
The descriptor and neighbor stress profiles are retained alongside it.

### cropCSM commercial-reference acquisition — 2026-12-09

**Commercial reference outcome: `BLOCKED_ACCESS`; zero additions.** The
[cropCSM paper](https://doi.org/10.1093/bib/bbac042) reports 356 commercial
herbicides and cites Sukhoverkov et al. as reference 12 for that collection.
This establishes shared source lineage, without establishing the exact reason
for the 360-to-356 difference. The current data page supplies only the
experimental training download; an exact 356-member commercial file was not
located. The publisher supplementary-PDF route returned HTTP 403, and the
Europe PMC XML route returned HTTP 500 after a bounded attempt. The accessible
publisher HTML and official data-page snapshot remain in the local `raw/` cache.
No independent commercial evidence or corrected identities are claimed.

The official download
`https://biosig.lab.uq.edu.au/crop_csm/static/datasets/crop_csm_herbicide.csv`
was acquired on 2026-12-09. Despite the extension, it is tab-delimited with
`SMILES` and `ACTIVITY` columns: 4,513 records, 997 active and 3,516 inactive.
It is 257,068 bytes, SHA-256
`158d949eed93892bb28b39f1f022316e9483813a0118c87287de5a1283c33ffe`.
The unchanged structure processor finds 3,233 single-component feature-supported
records (2,747 unique full keys) and 1,280 multicomponent records; no fragments
are removed. Sixty-two feature-supported rows overlap the promoted Model 1
cohort by full key, so this is not an automatically independent evaluation set.
These inventory counts are not 4,513 verified activity observations or new
commercial training examples. Activity labels remain outside Model 1. Source
licensing, duplicate/activity conflicts, original assay context and family
overlap require review before any supplementary evaluation. That secondary task
is deferred while higher-priority allelochemical evidence is investigated.

### Duke discovery and first reviewed P1 addition — 2026-12-09

**Outcome: `PARTIALLY_ACCEPTED`; one new Model 1 training identity.** The
[USDA ARS/NAL catalog](https://catalog.data.gov/dataset/dr-dukes-phytochemical-and-ethnobotanical-databases)
identifies the archive and preliminary dictionary as CC0. The acquired archive
is pinned by Figshare file **43363335**, rather than inferred to match the
catalog's modification date. Its 6,033,990 bytes have SHA-256
`ff325bc477c355799d12194e2d172c9e181ba44e59056c5ca97f41db595b7d19`.
Dictionary file **43363338** is 20,719 bytes, SHA-256
`1b211fe8785f7ae3bc6049afabae75d12cb6581f60c0f9fcf7dccb53c8db1398`.
The local `duke_acquisition.json` records URLs, sizes, checksums, attribution,
date and the bounded `curl` procedure. No raw exports are committed.

The actual archive contains 29,585 chemicals, 28,929 chemical–activity rows,
2,432 activity terms and 2,043 references. `allelochemical_duke.py` selects
33 `Allelopathic`, 103 `Herbicide` and three `Phytotoxic` records: 139 activity
rows for 131 literal source names. Two `Herbicide-Safener` rows are excluded into
their own audit. The complete vocabulary is retained. There is no exported alias
table or molecular-structure column. `CHEMID` is a packed textual name, not an
InChIKey. The preliminary dictionary's synthetic `ID` column is absent from the
actual CSVs; row order must not be substituted for missing foreign identifiers.

Joins use exact source `CHEM`, `REFERENCE` and `FNFNUM`, with duplicate-key
failures. All 139 chemical-name joins succeed. Reference joins resolve 100 codes
exactly; 20 are blank and 19 remain unresolved. Composite codes are not silently
split or interpreted as complete citations. The separate occurrence table has
6,412 `FARMACY_NEW` rows for candidate names, preserving plant parts, native
amounts and references. Source-plant identity never becomes an activity-test
organism. Neither occurrence counts nor Duke's `Herbicide` category supplies a
training label or commercial status.

The initial inspection covers all 33 `Allelopathic` leads. One exact P1 route is
resolved: **5-hydroxyindole-3-acetic acid**, full key
`DUUGKQCEGZLZNO-UHFFFAOYSA-N`. Duke AGGNO 128670 points to `JAF37:1143`.
The [Hagin publication](https://doi.org/10.1021/jf00088a072), its publisher issue
contents and cached Crossref metadata resolve that code to the 1989 paper in
*Journal of Agricultural and Food Chemistry* 37(4), 1143–1149. Its title explicitly
designates the named compound as an allelopathic quackgrass aglycon. This supports
the existing **P1 traceable-designation** route. The primary full text returned
HTTP 403; no P2 primary experimental support, quantitative inhibition, exposure
conditions or independent natural-occurrence experiment is claimed. A single
PubChem name result, CID 1826, supplies an achiral free-acid structure whose full
key agrees with the maintained structure processor. The
[review input](../resources/duke_5hiaa_p1_review.json) pins both supporting snapshots
and preserves the native reference code and record-specific rationale.

The other leads remain unaccepted. In particular, generic 5-hydroxytryptophan
cannot select an L stereoisomer, and sclareol's referenced paper concerns fungal
metabolism rather than a verified plant-inhibition experiment. Missing or
misdirected references are not repaired by assuming that every annotation is
correct. No existing scientific hold is overwritten. All 5,508 baseline evidence
records remain unchanged; the 29 evidence-only commercial forms remain in their
separate release and are not smuggled into this training comparison.

Run in the locked offline analysis environment from the repository root, with
the transferred source cache and fresh output paths:

```sh
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
OLD=experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4
export UV_CACHE_DIR=analysis/.uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
uv run --project analysis --locked --offline python analysis/allelochemical_duke.py \
  "$BASE/raw/Duke-Source-CSV.zip" "$BASE/raw/DrDukesDatabaseDataDictionary-prelim.csv" \
  "$BASE/NEW_DUKE_REVIEW" --evidence "$OLD/reconciliation/candidate_evidence.json" \
  --review analysis/resources/duke_5hiaa_p1_review.json
uv run --project analysis --locked --offline python analysis/allelochemical_labels.py \
  "$BASE/NEW_DUKE_REVIEW/candidate_evidence.json" "$BASE/NEW_DUKE_LABELS" \
  --policy analysis/resources/allelochemical_classification_policy_v2.json
uv run --project analysis --locked --offline python analysis/allelochemical_expansion_comparison.py \
  "$OLD/labels" "$BASE/NEW_DUKE_LABELS" "$OLD/validation" "$BASE/NEW_DUKE_COMPARISON" \
  --include-profile lr-combined-balanced
```

Omit `--evidence` and `--review` for discovery only. Explicit review accepts only
P1 designation claims with resolved reference metadata, exact-form justification,
matching snapshot hashes and the existing policy checks. It does not turn source
keyword retrieval into activity labels. Final products are `duke-reviewed-v2/`,
`duke-labels-v2/`, `duke-comparison-v2/`, `duke-acceptance-v1/` and
`duke-source-stress-v1/`. The local acceptance script and source-acquisition
records are retained with the ignored research bundle and hashed by their releases.

The accepted **Model 1 development training cohort is now 78 positives / 60
comparators**, 138 full keys, 137 connectivity groups and 63 ring scaffolds.
The indole scaffold already exists; this addition broadens evidence and exact
identity coverage, without adding a new ring family. There are 136 feature-valid
compounds and the same two abstaining multicomponent forms. The current raw
balanced combined logistic candidate is refitted without profile selection or
calibration promotion; its artifact and training keys are in `duke-acceptance-v1/`.
It remains a research candidate with no frozen operating rule or qualification.

On the original 137 evaluation cases and unchanged protected folds, balanced
accuracy remains 0.8836, AUROC changes from 0.986565 to 0.985893, and Brier from
0.063985 to 0.064477. The 500-draw paired protected-group difference intervals are
−0.00404 to 0 for AUROC, 0 to 0 for balanced accuracy and −0.000425 to 0.000956
for Brier. The prespecified conservative development gate passes. At the fixed
baseline rule, false omissions remain 2/48 (4.17%); the one-sided upper bound is
12.54%, so the 5% target remains unestablished. Conditional intervals do not
include retraining/selection uncertainty or establish independent sampling.

The separate all-sources stress holds the entire transitive component containing
the new claim: 73 positives and 18 comparators. Only five positives and 42
comparators remain for training. The fixed candidate has AUROC 0.823 and positive
recall 0.767 on that 91-case stress. This is a severe source/chemistry-shift
diagnostic, not evidence that one new publication establishes independent transfer.

The shared label builder exposes this P1 identity as eligible in both task
columns, yielding 78 provisional Model 2 positives. **Model 2 is not refitted or
promoted**: its accepted 77-positive/189-comparator release remains unchanged.
Positive-precedence policy is preserved. Broad natural-library screening and
quantitative plant-response modeling remain separate.

### EPA PPIS registration references — 2026-12-09

**Outcome: `ACCEPTED_EVIDENCE_ONLY`; additional registration assertions for 15
already reviewed commercial identities, zero new structures or training labels.**
The [official PPIS download](https://www.epa.gov/ingredients-used-pesticide-products/ppis-download-product-information-data)
supplies active/cancelled XML, an XSD, ASCII formulations and chemical vocabularies.
The acquired 45,741,803-byte `PPIS-XML.zip` has SHA-256
`a4f217e976ddd1ea13b032e259d7ac5dad8437572d7c08ccef560e8cbf14acc8`.
Its four members are dated **2026-12-07**, covering Section 3 and Section 24(c).
Raw bytes remain unchanged; the six-file local `ppis_acquisition.json` and
[review snapshot hashes](../resources/ppis_2026_registration_review.json) pin the
schema, dictionary, formulation and crosswalk downloads as well. These are official
public EPA exports; no CC license is asserted and no raw export is committed.

The bounded first pass processes Section 3 only: 19,650 active and 83,302 cancelled
product records. Of these, 5,259 active and 8,277 cancelled records have official
herbicide type codes 34, 39 or 40. Their XML ingredient lists are empty throughout.
The live XML also differs from the old XSD, including missing product-level CAS
fields; no claim of strict XSD validation is made. The official ASCII
`formula.txt` recovers 7,664 active and 11,801 cancelled herbicide ingredient links,
spanning 659 PC codes. Nine active and 59 cancelled herbicide records lack an
ASCII formulation; their identifiers remain in a missing-data audit.

`allelochemical_ppis.py` streams the XML and joins exact Section 3 registration
numbers to the documented ASCII columns. It uses the
[EPA data dictionary](https://www.epa.gov/sites/default/files/2021-01/documents/ppis-data-dictionary.pdf)
positions for FORMULA (11-character registration, six-character PC code,
seven-character percentage), CHEMCAS and CHEMNAME. Chemical names and many-to-many
CAS mappings stay in a separate vocabulary. The source contains 13 malformed
CAS-layout records, seven CAS-checksum failures and one nonnumeric chemical PC
code; all 21 are retained as holds, without truncating them into other identities.
Sixteen name records have unresolved non-ASCII encoding. Of 154,223 formulation
records, 197 contain percentage encodings that differ from the documented implied
four-decimal layout; native strings remain visible and normalized quantities are
withheld. Ingredient membership does not depend on guessing these quantities.

The [reviewed reference overlay](../resources/ppis_2026_registration_review.json)
requires a unique valid CAS mapping, a matching source chemical-name alias and
one of the 29 independently reviewed exact Sukhoverkov identities. It retains
15 compound-level registration references: 12 have active-bucket records, while
cyanazine, dinitramine and desmedipham have only cancelled-bucket support under
these exact-form rules. The ambiguous phenmedipham PC code 098701 contains three
CAS numbers, including desmedipham's, and is excluded rather than treated as a
unique desmedipham identity. Registration references do not independently prove
marketing, current commercial availability or the herbicidal role of every active
ingredient in a combination product. They add no N1 labels and do not promote
the 29 commercial candidates into Model 1. Allelochemical-positive precedence
and both accepted training configurations remain unchanged.

Run from the repository root in the locked offline analysis environment:

```sh
BASE=experiments/data_acquisition/model1-expansion-2026-12-09
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline \
  python analysis/allelochemical_ppis.py "$BASE/raw/PPIS-XML.zip" \
  "$BASE/raw/ppis-formula.zip" "$BASE/raw/ppis-chemcas.zip" "$BASE/raw/ppis-chemname.zip" \
  "$BASE/NEW_PPIS_INVENTORY" \
  --commercial-review analysis/resources/sukhoverkov_2021_commercial_review.json
```

The final `ppis-inventory-v4/` retains all ingredient-registration leads,
PC vocabularies, reviewed-identity matches, missing formulations and malformed
crosswalk records. The optional overlay is an exact-CAS reference join, not an
identity-resolution service or automatic scientific acceptance. Section 24(c),
unreviewed PC identities and additional independent commercialization review
remain future work. No model refit is needed for this reference-only addition.

[HRAC's 2026 classification](https://hracglobal.com/tools/2026-hrac-global-herbicide-moa-classification)
provides an active-ingredient master list in XLSX, with and without molecular
structures, plus the classification poster and revision report. This is the
most direct source for extending the current 60-herbicide selection and
preserving mode of action. The master list is broader than a few representatives
per HRAC group; it is not a balanced bioactivity training set.

Acquire a dated copy, preserve active-ingredient name, HRAC group and source row,
then resolve exact structures through the existing identity pipeline. Review
salts, esters, stereochemistry, mixtures and parent identities before deduplicating.
HRAC inclusion supports recognized herbicide use, but does not supply a comparable
assay dose, species and inactive control for the current reviewed-activity schema.
Do not label these as synthetically originating merely because they are marketed.

[WSSA's herbicide resources](https://wssa.net/weed/herbicides/) provide names,
structures and classification links for cross-checking identity. They are a
complementary authority, not an independent replicate of an HRAC label.

## Natural compound candidates

| Source | Acquisition route and retained evidence | Appropriate role | Limits |
|---|---|---|---|
| [COCONUT downloads](https://coconut.naturalproducts.net/download) | Versioned CSV/SDF exports; archive release, checksum, COCONUT ID, structure, original source and occurrence references where available | Broad structure library for later screening and diversity sampling | A natural-product collection is not a labeled herbicide assay; inspect provenance before asserting natural occurrence |
| [LOTUS](https://lotus.naturalproducts.net/) and its [primary paper](https://elifesciences.org/articles/70780) | Structure–organism–reference records via the portal/Wikidata; freeze query results and retain DOI, taxon, structure identifiers and references | Natural-occurrence evidence and traceable literature leads | Occurrence is not activity or inactivity; overlapping sources must be deduplicated |
| [KNApSAcK Core](https://www.knapsackfamily.com/knapsack_core/top.php) | Search by metabolite, organism, formula, C_ID, CAS, InChIKey or SMILES; retain C_ID, species and underlying reference | Targeted occurrence checking and literature discovery | Public query access does not establish unrestricted bulk reuse; verify snapshot terms and provenance before automated bulk acquisition |

The COCONUT download page currently offers the **October 2026** release,
including CSV and SDF, and states CC0 licensing. Its database “active/inactive”
dump terminology must not be interpreted as a herbicidal assay outcome. The
[COCONUT 2.0 primary publication](https://pmc.ncbi.nlm.nih.gov/articles/PMC11701633/)
describes the curated collection and archived data.

LOTUS defines natural products by documented structure–organism relationships;
its paper documents CC0 dissemination and frozen snapshots in the
[LOTUS Zenodo community](https://zenodo.org/communities/the-lotus-initiative).
Archive an exact export instead of depending on a changing live query.

KNApSAcK Core reports 63,735 metabolites and 159,606 metabolite–species pairs,
last updated July 3, 2026. The [legacy download page](https://www.knapsackfamily.com/KNApSAcK/)
lists a 2008 package; do not mistake that for a current Core snapshot.
No current bulk export or reuse permission was established in this review.

These three sources should initially be an **unlabeled screening pool**, not
negative controls. Natural occurrence can be recorded independently once its
references are checked. Natural herbicides remain natural and active at once.

## Plant bioactivity and tested negatives

The primary study [A large-scale crop protection bioassay data set](https://www.nature.com/articles/sdata201532)
describes crop-protection literature deposited in ChEMBL, including organism-level
herbicidal measurements. Its suggested starting point is to search assay
descriptions for “herbicidal” and inspect the returned assays. The
[ChEMBL search guide](https://www.ebi.ac.uk/training/online/courses/chembl-quick-tour/accessing-chembl-data/searching-using-the-web-interface/)
and [web-service documentation](https://www.ebi.ac.uk/chembl/api/data/docs)
provide retrieval routes. Prefer this activity source for comparable tested
actives/inactives over inferring labels from NP database absence.

[PubChem BioAssay AID 389133](https://pubchem.ncbi.nlm.nih.gov/bioassay/389133)
is a concrete plant-growth assay lead (Amaranthus growth inhibition at 100 µM).
It is a curation lead, not an imported label or proof that all its records are
suitable negatives. Trace its original paper, units, qualifiers, species,
controls, duration and measured outcomes. ChEMBL and PubChem can mirror the same
publication: deduplicate at publication/assay/compound level before splitting.

An acceptable negative must be tested under a defined plant assay policy with
adequate exposure and controls. “Not registered”, “not found”, mammalian
nontoxicity, target binding alone, and unknown activity do not qualify.
Choose a biologically coherent endpoint and threshold before curation; record
species, dose/concentration, duration, route, units and outcome alongside the
primary citation. A string policy identifier does not establish comparability.
Conflicting assays need review rather than averaging away species dependence.

## Readiness for expansion

The structural command already accepts CSV/Parquet lists with `compound_id`
and SMILES, without toxicity or PubChem resolution. Keep source-specific
metadata in a separate provenance table keyed by compound ID, and preserve
original formulas/InChIKeys for identity checks. `--candidates` writes explicit
blocked states while reviewed activity models lack support.

Before broad screening, obtain reviewed positive and negative plant-activity
examples, including natural actives and tested natural inactives, across enough
scaffolds for validation. Reserve independent compounds/publications as an
external check. Evaluate label policy, balanced accuracy, precision–recall,
calibration and similarity domain before choosing a model; the current formula
selection result is not that acceptance check. Only then freeze a natural-product
release and score it in batches, preserving IDs, model/input hashes and review
flags. Scaling to an entire collection will need a batch interface: the current
command loads the supplied candidate list in memory and uses direct pairwise
training similarity, so it is intended for reviewed subsets initially.

No full external collection was downloaded or appended to training here. This
follows the requested order—establish reliable activity classification before
large-scale natural-product screening—and avoids manufacturing negative labels.

## Screening heuristic references

[Lipinski and colleagues](https://pubmed.ncbi.nlm.nih.gov/11259830/) concern oral
solubility/permeability; transplanting their ranges to agrochemicals is a
hypothesis to assess, not an activity test.
[Tice (2001)](https://doi.org/10.1002/1526-4998(200101)57:1%3C3::AID-PS269%3E3.0.CO;2-6)
examines agrochemical screening properties. The implemented numerical proxy
follows the explicitly reported [2022 primary screening study](https://www.mdpi.com/2073-4395/12/7/1635),
using RDKit definitions. The original Tice full text was not retrievable in this
review, so original-calculator equivalence is not asserted.
[Avram et al. (2014)](https://link.springer.com/article/10.1186/s13321-014-0042-6)
provides an additional primary comparison of pesticide-likeness methods.

[Ertl and Schuffenhauer (2009)](https://link.springer.com/article/10.1186/1758-2946-1-8)
describe the fragment/complexity synthetic-accessibility heuristic. The actual
implementation is [RDKit's bundled SA scorer](https://github.com/rdkit/rdkit/blob/master/Contrib/SA_Score/sascorer.py)
with its packaged fragment scores. Neither SA nor any rule violations become
activity labels. Exact locked versions are stored with local model products.

## Measured assay acquisition checkpoint — 2026-10-28

The [structural validation checkpoint](structural_validation_check.md) now
documents a bounded pipeline acquisition from ChEMBL_37: 14 assays from separate
publications, 157 activity records and 154 unique structures (28 scaffolds).
The local raw bundles preserve source values, inequality qualifiers, structures,
publication records, request parameters and database version. Review exports
retain source hashes; no activity or origin labels were attached automatically.

The acquisition adds 149 structures outside the existing selection, but more
records did not establish sufficient independent negative-bearing scaffolds.
A source-reported response-band pilot has insufficient support for five/three
folds and poor two-fold performance. Cross-assay dose, species, timing, units,
publication duplication and response thresholds still require explicit review.
The pipeline entry point is `agrotox.chembl.fetch_assay`; raw and generated
artifacts remain ignored under `analysis/outputs/chembl-2026-10-28/`.

## Dietary comparator review pilot — 2026-11-04

`analysis/resources/dietary_candidate_seeds.tsv` supplies **40 public candidate
names** with food-use references and explicit caveats: 20 amino acids, six sugars,
five polyols, seven fatty acids and two organic acids. This is a deliberately small
review pilot, not 200 verified safe compounds. The amino-acid source is
[21 CFR 172.320](https://www.ecfr.gov/current/title-21/section-172.320), which sets
conditions for nutrient addition. Other rows cite specific food-use provisions or
FDA GRAS notices. The fructose/maltose references concern mixtures (HFCS/malt
syrup); those rows explicitly require exact-compound dose review. GRAS notices
apply to proposed uses, not unlimited exposure. High-dose safety, natural-occurrence
references and plant activity remain unreviewed for every row.

The source check identified a substantive counterexample to generic benign labels:
[the EPA registration-review table](https://downloads.regulations.gov/EPA-HQ-OPP-2021-0336-0002/content.pdf)
lists caprylic/capric acids in herbicide products despite their edible-source fatty
acid food-use provision. They are retained on **hold** as rejected presumed plant
negatives. Lauric acid is conservatively held for biological-activity review, not
claimed to be a registered herbicide. Xylitol has a separate
[FDA dog-toxicity warning](https://www.fda.gov/animal-veterinary/animal-health-literacy/paws-xylitol-toxic-dogs).
These examples show why the comparison needs separate human dietary exposure,
non-target hazard and plant-response axes. The seed caveats are a source review
by the analysis workflow, **not completed human adjudication**.

Acquire identities explicitly, then rebuild offline (fresh output paths):

```bash
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis python analysis/dietary_candidates.py --fetch --snapshots analysis/outputs/dietary-pubchem-new
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis python analysis/dietary_candidates.py --snapshots analysis/outputs/dietary-pubchem-new --features analysis/outputs/structure-2026-10-28-stress-baseline/structural_features.parquet --output analysis/outputs/dietary-review-new
```

The online step retains timestamped query URLs and full PubChem property responses
in numbered JSON snapshots. Retries cover transient HTTP errors; partial acquisition
remains preserved if a later request fails. A failed or interrupted acquisition is
not a complete bundle. Offline build requires one unique snapshot per seed name,
a single CID/property record, valid single-component RDKit chemistry, exact
PubChem/RDKit InChIKey agreement and no duplicate candidate InChIKeys. Identity
agreement verifies internal structural consistency; a person must still check name,
stereoisomer, anomer and source-record meaning. New name resolution can change.

Products are `candidates.tsv` (exactly name, PubChem CID, SMILES, InChIKey),
`review.csv` (citations, caveats, identity status, blank dose/population/reviewer/
decision fields), `features.parquet` (2048-bit Morgan vectors, descriptors, formulas,
scaffolds; **all model targets null**), `overlaps.csv` (exact canonical or first-block
InChIKey matches to existing chemistry) and a hash manifest. Holds remain in the
four-column candidate export for transparent review; it is not a training-label
file. Exact matching does not cover every salt, tautomer or stereochemical issue.
The 4 November local pilot verified all 40 structures, found 29 in the shared
ACYCLIC scaffold group and identified L-proline already in the natural-product
selection. Do not place shared identities into different training/test roles.

Before accepting any comparator, save a versioned copy of `review.csv`; specify
species/population, dose with units, exposure route/duration and primary safety
reference, document natural occurrence separately, and have the researcher sign
and decide each row. Keep the frozen template unchanged. If the target is plant
inactivity, obtain tested-negative plant assays rather than converting dietary
use to activity=0. Broaden scaffold/family diversity after reviewing this pilot;
adding many closely related nutrients does not create independent validation.

The [preliminary automated review](dietary-triage.md) now acquires PubChem hazard/
toxicity records and dated official food-use documents, then prioritizes the
worksheet using inspectable rules, textual leads and explicit evidence gaps.
Its provisional dietary shortlist is a review aid, not accepted safety or plant
activity truth; original candidate and human-review files remain unchanged.

## Expanded user-verified dietary list — 2026-11-05

The local `notes/plant_animal_food_compounds_200.tsv` contains 200 distinct names,
PubChem CIDs and supplied InChIKeys. The user reports these compounds verified
benign. Its four columns contain identity data, not the supporting exposure,
reviewer or source records. Preserve the assertion and its scope separately from
what the structural audit establishes; do not infer plant inactivity from it.

A fresh offline audit at
`analysis/outputs/food-comparator-200-audit-2026-11-05/` reproduces all 200 supplied
SMILES-to-InChIKey pairs. All 200 have 2048-bit Morgan fingerprints; 192 have
supported formula features. Eight charged records are unsupported by the current
formula workflow. PubChem CID-to-structure correspondence was not independently
re-fetched, and this is not an independent benignity assessment.

All 40 earlier pilot identities are included: 160 additional full-key identities.
There are 43 scaffold groups, with 98/200 compounds sharing ACYCLIC. Sixteen exact
full-key matches occur with the original selection (17 including connectivity-only
matches); none occur with the 154 assay candidates. Match counts refer to distinct
new-list rows, not pairwise overlap records. The 45 connectivity matches to the
40-compound pilot include stereochemical alternatives and are not 45 exact matches.

Products: `audit.json`, `identity_checks.csv`, `overlaps.csv`, `features.parquet`
and the executed `audit.py`, with input/code/output hashes and RDKit/Polars versions
in `manifest.json`. Biological target columns remain null; no classifier was fitted.
The source TSV, prior review worksheets and frozen model bundles were unchanged.
To reproduce locally, copy the retained `audit.py` into a fresh empty directory
under `analysis/outputs/` and run it with `analysis/.venv/bin/python`. It requires
the original TSV and three earlier feature bundles recorded in its manifest.
Do not rerun into the frozen audit directory.

The [findings notebook](../../notes/notebooks/findings.py) verifies these output
hashes and the current TSV hash, then presents a concise opening update and a
section 6.1 with scaffold counts and interactive identity/overlap tables. Older
40-compound pilot sections remain historical. Next retain cited dose/population/
duration/reviewer decisions, check CIDs, reconcile overlap and define whether the
next model predicts dietary-comparator membership or measured plant response.
