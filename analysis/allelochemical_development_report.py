"""Synthesize matched development evidence without making qualification claims."""

import argparse
import json
from pathlib import Path

import altair as alt
import numpy as np

from allelochemical_feasibility import power_curve, prevalence_projection, required_negatives
from allelochemical_models import metrics, representatives
from allelochemical_release import dump, release, table, verify_products
from allelochemical_splits import read_targets
from allelochemical_thresholds import decision, evaluate, select
from allelochemical_validation import SEED
from data_sprint import read_csv
from structure import structure_features


def read_predictions(path):
    rows = read_csv(path)
    for row in rows:
        for field in ('probability', 'similarity', 'similarity_class_0', 'similarity_class_1', 'threshold', 'domain'):
            if field in row:
                row[field] = float(row[field]) if row[field] else None
        for field in ('actual', 'fold'):
            row[field] = int(row[field])
    return rows


def nested_rule_result(rows):
    decisions = [decision(r['probability'], r['similarity'], r['threshold'], r['domain'])
                 if r.get('threshold') is not None else 'abstain_review' for r in rows]
    result = evaluate(rows, 0, 0, decisions=decisions)
    result['threshold'] = 'inner-selected separately in each outer fold'
    result['domain'] = 'inner-selected separately in each outer fold'
    result['bound_interpretation'] = 'Correlated nested CV diagnostic, not an exact independent-sampling confidence guarantee'
    return result


def bootstrap(rows, iterations=500):
    """Conditional uncertainty of saved predictions; no retraining/selection assurance."""
    rng = np.random.default_rng(SEED)
    groups = sorted({r['global_group'] for r in rows})
    blocks = [[r for r in rows if r['global_group'] == g] for g in groups]
    samples = []
    for _ in range(iterations):
        draw = [r for i in rng.integers(0, len(groups), len(groups)) for r in blocks[i]]
        m = metrics(draw)
        risk = nested_rule_result(draw)
        samples.append({**m, 'coverage': risk['coverage'], 'observed_for': risk['observed_for'],
                        'all_case_fnr': risk['all_case_fnr']})
    result = {'iterations': iterations, 'groups': len(groups),
              'interpretation': '95% conditional protected-group bootstrap of fixed OOF predictions; '
                                'excludes retraining/selection uncertainty and unmeasured source dependence'}
    for key in ('macro_f1', 'auroc', 'brier', 'coverage', 'observed_for', 'all_case_fnr'):
        values = [s[key] for s in samples if s.get(key) is not None]
        result[key] = dict(zip(('lower', 'upper'), map(float, np.quantile(values, [.025, .975])), strict=True)) if values else None
    return result


def _plot(directory, name, rows, x, y, title, color=None, kind='line'):
    chart = alt.Chart(alt.Data(values=rows))
    chart = chart.mark_bar() if kind == 'bar' else chart.mark_circle(size=45) if kind == 'point' else chart.mark_line()
    encoded = {'x': x, 'y': y}
    if color:
        encoded['color'] = color
    chart = chart.encode(**encoded).properties(width=640, height=280,
            title=alt.Title(title, fontSize=12))
    if kind == 'bar' and color:
        chart = chart.encode(xOffset=color)
    chart.save(directory / f'{name}.svg')


