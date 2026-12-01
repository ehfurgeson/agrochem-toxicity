"""Focused HTML presentation and source-linked prose for the research-week package."""

import html
import json
from collections import defaultdict


def table(headers, rows):
    return '<table><thead><tr>' + ''.join(f'<th>{html.escape(str(x))}</th>' for x in headers) + (
        '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{html.escape(str(x))}</td>'
        for x in row) + '</tr>' for row in rows) + '</tbody></table>')


def write_delivery(output, members, descriptors, coverage, cards, resource, inputs):
    from goal_week import BUNDLES, ROOT, read_csv, write_csv, write_json

    primary = [m for m in members if 'weed_inhibition_pp' in m]
    medians = {(r['group'], r['feature']): r for r in descriptors if r['stratum'].startswith('historical')}
    active_mw = medians['natural_active_K1998', 'mw']['median']
    commercial_mw = medians['selected_herbicide_comparator', 'mw']['median']
    model_rows = []
    cohort_per_class = []
    for r in read_csv(output / 'cohort_model_metrics.csv'):
        for metric in ('precision', 'recall', 'f1'):
            model_rows.append({'profile': r['profile'], 'target': r['target'], 'n': r['n'],
                               'metric': metric + '_positive_class_1', 'value': r[metric],
                               'unit': 'fraction', 'coverage': 1,
                               'evaluation': 'shared scaffold-held-out diagnostic; selected cohorts',
                               'source': BUNDLES['cohort_models'] + '/reports.csv'})
        tn, fp, fn, tp = (int(r[k]) for k in ('tn', 'fp', 'fn', 'tp'))
        class_f1 = []
        for label, correct, false_positive, false_negative in ((0, tn, fn, fp), (1, tp, fp, fn)):
            precision = correct / (correct + false_positive) if correct + false_positive else 0
            recall = correct / (correct + false_negative) if correct + false_negative else 0
            f1 = 2 * correct / (2 * correct + false_positive + false_negative)
            class_f1.append(f1)
            cohort_per_class.append({'profile': r['profile'], 'target': r['target'], 'class': label,
                                     'n': r['n'], 'precision': precision, 'recall': recall, 'f1': f1,
                                     'class_definition': 'reviewed natural occurrence cohort' if label == 0
                                     else 'selected commercial-herbicide comparator cohort'})
        model_rows.append({'profile': r['profile'], 'target': r['target'], 'n': r['n'],
                           'metric': 'macro_f1', 'value': sum(class_f1) / 2, 'unit': 'fraction',
                           'coverage': 1, 'evaluation': 'derived from saved held-out confusion counts',
                           'source': BUNDLES['cohort_models'] + '/reports.csv'})
    for r in read_csv(output / 'oral_model_metrics.csv'):
        model_rows.append({'profile': r['profile'], 'target': 'log10_rat_oral_LD50_mg_kg',
                           'n': r['n'], 'metric': 'mae', 'value': r['mae_log10'],
                           'unit': 'log10(mg/kg)', 'coverage': 1,
                           'evaluation': 'fixed chemical-held-out folds; original-study transfer unsupported',
                           'source': BUNDLES['oral_models'] + '/metrics.csv'})
    class_metrics = read_csv(output / 'oral_agreement_classification.csv')
    per_class = []
    for r in class_metrics:
        for metric in ('macro_f1_scored', 'low_ld50_recall_all_cases', 'low_ld50_in_high_bin'):
            model_rows.append({'profile': r['policy'], 'target': 'derived_regressor_historical_LD50_bin',
                               'n': r['cohort_n'], 'metric': metric, 'value': r[metric],
                               'unit': 'count' if metric.endswith('high_bin') else 'fraction',
                               'coverage': r['coverage'], 'evaluation': 'retrospective shared-label diagnostic',
                               'source': BUNDLES['agreement'] + '/classification.csv'})
        matrix = json.loads(r['confusion_scored'])
        for i, name in enumerate(('low', 'medium', 'high')):
            predicted = sum(row[i] for row in matrix)
            observed = sum(matrix[i])
            per_class.append({'policy': r['policy'], 'bin': name, 'scored_n': r['scored_n'],
                              'cohort_n': r['cohort_n'], 'coverage': r['coverage'],
                              'scored_observed_support': observed,
                              'precision_scored': matrix[i][i] / predicted if predicted else '',
                              'recall_scored': matrix[i][i] / observed if observed else '',
                              'warning': 'scored-case recall excludes abstentions; see all-case low recall'})
    write_csv(output / 'model_summary.csv', model_rows)
    write_csv(output / 'cohort_per_class_metrics.csv', cohort_per_class)
    write_csv(output / 'oral_per_class_metrics.csv', per_class)
    weights = read_csv(output / 'logistic_coefficients.csv')
    by_feature = defaultdict(list)
    for row in weights:
        by_feature[row['feature']].append(float(row['coefficient']))
    weight_summary = [{'profile': 'formula_raw', 'target': 'provenance_comparator_target',
                       'feature': feature, 'folds': len(values), 'mean_coefficient': sum(values) / len(values),
                       'min_coefficient': min(values), 'max_coefficient': max(values),
                       'scale': 'each training-fold standard deviation',
                       'interpretation': 'association with commercial comparator membership; not causal'}
                      for feature, values in sorted(by_feature.items())]
    write_csv(output / 'logistic_weight_summary.csv', weight_summary)
    oob = sorted(read_csv(output / 'forest_oob_importance.csv'),
                 key=lambda r: -float(r['mean_f1_drop']))[:10]
    write_csv(output / 'forest_oob_top10.csv', oob)
    binding = read_csv(output / 'interactions.csv')
    entities = read_csv(output / 'protein_entities.csv')
    contacts = read_csv(output / 'author_reported_contacts.csv')
    for interaction in binding:
        interaction['proteins'] = [e for e in entities if e['pdb_id'] == interaction['pdb_id']]
        interaction['reported_contacts'] = [c for c in contacts if c['pdb_id'] == interaction['pdb_id']]
        interaction['residue_mapping'] = 'held; paper numbering retained, no sequence offset guessed'
        interaction['affinity'] = None
    write_json(output / 'binding_case_studies.json', binding)

    experiments = """# Proposed next experiments

This is a research proposal. No assay has been run, funded, powered or approved.
The laboratory must review feasibility and handling before execution. Numerical
field exposure/hazard thresholds remain unresolved.

## Matched plant assay

Retain barnyardgrass and radish normal-seedling germination at 15 days with the
reviewed 20/30 C cycle, filter paper, nominal single-compound concentrations and
Tween 20 at 100 mg/L. Authenticate material, full structure, purity and lot, and
retain matched species water and vehicle controls in every block. Never substitute
essential oil, a salt, an isomer or encapsulated material for the declared form.

The small proposal includes thymol as the active-response example, 1,8-cineole
as the measured weak-germination example, and carvacrol as the crop-injury and
known aquatic-liability comparator. Add pelargonic acid as an exploratory acyclic
chemistry example with activity unknown under this protocol. Its historical
occurrence membership does not establish a matched response. A laboratory should
select an assay-relevant commercial positive control after a pilot demonstrates
response in this germination endpoint. Each comparison retains its distinct role.

Use a proposed twofold dose series of 15.625, 31.25, 62.5, 125, 250 and 500 mg/L,
subject to verified solubility, exposure and vehicle compatibility. Failure at a
concentration is a held exposure condition, not zero activity. At least five
independent dishes of 50 seeds per arm/dose per run and three independently
prepared, randomized runs are a starting design proposal. Keep dish-level counts
and normal/abnormal seedling status, survival and timing. Run replication does not
create independent publications or satisfy the existing five-fold joint split.
Determine final sample targets from desired CI width and crop-injury miss costs
before starting. Block by seed lot and run, blind readout where feasible, and
prespecify exclusions. Measure starting and ending dissolved concentrations,
especially for volatile/poorly soluble materials, and retain nominal and measured
axes separately. Estimate dose-response and treatment/control uncertainty from
raw dish data without treating seeds in one dish as independent experiments.

## Toxicity and validation dependencies

Recover original rat oral reports and exact tested forms before source admission.
Do not commission new lethal-dose experiments to repair catalog lineage. For the
existing aquatic endpoints, request raw data and fitted EC50 confidence limits,
solvent controls and measured exposure profiles for free thymol/carvacrol. Keep
EFSA's verified-nominal 8.99 mg/L carvacrol result distinct from nominal 19.81 mg/L
and chronic 0.843 mg/L EC10. Resolve the fish taxon conflict before use.

For model development, acquire new same-protocol studies and chemistry groups
spanning weak/intermediate/strong responses in both arms. Audit transitive joint
groups before split assignment. The existing minimum remains five folds, three
development groups and two outer groups with required arm/response support.
Set sample targets from precision and error costs rather than those minima alone.
Freeze preprocessing and any agreement rule on development evidence, establish
applicability/calibration, and evaluate once on genuinely untouched study/chemical
groups. Report crop-injury/hazard misses and coverage at an equal review budget.

## Binding follow-up

Independently inspect deposited density where available and verify source residue
numbering against construct and author-chain mappings. Keep 1KMH's unavailable
released-data limitation. Recover the cornexistin functional-assay SI, uncertainty
definition and chemical species in solution. Verify weed orthologs and compatible
affinity measurements separately. Two positive complexes cannot validate a
binding model or show weed selectivity.
"""
    (output / 'next_experiments.md').write_text(experiments, encoding='utf-8')

    slides = []

    def add(title, body, source, notes):
        slides.append({'title': title, 'body': body, 'source': source, 'notes': notes})

    add('Natural compounds and herbicide evidence',
        '<p class="lead">A preliminary research package</p>'
        '<p>Matched plant response, endpoint-specific toxicity and two known protein complexes</p>'
        '<p class="muted">30 November 2026</p>'
        '<p class="takeaway">Three informative dossiers. Zero qualified nominations.</p>',
        'One-week roadmap, 28 November 2026; protocol.json',
        'Scope: preliminary research, not field efficacy, validated safety or a calibrated screen. '
        'The final package reuses frozen releases and adds a separate AI occurrence/source review. '
        'No new model training or human label adoption occurred.')
    add('Biological groups and evidence support',
        table(['Historical stratum', 'Exact structures'], [
            ['Natural active, K1998 policy', 5], ['Natural activity unknown', 14],
            ['Natural tested low, K1998 policy', 0], ['Selected herbicide comparators', 58]]) +
        '<p>The separate matched assay has two active-response forms and one tested-low form, '
        'all in one study and one joint group.</p>'
        '<p class="takeaway">Commercial use, occurrence and measured response remain separate fields.</p>',
        'historical_group_counts.csv; group_membership.csv; support_summary.json',
        'The 19 historical occurrence labels retain their human adoption policy. The three new '
        'occurrence links use Table 1 of Angelini 2003 (10.1021/jf0210728) and have AI experimental '
        'review status. No cross-assay three-class model is supported. The commercial cohort is purposive '
        'and was not tested in the matched plant experiment. Unknown never means inactive.')
    plant_table = [[m['name'], f'{float(m["weed_inhibition_pp"]):.1f}',
                    f'{float(m["crop_inhibition_pp"]):.1f}'] for m in primary]
    add('Matched weed and crop response',
        table(['Compound', 'Barnyardgrass inhibition (%)', 'Radish inhibition (%)'], plant_table) +
        '<p>Normal-seedling germination, nominal 250 mg/L, 15 days. '
        'Tween 20 control at 100 mg/L.</p>'
        '<p class="takeaway">Thymol meets the descriptive bands. Carvacrol injures the crop. '
        '1,8-cineole has weak germination inhibition here.</p>',
        'Angelini 2003, DOI 10.1021/jf0210728, Tables 5/6; plant_measurements.csv',
        'Each source treatment has five dishes of 50 seeds. Inhibition equals 100*(1-treated/control), '
        'using species-matched vehicle-control means. Negative values retain stimulation. Native SE '
        'and values survive in the audit. No paired confidence interval is available without covariance '
        'or raw dish data. Bands are weed >=40% and crop <=20%, descriptive development thresholds. '
        'A low germination response does not rule out seedling-length or timing effects.')
    add('Descriptor distributions',
        '<img class="plot" src="descriptor_points.svg" alt="Raw molecular weight and calculated logP by historical group">' +
        f'<p>Median molecular weight: {active_mw:.1f} g/mol in 5 natural active forms and '
        f'{commercial_mw:.1f} g/mol in 58 commercial comparators.</p>'
        '<p class="takeaway">Selection and chemistry differ. Small groups limit biological inference.</p>',
        'descriptor_raw.csv; descriptor_summary.csv; inherited membership from reviewed-progress release',
        f'Unadjusted difference of medians (commercial minus natural active) is '
        f'{commercial_mw-active_mw:.1f} g/mol. It describes selected groups, not a causal feature effect. '
        'Raw points, min/median/max and missingness accompany MW, calculated logP, TPSA, donors, '
        'acceptors, rotatable bonds and halogen presence. No significance fishing or new classifier.')
    add('Toxicity values and unequal coverage',
        table(['Exact form', 'Rat oral LD50 (mg/kg)', 'Daphnia 48 h EC50 (mg/L)'], [
            ['Thymol', '980, provider record', '19.18, nominal'],
            ['Carvacrol', '810, provider record', '19.81, nominal'],
            ['1,8-cineole', 'Unknown in consumed release', 'Unknown in consumed ledger']]) +
        '<p>Historical exact oral coverage: 1/5 natural active forms versus 26/58 commercial comparators.</p>'
        '<p class="takeaway">The 1,080 / 3,400 mg/kg bins describe evidence. Lower LD50 means greater lethal potency.</p>',
        'toxicity_evidence.csv; oral_bin_coverage.csv; Yammine 2023 DOI 10.1016/j.foodcont.2022.109317',
        'Thymol/carvacrol oral source cells are verified ICE provider records, not verified original '
        'experiments. Observation window, test purity and overlap remain open. The two exact values '
        'are below the historical low-bin boundary. Bounds remain separate and source ranges remain '
        'visible. Original-study comparability is unresolved, so no pooled safer-than-herbicide claim '
        'is made. EFSA carvacrol 8.99 mg/L uses analytically verified nominal concentrations and stays '
        'separate. Chronic reproduction, algae, earthworm and held fish records remain endpoint-specific '
        'liabilities. Source: 10.2903/j.efsa.2020.6070. Natural origin does not resolve these liabilities.')
    add('Model error and hazard-tail tradeoffs',
        table(['Oral diagnostic', 'MAE log10(mg/kg)', 'Scored coverage', 'Low cases called high'], [
            ['Descriptor forest', '0.6336', '100%', '5'],
            ['Morgan ridge', '0.5960', '100%', '116'],
            ['Strict bin agreement', 'Not a regressor', '56.0%', '1']]) +
        '<p>Strict agreement scores 56% of 4,234 cases. All-case low-bin recall is 56.9%.</p>'
        '<p class="takeaway">Lower mean error does not qualify a hazard screen.</p>',
        'oral_model_metrics.csv; oral_agreement_classification.csv; oral_agreement_budget.csv',
        'Historical median baseline MAE 0.6494, descriptor ridge alpha 1 MAE 0.6478. Derived-bin '
        'macro-F1 on scored cases: forest 0.345, Morgan 0.431, agreement 0.385. Agreement leaves '
        '763 actual low cases unscored. Its 23-form high pool includes one actual low form, '
        'GFBDYLUWSMRLAC-UHFFFAOYSA-O, with a provider 245 mg/kg value and unresolved tested '
        'counterions. Zero low values in its retrospective top 12 is not reliability validation. '
        'Morgan minus forest MAE interval is -0.0606 to +0.0132 conditional on fitted predictions. '
        'Eight provider labels do not establish original-study groups. Cohort-model positive-class F1, '
        'precision/recall, standardized logistic weights and forest OOB importance are separate products. '
        'Their target is provenance_comparator_target, not biological activity. OOB repeat SD measures '
        'stability, not feature-level significance. Shared labels/families provide no independent votes.')
    add('Tentoxin and spinach ATPase',
        '<p class="lead">1KMH: an experimental alpha/beta-interface complex</p>'
        '<p>Tentoxin and deposited TTX share the full parent key. The source reports 3.4 Å resolution.</p>'
        '<p>Spinach ATPase constructs: alpha 507 residues (P06450), beta 498 residues (P00825).</p>'
        '<p>The paper describes beta Asp83 hydrogen bonding and alpha hydrophobic contacts.</p>'
        '<p class="takeaway">Released experimental data flag N. Affinity and sequence-residue mapping remain unresolved.</p>',
        'DOI 10.1073/pnas.052546099; RCSB 1KMH; interactions.csv; author_reported_contacts.csv',
        'Exact key SIIRBDOFKDACOK-LFXZBHHUSA-N. The reported interface suggests restriction of '
        'catalytic conformational changes. Contact provenance is author interpretation of the structure, '
        'without new distance calculations. Alpha Ile63/Leu65/Val75/Tyr237/Leu238/Met274 retain paper '
        'numbering. Deposited constructs are not current full UniProt sequence versions or weed '
        'orthologs. The 0.05 mM preparation concentration is not an affinity measurement. No density '
        'validation, original occurrence adjudication or species-selectivity claim follows here.')
    add('Cornexistin and maize transketolase',
        '<img class="forms" src="binding_forms.svg" alt="Exact parent and bound chemical forms of tentoxin and cornexistin">'
        '<p>8CI0 binds diacid UP0. Parent cornexistin remains a distinct exact form.</p>'
        '<p>Maize target, E. coli expression host. Reported resolution 1.902 Å.</p>'
        '<p class="takeaway">Reported enzyme IC50: 50 ± 5 µM. Binding affinity remains unknown.</p>',
        'DOI 10.1002/chem.202300199; RCSB 8CI0; binding_case_studies.json',
        'Parent ILMHTGUGRLGMCR-LRIVTRFWSA-N, C16H20O6; bound '
        'YFQGJJCDYCWLSI-KRKAZGBPSA-N, C16H22O7. The source proposes anhydride hydrolysis. '
        'A graph-opening check agrees at connectivity level and leaves stereochemical provenance open. '
        'UP0 blocks the active-site entrance between monomers. Reported contacts include '
        'Arg369/Ser396/His474/Arg533 and other paper-numbered residues in the contact ledger. '
        '8EL is a thiamine-related cofactor. The 688-residue construct maps to Q7SIC9 with sequence '
        'version unknown. IC50 refers to parent added in a functional assay, with uncertainty type '
        'and solution speciation unresolved. No Kd/Ki, complete residue mapping or weed selectivity.')
    add('Three dossiers remain held',
        table(['Form', 'Research role', 'Decision'], [
            [c['compound_names'][0], c['review_roles'][0].replace('_', ' '), 'Held'] for c in cards]) +
        '<p>All three have source-backed AI occurrence links. Independent adjudication remains open.</p>'
        '<p>Required hazards, original-source lineage and exposure thresholds still need review.</p>'
        '<p class="takeaway">Zero qualified nominations is the supported outcome.</p>',
        'candidate_cards.json; review_decisions.csv; source_review.csv; occurrence_evidence.csv',
        'Each card keeps exact form, native plant context/provenance, uncertainty, oral and aquatic '
        'records, other endpoint liabilities, linked model versions and required next sources. '
        'Occurrence evidence does not override crop injury, hazard concern or missingness. No '
        'score compensation, ranking or promotion occurs. Access requests specify Jenner 1964 '
        'compound rows and the original charged 245 mg/kg material. Requests are prepared, not sent.')
    add('Next evidence and experiments',
        '<p class="lead">A matched dose series with explicit controls</p>'
        '<p>Thymol: active-response example. 1,8-cineole: weak-response comparator. '
        'Carvacrol: crop-injury and hazard-positive comparator.</p>'
        '<p>Add acyclic exploratory chemistry, authenticate each lot, retain water/vehicle controls '
        'and verify exposure. Preserve independent dishes and runs.</p>'
        '<p>Recover original toxicity records and residue mappings before new qualification claims.</p>'
        '<p class="takeaway">The next study must add independent support. This proposal has not been run or powered.</p>',
        'next_experiments.md; source_search.csv; source_review.csv; README.md',
        'The proposal specifies six nominal doses, raw dish counts and a starting replication design '
        'subject to laboratory feasibility and a precision calculation. Repeated laboratory runs cannot '
        'substitute for new studies in the existing protected split. The frozen question, five-fold '
        'support contract and review budget remain unchanged. Future calibration and untouched '
        'study/chemical evaluation precede any agreement qualification. Neither field use nor '
        'a safer-herbicide conclusion follows from the preliminary package.')

    css = """
    *{box-sizing:border-box}html,body{margin:0;background:#e4e9e5;color:#182b28;font-family:Arial,sans-serif}
    .slide{width:1280px;height:720px;margin:24px auto;background:#fbfcf8;padding:48px 66px;
      position:relative;overflow:hidden;page-break-after:always}
    h1{font-size:44px;font-weight:600;line-height:1.12;margin:0 0 28px;max-width:1120px}
    p{font-size:25px;line-height:1.35;margin:20px 0}.lead{font-size:35px;margin:35px 0}
    .muted{color:#566b63}.takeaway{font-size:25px;font-weight:600;color:#245a48;margin-top:25px}
    table{border-collapse:collapse;width:100%;font-size:24px;line-height:1.25;margin:12px 0 22px}
    th,td{text-align:left;border-bottom:1px solid #b7c8bf;padding:13px 12px}
    th{font-size:21px;color:#38624e;font-weight:600}.source{position:absolute;bottom:24px;left:66px;
      right:80px;font-size:15px;line-height:1.25;color:#55685e}.page{position:absolute;right:32px;
      bottom:24px;font-size:16px;color:#55685e}.plot{display:block;width:1040px;height:330px;object-fit:contain}
    .forms{display:block;width:1080px;height:270px;object-fit:contain}
    .slide:first-child{padding-top:92px}.slide:first-child h1{font-size:60px;max-width:1000px}
    .slide:first-child .source{font-size:16px}
    @page{size:1280px 720px;margin:0}
    @media print{html,body{background:white}.slide{margin:0;break-inside:avoid}}
    """
    sections = []
    for i, slide in enumerate(slides, 1):
        sections.append(f'<section class="slide" id="slide-{i}"><h1>{slide["title"]}</h1>'
                        f'{slide["body"]}<div class="source">{html.escape(slide["source"])}</div>'
                        f'<div class="page">{i}</div></section>')
    document = ('<!doctype html><html lang="en"><meta charset="utf-8">'
                '<title>Natural compounds and herbicide evidence</title><style>' + css + '</style>' +
                ''.join(sections) + '</html>')
    (output / 'presentation.html').write_text(document, encoding='utf-8')
    write_json(output / 'slide_claims.json', slides)
    notes = '# Presentation speaker notes and source map\n\n'
    for i, slide in enumerate(slides, 1):
        notes += f'## {i}. {slide["title"]}\n\n{slide["notes"]}\n\nSources: {slide["source"]}\n\n'
    (output / 'speaker_notes.md').write_text(notes, encoding='utf-8')

    conclusions = f"""# Preliminary research results, 30 November 2026

**Three completed held dossiers, two bounded binding case studies, zero qualified
nominations.** This completes the bounded research deliverable, including explicit
holds, rather than the longer-term goal of a validated safer field bioherbicide.

## Biological membership and measured response

The historical K1998 stratum has 5 natural active, 14 natural activity-unknown,
0 natural tested-low and 58 selected commercial-herbicide comparator structures.
The 19 historical adopted occurrence labels and activity policies are unchanged.
The comparator cohort is purposive and has no matched assay in the primary task.
Manufacturing origin and commercial use remain independent from natural occurrence.

The separate Angelini task retains 6 observations and 3 full structures from one
study and one joint study-chemistry group. At nominal 250 mg/L for 15 days, the
weed/crop inhibition values are thymol 89.0/-6.4%, carvacrol 100.0/40.5%, and
1,8-cineole -33.3/4.3%. These signed ratios use species-matched Tween controls
and normal-seedling germination. Five dishes of 50 seeds and native SE are
reported, but joint ratio uncertainty is unavailable. The descriptive >=40%
weed and <=20% crop bands identify thymol as a response follow-up. Carvacrol is
a crop-injury comparator. Cineole supplies a tested weak germination example,
without establishing universal inactivity or excluding growth/timing effects.

The new, separate AI occurrence ledger links Table 1 GC/GC-MS named-component
evidence to these achiral full structures: thymol in thyme, carvacrol in savory,
and 1,8-cineole in rosemary B. Oil composition is separate from assay material
manufacture and purity. Source-backed AI experimental records do not become new
human-adopted labels. See occurrence_evidence.csv and review_resource.json.

Six bounded plant source leads were screened. Angelini and De Martino received
direct primary-source inspection. De Martino uses radish/garden cress, 120 h,
radicle protrusion and acetone vehicle, and cannot enlarge the frozen task. The
rice-phenolic mM/ppm conflict remains held. No new matched study was admitted.
source_search.csv preserves every lead, locator and exclusion. This does not
claim an exhaustive literature search. Five-fold joint model support still fails.

## Properties and toxicity

Descriptors retain raw exact-form values and group min/median/max/missingness.
Median MW is {active_mw:.3f} g/mol for 5 natural active structures versus
{commercial_mw:.3f} g/mol for 58 commercial comparators, a descriptive difference
of {commercial_mw-active_mw:.3f} g/mol. This selected-cohort difference supports
neither a causal feature claim nor a general biological classifier.

Rat acute oral provider records are the first mammalian axis. Historical exact
support is only 1/5 natural active structures versus 26/58 commercial comparators.
Censored-only support is 1 and 10, respectively. The latter comparator exact-bin
counts are 9 low, 9 medium and 8 high. Denominators and unrepresented groups remain
visible in oral_bin_coverage.csv. Lower LD50 means greater acute lethal potency.
Historical boundaries remain <=1,080, >1,080 to 3,400, and >3,400 mg/kg. Bounds
never become exact values or enter an exact median. These provider summaries do
not establish original-study comparability or a population toxicity difference.

Thymol's 980 and carvacrol's 810 mg/kg ICE cells remain provider-reported measured
values with original tested-form, purity, window and lineage unresolved. Jenner
1964 (DOI 10.1016/S0015-6264(64)80192-9; EPA HERO 672951) is a precise original
report access lead, not an adjudicated linkage. HTTP 200 redirect pages were not
mistaken for recovered reports. Cineole oral evidence remains absent in the
consumed release, not absent from the world's literature.

The concerning dual-high model case GFBDYLUWSMRLAC-UHFFFAOYSA-O retains its
245 mg/kg provider value. PubChem CID 3071420 confirms the supplied dication key,
but does not resolve tested salt/counterions, vehicle, sex or original experiment.
The five-member error-directed oral review queue remains a data-quality queue.
No benchmark target was changed and no source mirror became an independent study.

The reopened Yammine primary aquatic paper (10.1016/j.foodcont.2022.109317,
sections 2.9/3.7, Figure 7) reports free-carvacrol/thymol D. magna 48 h
immobilization EC50 of 19.81/19.18 mg/L on a nominal 4.8-78 mg/L dose series.
It specifies four wells of five neonates per dose. The specific aquatic replication
statement differs from the general triplicate statement. Exact fitted confidence
limits and measured exposure are unrecovered. Nanoencapsulated arms stay separate.
Carvacrol's regulatory 8.99 mg/L verified-nominal summary and chronic 0.843 mg/L
reproduction EC10 remain separate records. Algae and earthworm liabilities are
contextual, and the fish-taxon conflict stays held. No combined safety score exists.

## Model interpretation

No new models were trained. Common-case oral chemical-holdout MAE is 0.6494 for
the stored median, 0.6336 for the descriptor forest and 0.5960 log10(mg/kg) for
Morgan ridge. The conditional Morgan-minus-forest interval crosses zero
(-0.0606 to +0.0132). Two folds each consist of one large joint chemical group.
Dedicated cohort classifiers retain positive-class F1/recall/precision for the
provenance_comparator_target. These selected-cohort results are distinct from
classes derived by binning oral regression estimates and from biological activity.

Derived oral-bin macro-F1 is 0.345 forest, 0.431 Morgan and 0.385 strict agreement
on scored cases. Forest/Morgan call 5/116 actual low cases high. Strict agreement
scores 56.0% of 4,234 cases and has 56.9% all-case low recall, with 763 actual low
cases unscored. Its full 23-form high pool still includes one actual low case.
The fixed top-12 result is retrospective and cannot qualify agreement. The
5,935 verified native source cells and eight provider labels do not establish
original independent studies. Study transfer, calibration and applicability gates
remain unsupported. Shared data/models are not independent safety votes.

logistic_coefficients.csv contains {len(weights)} training-standardized fold/feature
weights for the formula_raw logistic profile. Positive coefficients associate a
formula feature with selected commercial comparator membership, conditional on
the other fitted features. logistic_weight_summary.csv retains mean/min/max across
folds as descriptive stability. Hashed fingerprint bits in other profiles can
collide and features correlate. forest_oob_importance.csv retains repeated
permutation F1 drops and SD. Repeat SD describes stability, not a p-value or
feature-level significance. The top ten are available separately with that scope.

## Known binding case studies

Tentoxin/TTX in 1KMH has the exact parent key, spinach alpha/beta ATPase constructs
(507/498 residues; P06450/P00825) and an author-interpreted interface near beta
Asp83 and alpha hydrophobic residues. Resolution is 3.4 Å, released experimental
data flag N. The 0.05 mM preparation concentration supplies no Kd/Ki. Density,
residue-to-sequence mapping and independent original occurrence remain open.

Cornexistin/8CI0 binds diacid UP0 (C16H22O7), distinct from parent C16H20O6.
The source proposes anhydride hydrolysis and active-site-entry blockade between
maize transketolase monomers. A connectivity-only opening check leaves stereo
provenance unresolved. The 688-residue construct maps to Q7SIC9 and its host is
E. coli. Resolution is 1.902 Å. 8EL is a thiamine-related cofactor. Functional
IC50 50 +/-5 micromolar refers to added parent, with uncertainty definition,
complete assay conditions and solution species unresolved. Affinity stays null.

binding_case_studies.json, interactions.csv, protein_entities.csv, the three
FASTA sequences and 15 paper-numbered contact descriptions retain exact forms,
citations and limits. No automated distance, weed ortholog or selectivity claim
was added. These are completed bounded case studies with explicit remaining gaps.

## Decisions and next evidence

All three dossiers remain held. Crop injury, required hazard concerns and unknowns
cannot compensate for each other through a score. Each card lists measured plant
response/context/uncertainty, occurrence, oral/aquatic records and other liabilities,
linked model versions and the exact source/experiment still required.
next_experiments.md proposes a diverse small assay set with active, weak and
hazard-positive controls, a matched dose series, independent dishes/runs and
exposure verification. It is not a funded, powered or approved laboratory study.

## Reproduction and scope

The manifest hashes every consumed file and output and records frozen/current
historical code/lock drift. Historical fitted diagnostics are quoted, not refitted.
No unavailable 419-row historical plant expansion or sibling catalog was rebuilt.
The input/source map and README give exact offline commands and lawful access
routes. Real inputs remain local and ignored. Primary papers and credentials are
excluded from the handoff. The HTML presentation, ten-slide PDF and speaker notes
cover both original research tracks and binding. A local isolated package-copy
verification tests the handoff without overwriting the source checkout.
"""
    (output / 'results_summary.md').write_text(conclusions, encoding='utf-8')
    index = [{'path': path, 'sha256': value, 'access': 'local frozen input; restore exact bytes',
              'redistributed': False} for path, value in sorted(inputs.hashes.items())]
    write_csv(output / 'input_source_index.csv', index)
    readme = f"""# Research-week local package

Open presentation.html or presentation.pdf. Read results_summary.md and
speaker_notes.md for sources and interpretation. All tables are UTF-8 CSV/JSON.
No candidate is nominated, no new model was trained and no human labels changed.

## Inspect or verify on any machine

Python 3.12+ standard library suffices to inspect CSV/JSON and verify every product:

```bash
python3 verify_package.py .
```

No network, RDKit, model environment or credentials are needed for inspection.
The PDF is a rendering of the editable local HTML/CSS and tables. This is a
ten-slide research presentation, not a PowerPoint file. Render provenance is in
render_receipt.json when present. Figures derive from the named CSVs; original
papers are not embedded.

workflow/ contains the exact integration, presentation, rendering and structure
helper sources plus the analysis dependency declarations/lock used for this
delivery. The scientific lock retains its repository-relative ../pipeline source
dependency, so use these through the repository layout rather than treating that
directory as a standalone installed Python package.

## Rebuild evidence integration from the repository root

```bash
uv sync --project analysis --locked
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/goal_week.py \\
  --output analysis/outputs/goal-week-2026-11-30-reproduction
UV_CACHE_DIR=analysis/.uv-cache uv run --project analysis --locked --offline python analysis/goal_week.py \\
  --output analysis/outputs/goal-week-2026-11-30-reproduction --verify
```

Setup may download the locked dependencies. Integration uses the existing
analysis environment (RDKit, NumPy, Altair/vl-convert and maintained structure
helpers), performs no retrieval or fitting, requires a fresh output directory,
and rejects changed scientific inputs/products. Source acquisition is separate.
The exact input map is input_source_index.csv and manifest.json inputs. Use
--input-root RESTORED_REPOSITORY_ROOT to rebase historical absolute source paths.
Restore the ignored frozen releases and snapshots at the listed relative paths
with matching hashes. A clone alone cannot reproduce real-data integration.

The bounded AI review is analysis/resources/goal_week_review_v1.json and its
snapshot hashes are mandatory. Read source_search.csv and source_review.csv
for DOI/record/cell locators, access failures and legitimate library/request
routes. Jenner's original compound rows remain missing. The saved DOI/EPA HTTP
200 redirects are access records, not recovered reports. No messages were sent.

Historical fitted metrics are reused exactly from these verified releases:
{chr(10).join('- '+k+': '+v for k,v in BUNDLES.items())}

The builder verifies each selected bundle's declared products and upstream files,
allowing only explicitly reported historical code/lock drift. It does not replay
old model training or certify every upstream release recursively. Locks and code
hashes record the current build. Preserve historical fitted outputs unchanged.

## Render and seal the presentation

```bash
/opt/anaconda3/bin/python analysis/render_goal_week.py \\
  --package analysis/outputs/goal-week-2026-11-30-reproduction
python3 analysis/outputs/goal-week-2026-11-30-reproduction/verify_package.py \\
  analysis/outputs/goal-week-2026-11-30-reproduction
```

Rendering alone uses the separately available local Python Playwright/Chromium
and PyMuPDF environment, recorded with exact versions in render_receipt.json.
That executable is the tested host path, not a clean-clone prerequisite. On another
host pass its Python executable with those packages and --browser-executable
pointing to a compatible Chromium. No renderer dependency was added to either
scientific lock. PDF bytes may differ with font/browser versions. Scientific
tables should be byte-identical with the same inputs/code/locked environment.
The renderer checks all slide content geometry, makes a ten-page PDF and page
previews, and updates product hashes only after successful rendering. Visually
inspect previews before distributing a rebuilt version.

## Provenance and distribution

Local input root at build: {ROOT}

The package carries derived tables, source metadata/hashes, figures and prose.
It excludes copyrighted primary papers, raw workbooks, private notes and secrets.
Use citations and library/publisher/provider routes to recover missing originals.
Local derived input/output reproduction is documented; source distribution rights
are not assumed. No public upload, push, off-device backup or author contact occurs.
"""
    (output / 'README.md').write_text(readme, encoding='utf-8')
    verifier = '''"""Verify all declared package products without scientific dependencies."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
manifest = json.loads((root / 'manifest.json').read_text())
for name, expected in manifest['products'].items():
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Unsafe package path: ' + name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Product mismatch: ' + name)
print(json.dumps({'verified_products': len(manifest['products']), 'nominations': manifest['nominations']}))
'''
    (output / 'verify_package.py').write_text(verifier, encoding='utf-8')
