"""Assemble the bounded research week from immutable, separately scoped evidence.

No retrieval, label adoption, training or candidate advancement occurs here.
The companion review resource records AI source review separately from adopted labels.
"""

import argparse
import csv
import hashlib
import json
import math
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import altair as alt
import numpy as np

from structure import structure_features

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = {
    'historical': 'analysis/outputs/human-reviewed-progress-2026-11-11-verified',
    'cohort_models': 'analysis/outputs/reviewed-cohort-models-2026-11-11-final',
    'historical_oral': 'analysis/outputs/weekly-toxicity-2026-11-10',
    'panel': 'experiments/screening-panel-2026-11-27/panel-v2',
    'cards': 'experiments/screening-panel-2026-11-28/cards-oral-v1',
    'oral_models': 'experiments/screening-panel-2026-11-28/oral-fingerprint-v2',
    'agreement': 'experiments/screening-panel-2026-11-28/oral-agreement-v2',
    'lineage': 'experiments/screening-panel-2026-11-28/oral-lineage-v2',
    'binding': 'analysis/outputs/binding-structural-pilot-2026-11-12-final',
    'contacts': 'experiments/binding-pilot-2026-11-12/curation-v1',
    'forms': 'experiments/binding-pilot-2026-11-12/figures-v1',
}
FEATURES = ('mw', 'logp', 'tpsa', 'hbd', 'hba', 'rotatable_bonds', 'halogen_present')
HISTORICAL_GROUPS = ('natural_active_K1998', 'natural_activity_unknown',
                     'natural_tested_low_response_K1998', 'selected_herbicide_comparator')
PRIMARY_GROUPS = ('measured_active', 'tested_low_response', 'intermediate', 'unknown')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path):
    with Path(path).open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, fields=None):
    fields = fields or list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def relative_path(value, root=ROOT):
    """Rebase historical absolute paths without accepting arbitrary external files."""
    path = Path(value)
    if path.is_absolute():
        try:
            path = path.relative_to(root)
        except ValueError:
            marker = '/agrochem-toxicity/'
            if marker not in str(path):
                raise ValueError(f'Unmapped external input: {value}') from None
            path = Path(str(path).split(marker, 1)[1])
    if '..' in path.parts or path.is_absolute():
        raise ValueError(f'Unsafe input path: {value}')
    return path