def run(labels, validation, models, chemistry, sensitivity, output, additions=None, training_comparison=None):
    dirs = list(map(Path, (labels, validation, models, chemistry, sensitivity)))
    for directory in dirs:
        verify_products(directory)
    labels, validation, models, chemistry, sensitivity = dirs
    for extra in (additions, training_comparison):
        if extra is not None:
            verify_products(extra)
            dirs.append(Path(extra))
    targets = read_targets(labels / 'compound_labels.csv')
    by_key = {r['full_key']: r for r in targets}
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in targets}
    design = json.loads((validation / 'validation_design.json').read_text())
    models_summary = json.loads((models / 'development_summary.json').read_text())
    inputs = [p for directory in dirs for p in directory.rglob('*') if p.is_file()]
    final, subgroup, calibration, risk_curves, prevalence, errors = [], [], [], [], [], []
    intervals, matched, domain_points, candidate_rules = {}, [], [], []
    power_data = power_curve(1000)
    planning_negatives = min(r['negative_predictions'] for r in power_data
                            if r['true_for'] == .02 and r['qualification_probability'] >= .8)
    all_metrics, review_queue, common_policy, overlap_metrics = [], [], [], []
    ledger = read_csv(labels / 'evidence_ledger.csv')
    names = {}
    for row in ledger:
        if row.get('compound_name'):
            names.setdefault(row['full_key'], row['compound_name'])
    with release(output, inputs) as dest:
        figures = dest / 'figures'
        figures.mkdir()
        for task in ('model_1', 'model_2'):
            preds = read_predictions(models / task / 'out_of_fold.csv')
            candidate = models_summary['tasks'][task]['candidate']
            nested = [r for r in preds if r['profile'] == 'nested_selected']
            fixed = [r for r in preds if r['profile'] == candidate and r['calibration'] == 'raw']
            fixed_sigmoid = [r for r in preds if r['profile'] == candidate and r['calibration'] == 'sigmoid']
            expected = {r['full_key'] for r in targets if r[task + '_target'] is not None}
            for profile in {r['profile'] for r in preds}:
                for cal in {r['calibration'] for r in preds if r['profile'] == profile}:
                    subset = [r for r in preds if r['profile'] == profile and r['calibration'] == cal]
                    if {r['full_key'] for r in subset} != expected or len(subset) != len(expected):
                        raise ValueError('Model comparison membership mismatch')
                    if any(r['actual'] != by_key[r['full_key']][task + '_target'] for r in subset):
                        raise ValueError('OOF target mismatch')
            operational = nested_rule_result(nested)
            group_risk = nested_rule_result(representatives(nested))
            candidate_rule, _ = select(representatives(fixed))
            candidate_rules.append({'task': task, 'profile': candidate,
                                    'status': 'EXPLORATORY_NOT_FROZEN', 'rule': candidate_rule})
            intervals[task] = bootstrap(nested)
            final.append({'task': task, 'candidate': candidate,
                          **models_summary['tasks'][task],
                          'fixed_candidate_raw_macro_f1': metrics(fixed)['macro_f1'],
                          'fixed_candidate_sigmoid_macro_f1': metrics(fixed_sigmoid)['macro_f1'],
                          'fixed_candidate_raw_brier': metrics(fixed)['brier'],
                          'fixed_candidate_sigmoid_brier': metrics(fixed_sigmoid)['brier'],
                          'nested_selector_macro_f1': metrics(nested)['macro_f1'],
                          'nested_selector_auroc': metrics(nested)['auroc'],
                          'nested_rule': operational, 'group_representative_nested_rule': group_risk,
                          'qualification_status': 'NOT_RUN', 'independent_qualification_cases': 0,
                          'additional_zero_error_negatives_minimum': required_negatives(),
                          'power_planning_negatives_true_for_2_percent_power_80': planning_negatives})
            for calibration_name, rows in [('raw', fixed), ('sigmoid', fixed_sigmoid)]:
                known = [r for r in rows if r['probability'] is not None]
                for i in range(10):
                    bucket = [r for r in known if min(9, int(r['probability'] * 10)) == i]
                    if bucket:
                        calibration.append({'task': task, 'calibration': calibration_name, 'bin': i,
                            'n': len(bucket), 'mean_score': float(np.mean([r['probability'] for r in bucket])),
                            'observed_positive_frequency': float(np.mean([r['actual'] for r in bucket]))})
            for protocol, folder in [('primary_joint', models), ('chemistry', chemistry)]:
                for row in read_csv(folder / task / 'metrics.csv'):
                    if row['fold'] == 'pooled' and row['weighting'] == 'compound':
                        all_metrics.append({'task': task, 'protocol': protocol, **row,
                                            **{k: float(row[k]) if row[k] else None for k in
                                               ('macro_f1', 'auroc', 'brier', 'auprc', 'recall')}})
            for profile in sorted({r['profile'] for r in preds}):
                subset = [r for r in preds if r['profile'] == profile and r['calibration'] == 'raw'
                          and min(r.get('similarity_class_0') or 0, r.get('similarity_class_1') or 0) >= .3]
                overlap_metrics.append({'task': task, 'profile': profile, 'cohort': 'training-class overlap >=0.3 both sides',
                                        **metrics(subset)})
            policy_predictions = {'P1_P2': [r for r in preds if r['calibration'] == 'raw' and
                                  r['profile'] != 'nested_selected']}
            for experiment in ('P1_only', 'P1_P2_P3', 'N2_only'):
                path = sensitivity / f'{task}_{experiment}_predictions.csv'
                if path.is_file():
                    policy_predictions[experiment] = read_predictions(path)
            memberships = [{r['full_key']: r['actual'] for r in rs} for rs in policy_predictions.values()]
            common = set.intersection(*(set(m) for m in memberships))
            common = {key for key in common if len({m[key] for m in memberships}) == 1}
            common_profiles = set.intersection(*({r['profile'] for r in rs} for rs in policy_predictions.values()))
            for experiment, rs in policy_predictions.items():
                for profile in sorted(common_profiles):
                    selected_rows = [r for r in rs if r['profile'] == profile and r['full_key'] in common]
                    common_policy.append({'task': task, 'experiment': experiment, 'profile': profile,
                        'evaluation_keys': sorted(common), **metrics(selected_rows),
                        'interpretation': 'Same evaluation keys and reference targets; training cohorts differ across policies'})
            raw_curves = read_csv(models / task / 'risk_coverage.csv')
            for r in raw_curves:
                for field in ('threshold', 'domain', 'coverage', 'observed_for', 'all_case_fnr',
                              'upper_for_95_descriptive'):
                    r[field] = float(r[field]) if r[field] else None
                risk_curves.append({'task': task, **r})
            for coverage in (.1, .2, .3, .4, .5, .6, .7):
                for profile in sorted({r['profile'] for r in preds} - {'nested_selected'}):
                    possibilities = [r for r in raw_curves if r['profile'] == profile and r['calibration'] == 'raw'
                                     and abs(r['coverage'] - coverage) <= .025 and r['observed_for'] is not None]
                    if possibilities:
                        best = min(possibilities, key=lambda r: (r['observed_for'],
                                   r['upper_for_95_descriptive'], -r['coverage'], r['threshold'], r['domain']))
                        matched.append({'task': task, 'target_coverage': coverage, **best,
                                        'interpretation': 'Post-search matched coverage band ±2.5 points; exploratory'})
            for name, predicate in [
                ('all', lambda r: True),
                ('halogenated', lambda r: sum(features[r['full_key']].get('formula_' + e + '_count') or 0
                                              for e in ('F', 'Cl', 'Br', 'I')) > 0),
                ('nonhalogenated', lambda r: sum(features[r['full_key']].get('formula_' + e + '_count') or 0
                                                 for e in ('F', 'Cl', 'Br', 'I')) == 0),
                ('acyclic', lambda r: features[r['full_key']]['scaffold'] == 'ACYCLIC'),
                ('chemical_overlap', lambda r: min(r.get('similarity_class_0') or 0,
                                                  r.get('similarity_class_1') or 0) >= .3),
                ('low_training_similarity', lambda r: (r.get('similarity') or 0) < .3),
                ('high_training_similarity', lambda r: (r.get('similarity') or 0) >= .7),
                ('primary_positive_support', lambda r: 'P2' in by_key[r['full_key']]['supported_evidence_tiers']),
                ('secondary_only_positive_support', lambda r: r['actual'] == 1 and 'P2' not in
                                                             by_key[r['full_key']]['supported_evidence_tiers']),
            ]:
                rows = [r for r in nested if predicate(r)]
                risk = nested_rule_result(rows)
                subgroup.append({'task': task, 'subgroup': name, 'positives': sum(r['actual'] == 1 for r in rows),
                                 'negatives': sum(r['actual'] == 0 for r in rows), **metrics(rows), **risk})
            for row in nested:
                operation = decision(row['probability'], row['similarity'], row['threshold'], row['domain']) if row.get('threshold') is not None else 'abstain_review'
                if (operation == 'screen_negative' and row['actual'] == 1) or (
                        row['probability'] is not None and row['probability'] >= .8 and row['actual'] == 0):
                    label = by_key[row['full_key']]
                    review_queue.append({'task': task, 'full_key': row['full_key'],
                        'compound_name': names.get(row['full_key']),
                        'reason': 'nested_screen_false_omission' if row['actual'] == 1 else 'high_score_comparator_ascertainment',
                        'priority': 1 if row['actual'] == 1 else 2, 'actual': row['actual'],
                        'probability': row['probability'], 'decision': operation,
                        'source_lineage_ids': label['source_lineage_ids'],
                        'secondary_source_ids': label.get('protected_source_ids', []),
                        'evidence_ids': label['evidence_ids'],
                        'instruction': 'Development review lead only; do not automatically relabel or use as qualification'})
                if row['probability'] is not None and ((row['probability'] >= .5) != row['actual']):
                    errors.append({'task': task, **row, 'tiers': by_key[row['full_key']]['supported_evidence_tiers'],
                                   'canonical_smiles': by_key[row['full_key']]['canonical_smiles'],
                                   'interpretation': 'Development error analysis; never relabel automatically'})
                domain_points.append({'task': task, 'actual_class': str(row['actual']),
                                      'similarity': row['similarity']})
            if operational['all_case_fnr'] is not None and operational['negative_class_retention'] is not None:
                prevalence.extend({'task': task, **prevalence_projection(pi, operational['all_case_fnr'],
                                  operational['negative_class_retention']),
                                  'interpretation': 'Projection assumes stable class-conditional rates; no family-shift correction'}
                                  for pi in (.01, .05, .1, .2, .3, .5, .7, .9))
        dump(dest / 'final_development_summary.json', final)
        dump(dest / 'conditional_bootstrap_intervals.json', intervals)
        dump(dest / 'candidate_rules.json', candidate_rules)
        table(dest / 'model_comparison.csv', all_metrics)
        table(dest / 'common_policy_evaluation.csv', common_policy)
        table(dest / 'overlap_model_comparison.csv', overlap_metrics)
        table(dest / 'matched_coverage_comparison.csv', matched)
        table(dest / 'subgroup_metrics.csv', subgroup)
        table(dest / 'reliability.csv', calibration)
        table(dest / 'prevalence_sensitivity.csv', prevalence)
        table(dest / 'development_errors.csv', errors)
        table(dest / 'evidence_review_priorities.csv', sorted(review_queue, key=lambda r: (r['priority'], r['task'], r['full_key'])))
        table(dest / 'risk_coverage.csv', risk_curves)
        dump(dest / 'prospective_qualification_requirements.json', {
            'status': 'DRAFT_REQUIREMENTS_NO_SAMPLE', 'attempts_consumed': 0,
            'individual_confidence': .95, 'simultaneous_two_task_confidence': 'Requires multiplicity adjustment',
            'zero_error_negative_minimum': required_negatives(),
            'two_task_simultaneous_zero_error_minimum_per_task': required_negatives(confidence=.975),
            'planning_true_for': .02, 'planning_power': .8, 'planning_negative_predictions': planning_negatives,
            'required_before_opening_outcomes': ['Complete sampling frame and intended-population reference ascertainment',
                'New chemistry/study groups excluded from both tasks and all development/error analysis',
                'Fixed artifact, calibration, thresholds, applicability and sample size/stopping rule',
                'Audited original-study independence, representative selection and estimand',
                'Treat unresolved negative references conservatively; one final attempt per frozen model'],
            'current_cases': 'All inspected cases are development; no independent qualification claim'})
        tiers = [{'tier': tier, 'structures': sum(tier in r['supported_evidence_tiers'] for r in targets)}
                 for tier in ('P1', 'P2', 'P3', 'N1', 'N2', 'N3')]
        _plot(figures, 'evidence_tiers', tiers, 'tier:N', 'structures:Q',
              ['Policy v2 / reconciled development inventory', 'Denominator: distinct exact structures per overlapping evidence tier'], kind='bar')
        support = [{'protocol': protocol, 'task': task, 'positive_components': detail['class_groups']['1']}
                   for protocol, tasks in design['protocols'].items() for task, detail in tasks.items()]
        _plot(figures, 'protected_components', support, 'protocol:N', 'positive_components:Q',
              ['Reviewed positive cohorts / policy-defined exact structures', 'Denominator: protected graph components, not certified experiments'], 'task:N', 'bar')
        _plot(figures, 'family_composition', [r for r in subgroup if r['subgroup'] in ('halogenated', 'nonhalogenated', 'acyclic')],
              'subgroup:N', 'cases:Q', ['Nested outer-fold cases / policy v2', 'Denominator: all task compounds, including feature abstentions'], 'task:N', 'bar')
        simple = {'prior', 'lr-descriptors-C1', 'lr-morgan-C1', 'lr-combined-C1',
                  'rf-descriptors-leaf3', 'rf-morgan-leaf3', 'tanimoto-k3', 'nested_selected'}
        _plot(figures, 'development_comparison', [r for r in all_metrics if r['protocol'] == 'primary_joint'
              and r['calibration'] == 'raw' and r['profile'] in simple], 'profile:N', 'macro_f1:Q',
              ['Primary-joint / five outer development folds / raw scores', 'Denominator: feature-supported compounds; all 20 profiles retained in CSV'], 'task:N', 'bar')
        _plot(figures, 'reliability', [{**r, 'series': r['task'] + '/' + r['calibration']} for r in calibration],
              'mean_score:Q', 'observed_positive_frequency:Q',
              ['Selected fixed candidates / outer OOF calibration evaluation', 'Denominator: cases in each populated score bin; candidate selection is exploratory'], 'series:N', 'point')
        _plot(figures, 'similarity', [r for r in domain_points if r['similarity'] is not None],
              alt.X('similarity:Q', bin=alt.Bin(maxbins=15)), 'count():Q',
              ['Primary-joint outer OOF / training-reference similarity', 'Denominator: feature-supported cases; no held-out group in reference'], 'task:N', 'bar')
        curve_subset = [r for r in risk_curves if r['profile'] in simple - {'nested_selected'} and
                        r['calibration'] == 'raw' and r['domain'] in (0., .5)]
        for task in ('model_1', 'model_2'):
            rows = [{**r, 'series': r['profile'] + '/d=' + str(r['domain'])} for r in curve_subset if r['task'] == task]
            for figure, y in [('risk_coverage', 'observed_for:Q'), ('upper_bound_coverage', 'upper_for_95_descriptive:Q'),
                              ('fnr_coverage', 'all_case_fnr:Q')]:
                _plot(figures, f'{task}_{figure}', [r for r in rows if r[y.split(':')[0]] is not None],
                      'coverage:Q', y, [task + ' / primary-joint outer OOF / prespecified search grid',
                       'Denominator: all task cases for coverage; screened negatives for FOR; descriptive bounds only'], 'series:N')
        _plot(figures, 'prevalence', prevalence, 'prevalence:Q', 'expected_for:Q',
              ['Nested model/rule selector / hypothetical population transfer', 'Denominator: projected screened negatives; assumes stable conditional rates'], 'task:N')
        _plot(figures, 'domain_performance', [r for r in subgroup if r['subgroup'] in
              ('chemical_overlap', 'low_training_similarity', 'high_training_similarity')], 'subgroup:N', 'all_case_fnr:Q',
              ['Nested selector / primary-joint outer OOF', 'Denominator: actual positives in named domain; small-group uncertainty retained in CSV'], 'task:N', 'bar')
        _plot(figures, 'qualification_power', power_data, 'negative_predictions:Q', 'qualification_probability:Q',
              ['Planning only / individual 95% confidence / FOR at most 5%',
               'Denominator: hypothetical independent negative predictions; true FOR assumptions 0.5–4%'], 'true_for:N')
        _plot(figures, 'qualification_status', [{'task': r['task'], 'independent_cases': 0} for r in final],
              'task:N', 'independent_cases:Q', ['Independent qualification: NOT_RUN for both tasks',
               'Denominator: untouched independently audited evaluation cases = zero'], kind='bar')
        text = [
            '# Allelochemical models: exploratory development results',
            ('Substantial accepted evidence supports development of both models. Original experiments and chemistry '
            'are protected separately from shared secondary ascertainment. Neither model is independently qualified.'),
            '## Evidence and validation',
            ('The supplied versioned label release is the source of truth. Cohorts (positive/negative; valid features): '
             + '; '.join(f"{r['task']}: {r['positives']}/{r['negatives']}; {r['feature_valid']}" for r in final)
             + '. Positive-bearing graph components: ' + '; '.join(
                 f"{protocol}: " + ', '.join(f"{task}={detail['class_groups']['1']}" for task, detail in tasks.items())
                 for protocol, tasks in design['protocols'].items())
             + '. Secondary documentation is distinguished from original experimental dependence by the source-edge audit. '
             'These component counts do not certify independent experiments. Unknown original-study dependence remains unknown.'),
            '## Matched models and calibration',
            ('Twenty prespecified profiles cover seven model families and modest grids. Main performance uses five '
            'shared global folds. Calibration and profile/rule selection fit only inner OOF evidence in each outer '
            'training partition. Imputation/scaling and applicability references use training cases only. '
            'No evidence, source, commercial/dietary status or toxicity field enters features. Scores below are '
            'development estimates on curated cohorts. Best-profile selection is exploratory; the nested selector '
            'assesses the entire model/rule selection procedure.'),
            '| Task | Development candidate | Fixed raw macro-F1 | Fixed sigmoid macro-F1 | Nested selector macro-F1 | Nested AUROC |',
            '|---|---|---:|---:|---:|---:|',
        ]
        header_index = len(text) - 2
        rows = []
        for r in final:
            rows.append(f"| {r['task']} | {r['candidate']} | {r['fixed_candidate_raw_macro_f1']:.3f} | "
                        f"{r['fixed_candidate_sigmoid_macro_f1']:.3f} | {r['nested_selector_macro_f1']:.3f} | "
                        f"{r['nested_selector_auroc']:.3f} |")
        text[header_index:] = ['\n'.join(text[header_index:] + rows)]
        if additions is not None:
            addition_summary = json.loads((Path(additions) / 'addition_summary.json').read_text())
            addition_audit = read_csv(Path(additions) / 'compound_addition_audit.csv')
            dump(dest / 'addition_summary.json', addition_summary)
            table(dest / 'compound_addition_audit.csv', addition_audit)
            text += ['## Tier A/B additions',
                (f"All {addition_summary['bundle_compounds']} user-selected dossiers and "
                f"{addition_summary['addition_claims']} source claims were reconciled against "
                f"{addition_summary['verified_bundle_files']} verified bundle files and "
                f"{addition_summary['source_papers']} source papers. Dispositions: "
                f"{addition_summary['dispositions']}. Identity holds: {addition_summary['identity_holds']}."),
                'New strict positives: ' + ', '.join(r['name'] for r in addition_audit
                                                    if r['disposition'] == 'NEW_POSITIVE') + '.',
                ('A/B selection is not a binary model label. Exact-identity duplicates reinforce existing cases. '
                'Positive precedence can reclassify dietary comparators. Missing structures and unresolved '
                'source stereochemistry remain explicit holds; no generic name chooses a particular '
                'enantiomer. Native quantities and nonplant/null/stimulatory observations are retained. '
                'No null response is automatically treated as a negative target.')]
        if training_comparison is not None:
            comparison_metrics = read_csv(Path(training_comparison) / 'matched_metrics.csv')
            table(dest / 'training_membership_comparison.csv', comparison_metrics)
            text += ['## Added training membership on matched evaluation cases',
                ('Both conditions use the same expanded chemistry/study folds, current corrected training '
                'labels and shared evaluation cases with unchanged reference targets. Only training '
                'membership differs. These comparisons isolate additional membership; they do not '
                'measure the separate effect of label correction or establish independent generalization. '
                'Do not compare expanded full-cohort scores directly to historical scores on smaller cohorts.')]
            comparisons = []
            for task in ('model_1', 'model_2'):
                for profile in sorted({r['profile'] for r in comparison_metrics}):
                    old = next(r for r in comparison_metrics if r['task'] == task and r['profile'] == profile
                               and r['membership'] == 'previous_membership_corrected_labels')
                    new = next(r for r in comparison_metrics if r['task'] == task and r['profile'] == profile
                               and r['membership'] == 'expanded_membership')
                    comparisons.append(f"| {task} | {profile} | {old['cases']} | "
                        f"{float(old['macro_f1']):.3f} | {float(new['macro_f1']):.3f} |")
            text.append('\n'.join(['| Task | Fixed profile | Shared cases | Previous membership F1 | Expanded membership F1 |',
                                      '|---|---|---:|---:|---:|', *comparisons]))
        text += ['## Negative-screening results of the nested selector',
                 ('Each outer decision uses thresholds selected on that outer training set only. All cases, '
                 'including feature/applicability abstentions, enter coverage; FOR uses screened negatives; '
                 'FNR uses all actual positives. These operating estimates include empirical fallbacks where '
                 'the inner descriptive bound cannot be met. They do not establish risk control. Group '
                 'representatives are selected by a prespecified label-blind hash; their diagnostic bounds '
                 'still lack independently established sampling assumptions.'),
                 '\n'.join(['| Task | Screened negatives | False omissions | Coverage | FOR | All-case FNR | Retention | Descriptive upper FOR |',
                            '|---|---:|---:|---:|---:|---:|---:|---:|'] + [
                    f"| {r['task']} | {r['nested_rule']['predicted_negatives']} | {r['nested_rule']['false_omissions']} | "
                    f"{r['nested_rule']['coverage']:.3f} | {r['nested_rule']['observed_for']:.3f} | "
                    f"{r['nested_rule']['all_case_fnr']:.3f} | {r['nested_rule']['allelochemical_retention']:.3f} | "
                    f"{r['nested_rule']['upper_for_95_descriptive']:.3f} |" for r in final]),
                 ('All prespecified grid points, including failures, are retained in risk_coverage.csv. '
                 'Some fixed model-2 rules can meet a pointwise compound-count development bound; that is '
                 'neither a post-search guarantee nor independent qualification. matched_coverage_comparison.csv '
                 'compares fixed models within ±2.5 percentage points of coverage. Higher F1 alone is not '
                 'evidence of better conservative screening.'),
                 '## Uncertainty, applicability and prevalence',
                 ('conditional_bootstrap_intervals.json resamples protected groups of saved nested OOF predictions. '
                 'The intervals exclude retraining/model-selection uncertainty and unknown source dependence. '
                 'subgroup_metrics.csv retains small-sample counts and descriptive upper FOR bounds, including '
                 'halogenation, acyclic chemistry, primary support and chemically overlapping regions. The '
                 'overlap definition uses similarity to BOTH classes of training references, never held-out '
                 'labels. Calibration reliability is outer OOF. Prevalence projections assume class-conditional '
                 'screening rates remain stable; they do not correct chemical-family or ascertainment shifts.'),
                 '## Evidence-policy and source-transfer sensitivity',
                 ('See policy_support.csv, policy_metrics.csv and all_source_transfer_metrics.csv in the supplied '
                 'sensitivity release. P1-only, P1/P2, permissive P1/P2/P3 and dietary-only variants use fixed '
                 'profiles and protected main memberships where supported. P3 changes targets; differences are '
                 'not controlled evidence of model improvement. common_policy_evaluation.csv additionally compares '
                 'canonical profiles on identical evaluation keys and unchanged reference targets, while noting '
                 'that training cohorts differ. overlap_model_comparison.csv compares all main profiles on '
                 'a matched, training-reference-defined chemically overlapping subset. Each policy cohort has its own '
                 'class/group counts and fold-support status; unsupported comparisons retain explicit deficits. '
                 'Primary response evidence alone does not establish an entirely primary-only provenance chain.'),
                 ('The original all-sources design is preserved. Each positive-bearing component is held out '
                 'in full for transfer stress, using seven fixed profiles without tuning. The transfer ledger '
                 'retains training and evaluation class counts for each holdout. This harsh source/chemistry transfer '
                 'test can be much worse than main CV. It measures a restricted, shifted population and '
                 'cannot estimate full-cohort coverage or independent prospective performance.'),
                 '## Qualification, freezes and remaining work',
                 ('Independent qualification is NOT_RUN; zero attempts consumed. All inspected compounds are '
                 'development evidence. Model artifacts and candidate rules are versioned research candidates, '
                 'not deployment-approved operating rules. Complete external target ascertainment and original '
                 'lineage audit; define a prospective sampling population, freeze thresholds/calibration and '
                 'sample size before outcomes, then evaluate genuinely new groups once. Never reuse this '
                 'development release as an untouched final set. Repository-only comparator ascertainment '
                 'and shared-secondary label bias are material limitations.'),
                 ('At assumed true FOR 2%, 80% qualification power first needs 234 independent screened '
                 'negatives (59 is only the zero-error best case). At 30% assumed coverage that is 780 '
                 'evaluation groups before losses. Separate versus simultaneous 95% claims require different '
                 'bounds (72 zero-error negatives per task for Bonferroni joint confidence). The prospective '
                 'requirements JSON records these conditions; no current sampling frame is declared.'),
                 '## Figures',
                 ('Every figure identifies its cohort/partition and denominator. Full numeric results remain '
                 'in CSV/JSON, including poor profiles and failed/unsupported experiments.')]
        text.extend(f'![{p.stem}](figures/{p.name})' for p in sorted(figures.glob('*.svg')))
        (dest / 'report.md').write_text('\n\n'.join(text) + '\n')
    return final


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('labels', 'validation', 'models', 'chemistry', 'sensitivity', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--additions-reconciliation', type=Path)
    parser.add_argument('--training-comparison', type=Path)
    args = parser.parse_args()
    result = run(args.labels, args.validation, args.models, args.chemistry, args.sensitivity, args.output, args.additions_reconciliation, args.training_comparison)
    print(json.dumps([{k: r[k] for k in ('task', 'candidate', 'nested_rule', 'qualification_status')}
                      for r in result], indent=2))
