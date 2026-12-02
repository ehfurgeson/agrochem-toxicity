"""Report supported allelochemical stages and precise scientific blockers."""

import argparse
import json
from pathlib import Path

import altair as alt

from allelochemical_labels import POLICY
from allelochemical_release import dump, release, table, verify_products
from data_sprint import read_csv

FIGURES = {
    'tier_counts': 'Class counts by supported evidence tier',
    'structures_groups': 'Exact structures versus protected groups',
    'chemical_family': 'Chemical-family composition by class',
    'cross_class_similarity': 'Cross-class nearest-neighbor similarity distributions',
    'development_comparison': 'Development model comparison',
    'calibration': 'Calibration reliability diagrams',
    'risk_coverage': 'Risk versus coverage',
    'upper_for_coverage': 'Upper FOR bound versus coverage',
    'qualification_power': 'Qualification power versus sample size',
    'prevalence': 'FOR versus assumed allelochemical prevalence',
    'chemical_domain': 'Coverage and false negative rate by chemical domain',
    'qualification_summary': 'Final qualification decision summaries',
}


def _chart(dest, name, rows, x, y, title, color=None):
    data = alt.Data(values=rows)
    chart = alt.Chart(data).mark_line() if name == 'qualification_power' else alt.Chart(data).mark_bar()
    encoding = {'x': x, 'y': y}
    if color:
        encoding['color'] = color
    chart = chart.encode(**encoding).properties(width=650, height=260,
                                                title=alt.Title(title, fontSize=12))
    if name == 'structures_groups':
        chart = chart.encode(xOffset='task:N')
    chart.save(dest / f'{name}.svg')