class Inputs:
    """Verify consumed bytes and record legacy code drift without rewriting releases."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.hashes = {}
        self.drift = []
        self.bundle_audit = []

    def path(self, value, expected=None):
        rel = relative_path(value, self.root)
        path = self.root / rel
        actual = digest(path)
        if expected is not None and actual != expected:
            raise ValueError(f'Scientific input/product hash mismatch: {rel}')
        if str(rel) in self.hashes and self.hashes[str(rel)] != actual:
            raise ValueError(f'Input changed during build: {rel}')
        self.hashes[str(rel)] = actual
        return path

    def bundle(self, label, value):
        folder = self.root / value
        manifest = json.loads(self.path(folder / 'manifest.json').read_text())
        products = manifest.get('products', manifest.get('output_hashes', {}))
        if not products:
            raise ValueError(f'Bundle has no declared products: {label}')
        for name, expected in products.items():
            self.path(folder / name if not Path(name).is_absolute() else name, expected)
        checked = 0
        for section in ('inputs', 'input_hashes', 'code_hashes', 'lock_hashes'):
            for name, expected in manifest.get(section, {}).items():
                rel = relative_path(name, self.root)
                path = self.path(rel)
                actual = digest(path)
                if actual != expected:
                    if path.suffix not in ('.py', '.lock', '.toml'):
                        raise ValueError(f'Frozen source changed: {rel}')
                    self.drift.append({'bundle': label, 'path': str(rel),
                                       'frozen_sha256': expected, 'current_sha256': actual,
                                       'interpretation': 'historical diagnostic reused, not refitted'})
                checked += 1
        self.bundle_audit.append({'bundle': label, 'path': value, 'products_verified': len(products),
                                  'upstream_files_checked': checked})
        return folder, manifest

    def recheck(self):
        for rel, expected in self.hashes.items():
            if digest(self.root / rel) != expected:
                raise ValueError(f'Input changed before completion: {rel}')


def response_group(value):
    """Use declared descriptive bands, retaining stimulation as tested low response."""
    if value in (None, '') or not math.isfinite(float(value)):
        return 'unknown'
    return ('measured_active' if float(value) >= 40 else
            'tested_low_response' if float(value) <= 20 else 'intermediate')


def membership(historical, contrasts, observations, occurrence):
    rows = []
    for row in historical:
        rows.append({
            'stratum': 'historical_K1998_and_purposive_comparators',
            'full_key': row['structure_inchikey'], 'compound_id': row['compound_id'],
            'name': row['query'], 'canonical_structure': row['canonical_structure'],
            'group': row['group'], 'natural_occurrence': row['natural_origin'],
            'occurrence_source': row['origin_reference'],
            'manufacturing_origin': 'unknown',
            'commercial_herbicide_use': ('selected_commercial_comparator' if
                                        row['group'] == 'selected_herbicide_comparator' else 'unknown'),
            'activity_policy': row['activity_policy'],
            'context': 'historical policy only; comparators have no matched plant assay',
            'identity_review': 'inherited_exact_structure',
            'review_status': ('historical_human_adopted' if row['natural_origin'] == 'natural'
                              else 'historical_purposive_selection'),
            'exclusions_unknowns': 'manufacture unresolved; no global activity label',
        })
    occ = {r['full_key']: r for r in occurrence}
    for row in contrasts:
        if row['status'] != 'matched_descriptive':
            continue
        source = next(o for o in observations if o['full_key'] == row['full_key'])
        origin = occ.get(row['full_key'])
        rows.append({
            'stratum': 'Angelini_barnyardgrass_radish_250mgL_15d',
            'full_key': row['full_key'], 'compound_id': '', 'name': source['native_substance'],
            'canonical_structure': source['canonical_structure'],
            'group': response_group(row['weed_mean_inhibition_pp']),
            'natural_occurrence': origin['status'] if origin else 'unknown',
            'occurrence_source': origin['doi'] + ' ' + origin['locator'] if origin else '',
            'manufacturing_origin': 'unknown', 'commercial_herbicide_use': 'unknown',
            'activity_policy': 'screening_barnyardgrass_radish_v1 descriptive bands',
            'context': 'normal seedling germination; barnyardgrass/radish; nominal 250 mg/L; '
                       '15 d; Tween 20 100 mg/L; matched species vehicle controls',
            'weed_inhibition_pp': row['weed_mean_inhibition_pp'],
            'crop_inhibition_pp': row['crop_mean_inhibition_pp'],
            'identity_review': source['identity_status'],
            'review_status': 'AI_experimental_separate_from_human_adoption',
            'exclusions_unknowns': 'one study/joint group; no general inactivity or field selectivity',
        })
    if len({(r['stratum'], r['full_key']) for r in rows}) != len(rows):
        raise ValueError('Duplicate exact form within a stratum')
    return rows


def descriptors(members):
    raw = []
    for row in members:
        features = structure_features(row['canonical_structure'])
        if features['structure_inchikey'] != row['full_key']:
            raise ValueError(f'Full-key descriptor identity mismatch: {row["name"]}')
        raw.append({**{k: row[k] for k in ('stratum', 'group', 'full_key', 'name')},
                    **{k: features[k] for k in FEATURES if k != 'halogen_present'},
                    'halogen_present': int(any(features.get('formula_' + e + '_count', 0)
                                              for e in ('F', 'Cl', 'Br', 'I')))})
    summary = []
    for stratum in sorted({r['stratum'] for r in members}):
        groups = HISTORICAL_GROUPS if stratum.startswith('historical') else PRIMARY_GROUPS
        for group in groups:
            selected = [r for r in raw if r['stratum'] == stratum and r['group'] == group]
            for feature in FEATURES:
                values = [r[feature] for r in selected if r[feature] is not None]
                summary.append({'stratum': stratum, 'group': group, 'feature': feature,
                                'group_n': len(selected), 'observed_n': len(values),
                                'missing_n': len(selected) - len(values),
                                'median': float(np.median(values)) if values else '',
                                'min': min(values) if values else '',
                                'max': max(values) if values else '',
                                'interpretation': 'descriptive; no significance/causal inference'})
    return raw, summary


def toxicity_rows(cards, historical, members):
    by_id = {r['compound_id']: r for r in members if r['compound_id']}
    rows = []
    for row in historical:
        member = by_id.get(row['compound_id'])
        if member is None or row['status'] not in ('exact', 'censored'):
            continue
        context = json.loads(row['context_json'])
        rows.append({
            'stratum': member['stratum'], 'full_key': member['full_key'], 'name': member['name'],
            'group': member['group'], 'endpoint': 'rat_acute_oral_ld50',
            'evidence_class': 'provider_reported_measured', 'value': row['value_mg_kg'],
            'qualifier': row['qualifier'], 'unit': 'mg/kg', 'organism': row['species'],
            'route': row['route'], 'time': 'unknown', 'basis': 'provider dose per body weight',
            'test_form': 'provider representation; material purity/form unresolved',
            'sex': context.get('sex', ''), 'source': row['reference'], 'source_url': row['source_url'],
            'source_record': row['annotation_id'], 'native_source_hash_or_id': row['source_hash'],
            'source_snapshot_sha256': '',
            'duplicate_state': 'historical exact duplicates removed; cross-reference overlap unresolved',
            'review_status': 'historical provider synthesis; original study review unresolved',
            'native_context_json': row['context_json'],
        })
    for card in cards:
        for record in card['all_linked_hazard_records']:
            oral = record.get('endpoint_id') == 'rat_acute_oral_ld50'
            rows.append({
                'stratum': 'Angelini_barnyardgrass_radish_250mgL_15d',
                'full_key': card['full_key'], 'name': card['compound_names'][0],
                'group': response_group(card['plant_contrasts'][0]['weed_mean_inhibition_pp']),
                'endpoint': 'rat_acute_oral_ld50' if oral else
                            f'{record["organism"]}_{record["hours"]}h_{record["endpoint"]}_{record["statistic"]}',
                'evidence_class': 'provider_reported_measured' if oral else record['evidence'],
                'value': record['value'], 'qualifier': record.get('qualifier', '='),
                'unit': record['unit'], 'organism': record['organism'],
                'route': 'oral' if oral else 'aquatic/soil as recorded',
                'time': record.get('observation_window', record.get('hours', 'unknown')),
                'basis': record.get('basis', 'body weight; source material unresolved'),
                'test_form': 'single chemical; original material review required' if oral else
                             'free compound; retain regulatory summary separately',
                'sex': record.get('sex', ''),
                'source': record.get('provider_reference', record.get('publication')),
                'source_url': record.get('source_url', 'https://doi.org/' + record.get('publication', '')),
                'source_record': record.get('source_record_id', record.get('locator')),
                'native_source_hash_or_id': '', 'source_snapshot_sha256': record['snapshot_sha256'],
                'duplicate_state': 'unresolved_original_study_overlap',
                'review_status': record['disposition'],
                'native_context_json': json.dumps(record, sort_keys=True),
            })
    return rows


def toxicity_coverage(members, evidence):
    rows, values = [], []
    for stratum in sorted({m['stratum'] for m in members}):
        groups = HISTORICAL_GROUPS if stratum.startswith('historical') else PRIMARY_GROUPS
        for group in groups:
            compounds = [m for m in members if m['stratum'] == stratum and m['group'] == group]
            exact_keys, bound_keys = set(), set()
            counts = Counter()
            for compound in compounds:
                linked = [r for r in evidence if r['stratum'] == stratum and
                          r['full_key'] == compound['full_key'] and
                          r['endpoint'] == 'rat_acute_oral_ld50']
                exact = [float(r['value']) for r in linked if r['qualifier'] in ('=', '')]
                bound = [r for r in linked if r['qualifier'] not in ('=', '')]
                if exact:
                    exact_keys.add(compound['full_key'])
                    median = float(np.median(exact))
                    band = 'low' if median <= 1080 else 'medium' if median <= 3400 else 'high'
                    counts[band] += 1
                    values.append({'stratum': stratum, 'group': group,
                                   'full_key': compound['full_key'], 'name': compound['name'],
                                   'exact_records': len(exact), 'censored_records': len(bound),
                                   'provider_min_mg_kg': min(exact), 'provider_max_mg_kg': max(exact),
                                   'provider_median_mg_kg': median, 'historical_bin': band,
                                   'pooling_status': 'descriptive provider summary; not comparable-study potency'})
                if bound:
                    bound_keys.add(compound['full_key'])
            for band in ('low', 'medium', 'high'):
                rows.append({'stratum': stratum, 'group': group, 'bin': band,
                             'group_compounds': len(compounds), 'exact_compounds': len(exact_keys),
                             'censored_only_compounds': len(bound_keys - exact_keys),
                             'no_oral_evidence': len(compounds) - len(exact_keys | bound_keys),
                             'bin_compounds': counts[band],
                             'proportion_of_exact': counts[band] / len(exact_keys) if exact_keys else '',
                             'cutoffs_mg_kg': 'low<=1080; medium<=3400; high>3400',
                             'qualified_comparable_primary_studies': 0,
                             'interpretation': 'historical/provider descriptive bins only'})
    return rows, values


def chart(path, data, x, y, title, subtitle, *, x_title=None, y_title=None):
    labels = {'natural_active_K1998': 'Natural active (K1998)',
              'natural_activity_unknown': 'Natural activity unknown',
              'selected_herbicide_comparator': 'Commercial comparator',
              'measured_active': 'Measured active', 'tested_low_response': 'Tested low response'}
    data = [{**r, 'group': labels.get(r['group'], r['group'])} for r in data]
    plot = (alt.Chart(alt.Data(values=data)).mark_point(filled=True, size=65, opacity=.7)
            .encode(x=alt.X(x, title=x_title), y=alt.Y(y, title=y_title), color=alt.Color('group:N'),
                    tooltip=[alt.Tooltip(k + (':Q' if k == 'value' else ':N'))
                             for k in data[0] if k in ('name', 'group', 'value')])
            .properties(width=900, height=235, title=alt.Title(title, subtitle=subtitle, fontSize=19))
            .configure_axis(labelFontSize=16, titleFontSize=18)
            .configure_legend(labelFontSize=16, title=None, orient='top', labelLimit=300))
    plot.save(path)


def run(output, *, input_root=ROOT, review=None):
    output = Path(output).resolve()
    if output.exists():
        raise ValueError('Use a fresh output directory')
    inputs = Inputs(input_root)
    review_path = review or 'analysis/resources/goal_week_review_v1.json'
    resource = json.loads(inputs.path(review_path).read_text())
    for path, expected in resource['source_sha256'].items():
        inputs.path(path, expected)
    for path, expected in resource['frozen_manifest_sha256'].items():
        inputs.path(path, expected)
    bundles = {name: inputs.bundle(name, path) for name, path in BUNDLES.items()}
    for rel in ('analysis/goal_week.py', 'analysis/goal_week_presentation.py', 'analysis/render_goal_week.py',
                'analysis/structure.py', 'analysis/formula.py', 'analysis/uv.lock',
                'analysis/pyproject.toml', 'pipeline/uv.lock', 'pipeline/pyproject.toml'):
        inputs.path(rel)
    panel = bundles['panel'][0]
    historical = bundles['historical'][0]
    observations = read_csv(panel / 'observation_audit.csv')
    contrasts = read_csv(panel / 'contrasts.csv')
    cards = json.loads((bundles['cards'][0] / 'candidate_cards.json').read_text())
    members = membership(read_csv(historical / 'group_membership.csv'), contrasts,
                         observations, resource['occurrence'])
    raw, summary = descriptors(members)
    historical_tox = read_csv(bundles['historical_oral'][0] / 'evidence.csv')
    tox = toxicity_rows(cards, historical_tox, members)
    coverage, oral_values = toxicity_coverage(members, tox)
    output.mkdir(parents=True)
    copies = {
        'plant_measurements.csv': panel / 'observation_audit.csv',
        'plant_contrasts.csv': panel / 'contrasts.csv',
        'task_support.csv': panel / 'support.csv',
        'support_summary.json': panel / 'support_summary.json',
        'split_audit.json': panel / 'split_audit.json',
        'protocol.json': panel / 'protocol.json',
        'historical_group_counts.csv': historical / 'group_counts.csv',
        'historical_ld50_bins.csv': historical / 'ld50_group_bins.csv',
        'historical_ld50_compounds.csv': historical / 'ld50_reclassified_compounds.csv',
        'historical_descriptor_summary.csv': historical / 'descriptor_summary.csv',
        'cohort_model_metrics.csv': historical / 'model_metrics.csv',
        'logistic_coefficients.csv': bundles['cohort_models'][0] / 'coefficients.csv',
        'forest_oob_importance.csv': bundles['cohort_models'][0] / 'oob_importance.csv',
        'oral_model_metrics.csv': bundles['oral_models'][0] / 'metrics.csv',
        'oral_model_fold_metrics.csv': bundles['oral_models'][0] / 'fold_metrics.csv',
        'oral_model_weights.csv': bundles['oral_models'][0] / 'weights.csv',
        'oral_model_intervals.csv': bundles['oral_models'][0] / 'paired_intervals.csv',
        'oral_agreement_classification.csv': bundles['agreement'][0] / 'classification.csv',
        'oral_agreement_budget.csv': bundles['agreement'][0] / 'budget_review.csv',
        'oral_lineage_summary.json': bundles['lineage'][0] / 'summary.json',
        'oral_source_review.csv': bundles['lineage'][0] / 'source_review.csv',
        'interactions.csv': bundles['binding'][0] / 'interactions.csv',
        'protein_entities.csv': bundles['binding'][0] / 'protein_entities.csv',
        'protein_sequences.fasta': bundles['binding'][0] / 'protein_sequences.fasta',
        'author_reported_contacts.csv': bundles['contacts'][0] / 'author_reported_contacts.csv',
        'binding_reported_quantities.csv': bundles['contacts'][0] / 'reported_quantities.csv',
        'binding_forms.svg': bundles['forms'][0] / 'bound_forms.svg',
    }
    for name, path in copies.items():
        shutil.copyfile(inputs.path(path), output / name)
    (output / 'workflow').mkdir()
    for name in ('goal_week.py', 'goal_week_presentation.py', 'render_goal_week.py',
                 'structure.py', 'formula.py', 'pyproject.toml', 'uv.lock'):
        shutil.copyfile(inputs.path('analysis/' + name), output / 'workflow' / name)
    write_csv(output / 'group_membership.csv', members)
    write_csv(output / 'descriptor_raw.csv', raw)
    write_csv(output / 'descriptor_summary.csv', summary)
    write_csv(output / 'toxicity_evidence.csv', tox)
    selected_ids = {r['compound_id'] for r in members if r['compound_id']}
    audit_counts = Counter((r['status'], r['reasons'], r['compound_id'] in selected_ids)
                           for r in historical_tox)
    write_csv(output / 'toxicity_source_support.csv', [
        {'source': BUNDLES['historical_oral'] + '/evidence.csv', 'status': status,
         'reasons': reasons, 'in_week_membership': selected, 'records': count,
         'source_observation_denominator': len(historical_tox)}
        for (status, reasons, selected), count in sorted(audit_counts.items())])
    write_csv(output / 'oral_bin_coverage.csv', coverage)
    write_csv(output / 'oral_compound_values.csv', oral_values)
    write_csv(output / 'occurrence_evidence.csv', resource['occurrence'])
    write_csv(output / 'source_search.csv', resource['plant_search'])
    write_csv(output / 'source_review.csv', resource['source_reviews'])
    write_json(output / 'review_resource.json', resource)
    occurrence = {r['full_key']: r for r in resource['occurrence']}
    for card in cards:
        card['occurrence'] = {'status': occurrence[card['full_key']]['status'],
                              'primary_exact_form_sources': [occurrence[card['full_key']]],
                              'human_adopted': False}
        card['required_followup'] = [r for r in card['required_followup'] if
                                     r != 'primary-source natural occurrence for exact tested form']
        card['required_followup'].append('independent adjudication of the new AI occurrence ledger')
        card['source_reviews'] = resource['source_reviews']
        card['linked_model_versions'] = {k: BUNDLES[k] for k in ('oral_models', 'agreement', 'lineage')}
        card['model_link_limit'] = 'Context diagnostics only; no candidate predictions or independent votes'
        card['plant_uncertainty'] = 'Five source dishes per treatment, 50 seeds each. Native SE retained '
        card['plant_uncertainty'] += 'in plant_measurements.csv. Ratio-of-means contrast has no paired CI '
        card['plant_uncertainty'] += 'because treatment/control covariance and raw dishes are unavailable.'
    write_json(output / 'candidate_cards.json', cards)
    decisions = [{'name': c['compound_names'][0], 'full_key': c['full_key'], 'decision': 'held',
                  'role': ';'.join(c['review_roles']), 'occurrence': c['occurrence']['status'],
                  'oral_status': c['hazard_axes'][0]['status'],
                  'aquatic_status': c['hazard_axes'][1]['status'],
                  'remaining_requirements': '; '.join(c['required_followup'])} for c in cards]
    write_csv(output / 'review_decisions.csv', decisions)
    feasibility = []
    for stratum in sorted({m['stratum'] for m in members}):
        groups = HISTORICAL_GROUPS if stratum.startswith('historical') else PRIMARY_GROUPS
        for group in groups:
            n = sum(m['stratum'] == stratum and m['group'] == group for m in members)
            feasibility.append({'stratum': stratum, 'group': group, 'structures': n,
                                'matched_studies': '' if stratum.startswith('historical') else int(n > 0),
                                'joint_groups': '' if stratum.startswith('historical') else int(n > 0),
                                'model_eligible': False,
                                'reason': 'separate historical policies/purposive selection' if
                                stratum.startswith('historical') else 'only one joint study-chemistry group'})
    write_csv(output / 'group_feasibility.csv', feasibility)
    figure_points = [{'name': m['name'], 'group': m['group'],
                      'weed': float(m['weed_inhibition_pp']), 'crop': float(m['crop_inhibition_pp'])}
                     for m in members if 'weed_inhibition_pp' in m]
    chart(output / 'plant_response.svg', figure_points, 'weed:Q', 'crop:Q',
          'Matched normal-seedling inhibition (%)',
          ['Angelini 2003 Tables 5/6; nominal 250 mg/L, 15 d, Tween control',
           'Signed ratios of means; no joint CI; one study; negative values retain stimulation'],
          x_title='Barnyardgrass inhibition (%)', y_title='Radish inhibition (%)')
    points = [{'name': r['name'], 'group': r['group'], 'value': r['mw'], 'logp': r['logp']}
              for r in raw if r['stratum'].startswith('historical')]
    chart(output / 'descriptor_points.svg', points, 'value:Q', 'logp:Q',
          'Molecular weight and calculated logP',
          ['Recomputed from exact forms in historical reviewed-progress release',
           'Purposive comparator cohort; no biological classification or significance test'],
          x_title='Molecular weight (g/mol)', y_title='Calculated logP')
    points = [{'name': r['name'], 'group': r['group'],
               'value': r['provider_median_mg_kg']} for r in oral_values
              if r['stratum'].startswith('historical')]
    chart(output / 'oral_values.svg', points, 'value:Q', 'group:N',
          'Rat acute oral provider summaries (mg/kg)',
          ['Source: historical weekly-toxicity/reviewed-progress releases',
           'Exact-only compound medians; bounds excluded; original-study overlap unresolved'],
          x_title='Provider compound median LD50 (mg/kg)', y_title='Historical group')
    group_data = [r for r in feasibility if r['stratum'].startswith('historical')]
    (alt.Chart(alt.Data(values=group_data)).mark_bar().encode(
        y=alt.Y('group:N', title='Historical group', axis=alt.Axis(labelLimit=350)),
        x=alt.X('structures:Q', title='Exact structures')).properties(
            width=600, height=180, title=alt.Title('Group support, including empty tested-low group',
                subtitle='Source: historical_group_counts.csv; frozen reviewed-progress release'))
     .save(output / 'group_counts.svg'))
    bin_data = [r for r in coverage if r['stratum'].startswith('historical')]
    (alt.Chart(alt.Data(values=bin_data)).mark_bar().encode(
        y=alt.Y('group:N', axis=alt.Axis(labelLimit=350)),
        x=alt.X('bin_compounds:Q', title='Exact provider-summary compounds'),
        color=alt.Color('bin:N'), tooltip=['group:N', 'bin:N', 'bin_compounds:Q',
                                        'group_compounds:Q', 'exact_compounds:Q',
                                        'censored_only_compounds:Q', 'no_oral_evidence:Q']).properties(
            width=600, height=180, title=alt.Title('Oral bins and evidence denominators',
                subtitle=['Source: oral_bin_coverage.csv; historical/provider summaries',
                          'Low <=1080; medium <=3400; high >3400 mg/kg. No pooled safety inference.']))
     .save(output / 'oral_bins.svg'))
    from goal_week_presentation import write_delivery
    write_delivery(output, members, summary, coverage, cards, resource, inputs)
    inputs.recheck()
    products = {str(p.relative_to(output)): digest(p) for p in sorted(output.rglob('*')) if p.is_file()}
    manifest = {
        'schema_version': 1, 'status': 'preliminary_research_package', 'nominations': 0,
        'models_fitted': 0, 'new_human_adoptions': 0,
        'code_commit': subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
        'python': sys.version.split()[0], 'input_root': '.', 'inputs': inputs.hashes,
        'bundle_audit': inputs.bundle_audit, 'historical_code_drift': inputs.drift,
        'products': products,
        'counts': {'membership_rows_across_separate_strata': len(members),
                   'matched_observations': 6, 'matched_compounds': len(cards),
                   'matched_studies': 1, 'matched_joint_groups': 1,
                   'binding_interactions': len(read_csv(output / 'interactions.csv')),
                   'occurrence_AI_reviews': len(occurrence)},
        'limits': 'Source-specific/provider descriptive comparison. No independent study validation, '
                  'pooled safety claim, field recommendation, affinity prediction or candidate advancement.',
        'source_distribution': 'No primary papers, raw provider workbooks, credentials or private notes embedded. '
                               'Source hashes, citations and lawful access instructions supplied.',
    }
    write_json(output / 'manifest.json', manifest)
    return manifest


def verify(output):
    """Inspection verification is standard-library-only and portable with the package."""
    output = Path(output)
    manifest = json.loads((output / 'manifest.json').read_text())
    for rel, expected in manifest['products'].items():
        path = (output / rel).resolve()
        if Path(rel).is_absolute() or not path.is_relative_to(output.resolve()):
            raise ValueError(f'Unsafe delivery product path: {rel}')
        if digest(path) != expected:
            raise ValueError(f'Delivery product changed: {rel}')
    return {'verified_products': len(manifest['products']), 'status': manifest['status']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--input-root', type=Path, default=ROOT)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    result = verify(args.output) if args.verify else run(args.output, input_root=args.input_root,
                                                       review=args.review)
    print(json.dumps({k: v for k, v in result.items() if k not in ('inputs', 'products')}, indent=2))


if __name__ == '__main__':
    main()