def run(inventory, labels, feasibility, splits, acquisition, output):
    directories = {k: Path(p) for k, p in [('inventory', inventory), ('labels', labels),
                   ('feasibility', feasibility), ('splits', splits), ('acquisition', acquisition)]}
    for path in directories.values():
        verify_products(path)
    inventory = json.loads((directories['inventory'] / 'inventory.json').read_text())
    labels = json.loads((directories['labels'] / 'label_summary.json').read_text())
    feasibility = json.loads((directories['feasibility'] / 'feasibility.json').read_text())
    splits = json.loads((directories['splits'] / 'split_support.json').read_text())
    acquisition = json.loads((directories['acquisition'] / 'acquisition.json').read_text())
    if any(splits[t]['status'] == 'SUPPORTED' for t in ('model_1', 'model_2')):
        raise ValueError('This blocked-stage report cannot stand in for supported model evaluation')
    products = {str(path): path for directory in directories.values()
                for path in directory.rglob('*') if path.is_file()}
    rows, blockers = [], []
    for task in ('model_1', 'model_2'):
        counts = inventory['tasks'][task]
        rows.append({
            'task': task, 'classification_policy': labels['policy_id'],
            'positive_structures': counts['positives'], 'negative_structures': counts['negatives'],
            'development_protected_groups': counts['joint_groups'],
            'verified_original_study_lineages': counts['verified_lineages'],
            'independent_qualification_groups': counts['untouched_qualification_groups'],
            'selected_model': None, 'negative_screening_threshold': None,
            'applicability_threshold': None, 'independent_predicted_negatives': None,
            'false_omissions': None, 'observed_for': None, 'upper_for_95': None,
            'negative_screening_coverage': None, 'all_case_false_negative_rate': None,
            'allelochemical_retention': None, 'unresolved_reference_cases': None,
            'qualification_status': 'NOT_RUN', 'training_status': 'INSUFFICIENT_GROUP_SUPPORT',
            'remaining_development_class_group_deficits': splits[task]['class_group_deficits'],
            'qualification_planning_negative_deficit': feasibility['initial_planning_negative_predictions'],
            'qualification_group_deficit_at_30_percent_coverage': next(
                r['qualification_group_deficit'] for r in feasibility['feasibility']
                if r['task'] == task and r['assumed_coverage'] == .3),
        })
        blockers.extend([
            {'task': task, 'status': 'INSUFFICIENT_LABEL_SUPPORT', 'stage': 'AC-06',
             'required_input': 'Policy-reviewed N1 (model 1) / N2 or N3 (model 2) records '
                               'with documented qualifying-positive search',
             'owner': 'allelochemical evidence acquisition and scientific source review',
             'expected_hash': 'not yet created', 'available': counts['negatives']},
            {'task': task, 'status': 'INSUFFICIENT_GROUP_SUPPORT', 'stage': 'AC-06',
             'required_input': 'Five class-bearing groups per class with original-study and '
                               'chemical protection; both classes in every train/validation fold',
             'owner': 'source-lineage review and global split registry',
             'expected_hash': 'not yet created', 'available': counts['joint_groups']},
            {'task': task, 'status': 'INSUFFICIENT_QUALIFICATION_POWER', 'stage': 'AC-10/11',
             'required_input': 'Untouched prespecified sampling frame, verified independence and '
                               'frozen model/rule/protocol before outcomes',
             'owner': 'prospective evidence collection and qualification design',
             'expected_hash': 'not yet created', 'available': counts['untouched_qualification_groups']},
        ])
    with release(output, [*products.values(), POLICY]) as dest:
        figures = dest / 'figures'
        figures.mkdir()
        figure_status = []
        for name, title in FIGURES.items():
            ready = name in {'tier_counts', 'structures_groups', 'qualification_power'}
            figure_status.append({'figure': name, 'title': title,
                                  'status': 'GENERATED' if ready else 'NOT_RUN',
                                  'denominator': 'supported evidence routes' if name == 'tier_counts'
                                  else 'strict task structures and protected groups' if name == 'structures_groups'
                                  else 'hypothetical independent predicted negatives' if name == 'qualification_power'
                                  else 'undefined; no eligible model evaluation',
                                  'cohort': 'bounded local holdings; policy v1; development only',
                                  'reason': '' if ready else 'No supported two-class development or qualification results'})
        _chart(figures, 'tier_counts', [{'tier': k, 'routes': n} for k, n in
               inventory['supported_tiers'].items()], 'tier:N', 'routes:Q',
               ['Local holdings / policy v1 / development inventory',
                'Denominator: supported evidence routes; comparator routes are not ready negative targets'])
        group_data = [{'task': task, 'quantity': key, 'count': value}
                      for task, values in inventory['tasks'].items()
                      for key, value in [('positive structures', values['positives']),
                                         ('negative structures', values['negatives']),
                                         ('protected groups', values['joint_groups']),
                                         ('verified original studies', values['verified_lineages'])]]
        _chart(figures, 'structures_groups', group_data, 'quantity:N', 'count:Q',
               ['Local strict-policy v1 / development inventory',
                'Denominators: exact structures, protected components, original studies'], 'task:N')
        power = [{**r, 'true_for': str(float(r['true_for']))}
                 for r in read_csv(directories['feasibility'] / 'qualification_power.csv')
                 if int(r['negative_predictions']) <= 1000]
        for r in power:
            r['negative_predictions'] = int(r['negative_predictions'])
            r['qualification_probability'] = float(r['qualification_probability'])
        _chart(figures, 'qualification_power', power, 'negative_predictions:Q',
               'qualification_probability:Q',
               ['Planning only / individual 95% confidence / 5% FOR target',
                'Denominator: hypothetical independent negative predictions; no empirical model performance'],
               'true_for:N')
        table(dest / 'figure_status.csv', figure_status)
        table(dest / 'final_summary.csv', rows)
        table(dest / 'blockers.csv', blockers)
        availability = directories['inventory'] / 'source_availability.csv'
        source_gaps = [r for r in read_csv(availability) if r['availability'] ==
                       'not_supplied_in_handoff'] if availability.is_file() else []
        table(dest / 'source_gap_audit.csv', source_gaps,
              list(source_gaps[0]) if source_gaps else ['declared_path', 'declared_sha256', 'availability'])
        stages = {f'AC-{i:02d}': ('VERIFIED' if i == 0 else 'IMPLEMENTED' if i in (1, 2, 3)
                                 else 'BOUNDED_BATCH_REVIEWED' if i == 4
                                 else 'DEVELOPMENT_ONLY_MEMBERSHIPS' if i == 5
                                 else 'BLOCKER_REPORT' if i == 12 else 'NOT_RUN') for i in range(13)}
        dump(dest / 'stage_status.json', stages)
        dump(dest / 'qualification_status.json', {'model_1': 'NOT_RUN', 'model_2': 'NOT_RUN',
             'attempts_consumed': 0, 'individual_95_percent_claim': False,
             'simultaneous_95_percent_claim': False})
        text = [
            '# Allelochemical classification — bounded evidence refinement\n',
            '## 1. Executive scientific summary\n',
            ('No classifier improvement or qualification is established. See the final summary '
            'for strict-policy structure and protected-group counts. Class support and untouched '
            'qualification groups are insufficient. AC-06–AC-11 are NOT_RUN.\n'),
            '## 2. Classification policy\n',
            ('Exactly two membership tasks share P1/P2 positives, with P3 sensitivity-only. '
            'Positive precedence is global by full key. Unknowns are not negatives. N1 is '
            'commercial herbicide, N2 accepted dietary cohort, N3 context-specific tested-low '
            'natural comparator. No universal inactivity, efficacy or safety claim.\n'),
            '## 3. Evidence inventory before and after refinement\n',
            (f"The final ledger has {labels['evidence_rows']} records "
            f"and {labels['exact_structures']} exact keys. Supported routes: {inventory['supported_tiers']}. "
            'Adopted plant confirmations retain their '
            'scope; they are not automatically classification labels.\n'),
            '## 4. Overlap and precedence\n',
            ('See compound_labels.csv and label_overlap_audit.csv in the label release. All routes '
            'remain available; secondary-only exclusion removes both current P1 positives.\n'),
            '## 5. Acquisition progress and uncertainty\n',
            (f"One development-only batch: {acquisition['batch_compounds']} compounds. "
            f"Retrieval: {json.dumps(acquisition.get('retrieval'))}. "
            'Explicitly reviewed secondary designations retain that evidence level. '
            'Grouped, putative and exact-form-ambiguous assertions are not automatically admitted. Negative ascertainment '
            'is incomplete. Stop reason: further class labels require primary-method, exact-form '
            'and comparator search review. No missing source bytes were manufactured. '
            f"Adopted registry source availability: {inventory.get('source_availability_counts', {})}. "
            'The source_gap_audit.csv retains exact missing archive paths and expected hashes; '
            'its scope includes the entire adopted review, not just these two tasks.\n'),
            '## 6. Independent group support\n',
            ('Per-task counts are in final_summary.csv and the table below. '
            'Class-bearing group deficits are recorded in split_support.json, and existing '
            'original-study independence also needs verification. Shared source '
            'dependence is protected even when original-study independence is unknown.\n'),
            '## 7. Sample size and power\n',
            (f"Zero-through-five-error minima: {feasibility['error_count_minima']}. "
            'At assumed true FOR 2%, first 80% power crossing is 234 independent negative '
            'predictions, or approximately 780 evaluation groups at assumed 30% coverage, before '
            'additional losses. Development and threshold-selection cases are separate. Individual '
            '95% bounds differ from simultaneous two-task claims (97.5% each via Bonferroni). '
            'These calculations assume independent, equally weighted group representatives under '
            'a binomial sampling interpretation; finite/dependent/unequal-weight designs need '
            'appropriate inference. Power crossings are not sequential stopping rules.\n'),
        ]
        for number, title in [(8, 'Development model comparison'), (9, 'Probability calibration'),
                              (10, 'Applicability diagnostics'), (11, 'Risk–coverage curves'),
                              (12, 'Frozen operating rules'), (13, 'Final qualification'),
                              (14, 'Prevalence sensitivity'), (15, 'Evidence-policy sensitivity'),
                              (16, 'Chemical-family performance')]:
            text += [f'## {number}. {title}\n',
                     ('NOT_RUN: strict two-class and independent development support is insufficient. '
                     'No model scores, operating thresholds, empirical risk or performance plots '
                     'are available. Empty quantities are undefined, never zero error or qualification.\n')]
        text += ['## 17. Scientific limitations\n',
                 ('Curated-cohort membership is not a prospective discovery-population estimand. '
                 'Historical exposure and original-study independence remain unresolved. Secondary '
                 'designations and broad natural-occurrence/response evidence are distinct. '
                 'Low responses cannot establish universal inactivity. Prevalence projections '
                 'require estimated class-conditional rates and stability across populations.\n'),
                 '## 18. Next steps\n',
                 ('Review the existing commercial selections and exact-form plant primary sources; '
                 'complete comparable positive-evidence searches for comparator candidates; prioritize '
                 'new independent class-bearing groups and chemically overlapping negatives; rebuild '
                 'the inventory and feasibility analysis after each bounded batch. Fit development '
                 'models only after protected five-fold support. Freeze candidate procedures, '
                 'operating rules and an independently sampled qualification protocol before '
                 'opening any final outcomes. Missing artifacts and owning workflows are listed '
                 'in blockers.csv; hashes are unavailable for artifacts not yet created.\n'),
                 '## Final summary\n']
        summary_lines = ['| Metric | Model 1 | Model 2 |', '|---|---|---|']
        for key in rows[0]:
            if key == 'task':
                continue
            summary_lines.append(f"| {key} | {rows[0][key] if rows[0][key] is not None else 'undefined / NOT_RUN'} "
                        f"| {rows[1][key] if rows[1][key] is not None else 'undefined / NOT_RUN'} |")
        text.append('\n'.join(summary_lines))
        text += ['\n## Figures\n',
                 ('Available figures show evidence support and planning only. figure_status.csv '
                 'explicitly lists unsupported requested plots instead of inventing model results.\n'),
                 '![Supported evidence routes](figures/tier_counts.svg)',
                 '![Structures and groups](figures/structures_groups.svg)',
                 '![Qualification planning power](figures/qualification_power.svg)']
        (dest / 'report.md').write_text('\n\n'.join(text) + '\n')
    return {'status': 'INSUFFICIENT_GROUP_SUPPORT', 'qualification': 'NOT_RUN', 'stages': stages}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('inventory', 'labels', 'feasibility', 'splits', 'acquisition', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.inventory, args.labels, args.feasibility, args.splits,
                         args.acquisition, args.output), indent=2))
