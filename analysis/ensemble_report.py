"""Build a release-bound presentation claim index, model register and worked trace.

Consumes verified products only; historical generator/environment drift is reported
by release_registry separately. No fitting, adoption or source acquisition occurs.
"""

import argparse
import hashlib
import json
from pathlib import Path

from bundle_access import sha256
from ensemble_review import read_csv
from release_registry import write_csv

CLASS = 'experiments/data_acquisition/allelochemical-classification-2026-12-02/tier-ab-additions-v4'
EXPAND = 'experiments/data_acquisition/2026-12-01-evidence-expansion'
ADOPT = 'experiments/data_acquisition/2026-12-02-human-review'
ORAL = 'experiments/screening-panel-2026-11-28/oral-fingerprint-v2'
DAPHNIA = 'experiments/allelopathy-model-evidence-2026-11-25/daphnia-transfer-v2'
OTHER = 'experiments/import-expansion/other-toxicity-endpoints-v2'


def run(root, output, *, comparisons=None):
    root, output = Path(root).resolve(), Path(output)
    consumed, models, claims = {}, [], []

    def product(release, name, *, json_data=False):
        folder = root / release
        manifest_path, path = folder / 'manifest.json', folder / name
        manifest = json.loads(manifest_path.read_text())
        expected = manifest.get('products', manifest.get('outputs', {}))[name]
        if sha256(path) != expected:
            raise ValueError(f'Consumed product hash mismatch: {release}/{name}')
        consumed[(manifest_path.relative_to(root)).as_posix()] = sha256(manifest_path)
        consumed[path.relative_to(root).as_posix()] = expected
        return json.loads(path.read_text()) if json_data else read_csv(path)

    def claim(identifier, release, filename, selector, metric, value, denominator, split, kind, unit):
        claims.append({'claim_id': identifier, 'release_id': release, 'filename': filename,
                       'filter': selector, 'metric': metric, 'value': value, 'denominator': denominator,
                       'split': split, 'evidence_role': kind, 'unit': unit})

    labels = product(CLASS + '/labels', 'compound_labels.csv')
    ledger = product(CLASS + '/labels', 'evidence_ledger.csv')
    summary = product(CLASS + '/report', 'final_development_summary.json', json_data=True)
    metrics = product(CLASS + '/report', 'model_comparison.csv')
    for row in summary:
        task = row['task']
        for target in ('1', '0'):
            n = sum(r[task + '_target'] == target for r in labels)
            claim(task + '_target_' + target, CLASS + '/labels', 'compound_labels.csv',
                  task + '_target=' + target, 'structures', n, row['eligible'],
                  'cohort', 'curated_membership', 'exact structures')
        for metric in ('nested_selector_macro_f1', 'nested_selector_auroc'):
            claim(task + '_' + metric, CLASS + '/report', 'final_development_summary.json',
                  'task=' + task, metric, row[metric], row['eligible'],
                  'nested_primary_joint', 'development_selector', 'fraction')
        rule = row['nested_rule']
        claim(task + '_omissions', CLASS + '/report', 'final_development_summary.json',
              'task=' + task + '/nested_rule', 'false_omissions', rule['false_omissions'],
              rule['predicted_negatives'], 'nested_primary_joint', 'development_selector', 'cases')
        if task == 'model_2':
            for tier in ('N2', 'N3'):
                n = sum(r['model_2_target'] == '0' and tier in json.loads(r['supported_evidence_tiers'])
                        for r in labels)
                claim('model_2_comparators_' + tier, CLASS + '/labels', 'compound_labels.csv',
                      'model_2_target=0;supported_evidence_tiers contains ' + tier,
                      'structures', n, row['negatives'], 'cohort', 'curated_comparator_route', 'exact structures')
    for row in metrics:
        if row['weighting'] != 'compound' or row['fold'] != 'pooled':
            continue
        task = row['task']
        models.append({
            'model_id': f"tier-ab-v4:{task}:{row['profile']}:{row['calibration']}",
            'task': task, 'profile': row['profile'] + ':' + row['calibration'],
            'target': 'allelochemical_membership_vs_' + ('commercial' if task == 'model_1' else 'natural_N2_N3'),
            'unit': 'probability', 'direction': 'higher_positive_membership',
            'context': 'policy-v2; dietary N2 and tested-low N3 separately scoped',
            'feature_schema': 'allelochemical_models; structure_models; RDKit 2026.09.1',
            'admissible_evidence': 'policy-v2 P1/P2 vs N1 or N2/N3; positive precedence',
            'split_id': CLASS + '/validation/primary_joint_folds.csv',
            'cohort_sha256': consumed[CLASS + '/labels/compound_labels.csv'],
            'rows': row['cases'], 'artifact_or_command': 'analysis/docs/allelochemical-tier-ab-additions.md#rebuild-commands',
            'predictions': CLASS + '/primary-joint/' + task + '/out_of_fold.csv',
            'metrics': CLASS + '/report/model_comparison.csv',
            'metric_filter': f"task={task};profile={row['profile']};calibration={row['calibration']};weighting=compound;fold=pooled",
            'applicability': 'saved nearest-neighbor/domain diagnostics; operating rule not frozen',
            'status': 'development_selector' if row['profile'] == 'nested_selected' else 'development_profile',
            'independent_evaluation': 'NOT_RUN',
        })

    for release, name, target, unit, direction, split_path in [
        (ORAL, 'metrics.csv', 'rat_acute_oral_LD50', 'log10(mg/kg)', 'higher_lower_acute_potency', 'predictions.csv'),
        (DAPHNIA, 'metrics.csv', 'daphnia_static_48h_immobilization_EC50', 'log10(mg/L)', 'higher_lower_adverse_potency', 'memberships.csv'),
        (OTHER, 'metrics.csv', 'endpoint_specific', 'per_endpoint', 'per_endpoint', 'held_out_predictions.csv'),
    ]:
        metric_rows = product(release, name)
        cohort_file = 'predictions.csv' if release == ORAL else 'study_series.csv' if release == DAPHNIA else 'targets.csv'
        product(release, cohort_file)
        for i, row in enumerate(metric_rows):
            endpoint = row.get('endpoint', target)
            numeric = row.get('task', 'log10_regression') == 'log10_regression'
            units = {'rat_inhalation_lc50_4h': 'log10(mg/L)', 'rat_dermal_ld50': 'log10(mg/kg)',
                     'mouse_llna_ec3': 'log10(percent)', 'rat_fetal_malformation_loel': 'log10(mg/kg/day)',
                     'rabbit_fetal_malformation_loel': 'log10(mg/kg/day)'}
            models.append({
                'model_id': release + ':' + str(i), 'task': endpoint, 'profile': row['profile'],
                'target': endpoint, 'unit': units.get(endpoint, unit) if numeric else 'binary_call',
                'direction': direction if release != OTHER else 'higher_lower_potency' if numeric else 'one_is_alert',
                'context': row.get('basis', 'endpoint-specific; inspect native observations'),
                'feature_schema': 'producing manifest/code; additional-endpoint settings not recovered' if release == OTHER
                                  else 'pinned producing manifest; RDKit version there',
                'admissible_evidence': 'frozen_A_exact_only' if release == ORAL else 'native endpoint eligibility; inspect holds',
                'split_id': release + '/' + split_path,
                'cohort_sha256': consumed[release + '/' + cohort_file], 'rows': row.get('n', row.get('structures', 'unknown')),
                'artifact_or_command': 'analysis/docs/screening-panel.md#compare-continuous-oral-representations' if release == ORAL
                                       else 'analysis/daphnia_transfer.py --help' if release == DAPHNIA
                                       else 'BLOCKED: recover producing code and preprocessing from feat/import-coverage',
                'predictions': release + ('/predictions.csv' if release != OTHER else '/held_out_predictions.csv'),
                'metrics': release + '/' + name, 'metric_filter': json.dumps(row, sort_keys=True),
                'applicability': 'descriptive similarity; no qualified gate',
                'status': 'historical_fit_inspect_only' if release == OTHER else 'development_baseline' if row['profile'] in {'median', 'stored_median'} else 'development_profile',
                'independent_evaluation': 'one_external_study_exploratory' if row.get('protocol') == 'external_study_and_scaffold' else 'NOT_QUALIFIED',
            })
        if release == ORAL:
            for row in metric_rows:
                claim('oral_' + row['profile'], release, name, 'profile=' + row['profile'],
                      'MAE', row['mae_log10'], row['n'], 'scaffold_connectivity_5fold', 'OOF_prediction', 'log10(mg/kg)')
        elif release == DAPHNIA:
            for row in metric_rows:
                if row['profile'] in {'median', 'forest_logp'} and row['protocol'] in {'joint', 'external_study_and_scaffold'}:
                    claim('daphnia_' + row['protocol'] + '_' + row['profile'], release, name,
                          'basis=nominal;protocol=' + row['protocol'] + ';profile=' + row['profile'],
                          'MAE', row['mae_log10'], row['rows'], row['protocol'], 'held_out_prediction', 'log10(mg/L)')
    coverage = product(OTHER, 'coverage.csv')
    modeled = {r['task'] for r in models if r['model_id'].startswith(OTHER)}
    for row in coverage:
        if row['endpoint'] not in modeled:
            models.append(dict(models[-1], model_id=OTHER + ':' + row['endpoint'], task=row['endpoint'],
                               profile='no-fit', target=row['endpoint'], status=row['status'],
                               rows=row['target_structures'], metric_filter='', predictions='',
                               unit='binary_call', direction='one_is_alert',
                               independent_evaluation='NOT_RUN'))
    support_release = ADOPT + '/ecotox-continuous-v8'
    support = product(support_release, 'source_context_support.csv')
    for i, row in enumerate(support):
        models.append({
            'model_id': f'ecotox-continuous-v8:context-{i}', 'task': 'plant_response', 'profile': 'no-fit',
            'target': 'signed_inhibition_percent', 'unit': 'percentage_points', 'direction': 'scenario_specific_weed_vs_crop',
            'context': json.dumps({k: v for k, v in row.items() if k not in {'rows', 'exact_rows'}}, sort_keys=True),
            'feature_schema': 'not_fitted; structure plus declared dose/context required',
            'admissible_evidence': 'strict-v2 explicit acceptance plus primary context required',
            'split_id': 'NOT_ASSIGNED: proxy support only', 'cohort_sha256': consumed[support_release + '/source_context_support.csv'],
            'rows': row['rows'], 'artifact_or_command': 'analysis/plant_task_inventory.py --strict',
            'predictions': '', 'metrics': '', 'metric_filter': '', 'applicability': 'unsupported',
            'status': 'NO_FIT: ' + row['strict_task_status'], 'independent_evaluation': 'NOT_RUN',
        })
    claim('ecotox_contexts', support_release, 'source_context_support.csv', 'all rows', 'contexts', len(support),
          len(support), 'proxy_joint_support', 'provider_observation_inventory', 'native contexts')
    claim('ecotox_observations', support_release, 'source_context_support.csv', 'sum(rows)',
          'observations', sum(int(r['rows']) for r in support), sum(int(r['rows']) for r in support),
          'native_context_inventory', 'provider_observation_inventory', 'observations')
    claim('ecotox_supported', support_release, 'source_context_support.csv', 'five_fold_proxy_status=assigned',
          'contexts_with_five_proxy_joint_groups', sum(int(r['proxy_joint_groups']) >= 5 for r in support),
          len(support), 'proxy_joint_support', 'provider_observation_inventory', 'native contexts')
    eugenol_tasks = product(EXPAND + '/eugenol-task-inventory-v3', 'task_inventory.csv')
    for row in eugenol_tasks:
        models.append(dict(models[-1], model_id='eugenol-v3:' + row['species'], task='plant_response',
                           context=json.dumps(row, sort_keys=True), rows=row['rows'],
                           cohort_sha256=consumed[EXPAND + '/eugenol-task-inventory-v3/task_inventory.csv'],
                           status='NO_FIT: one_chemistry_one_study; no_explicit_v2_acceptance'))

    potency = product(EXPAND + '/pulegone-potency-v3', 'potency_audit.csv')
    adopted = product(ADOPT + '/adopted-v1', 'adopted_review_ledger.csv')
    trace = []
    for row in [potency[0], next(r for r in potency if r['status'] == 'not_reported')]:
        adoption = [r for r in adopted if r['family'] == 'Pulegone'
                    and json.loads(r['original_record_json']).get('observation_id') == row['observation_id']]
        classification = [r for r in ledger if r['source_locator'] == row['source_locator']
                          and r['full_key'] == row['full_key'] and r['evidence_id'].startswith('adopted:Pulegone:')]
        if len(adoption) != 1 or len(classification) != 1:
            raise ValueError('Trace join must resolve exactly one original and scoped disposition')
        trace.append({**{k: row[k] for k in ('observation_id', 'source_locator', 'source_release', 'native_substance',
                                            'full_key', 'native_result_text', 'value', 'relation', 'unit', 'error_kind')},
                      'original_release': EXPAND + '/pulegone-potency-v3', 'original_status': row['status'],
                      'adopted_review_id': adoption[0]['review_id'], 'adopted_decision': adoption[0]['decision'],
                      'classification_evidence_id': classification[0]['evidence_id'],
                      'classification_disposition': classification[0]['policy_disposition'],
                      'scope_reason': classification[0]['disposition_reason'],
                      'dose_response_eligible': row['response_percent_eligible'],
                      'quantity': 'IC50', 'derived_inhibition_percent': '', 'dose': '', 'dose_unit': '',
                      'assumption': 'Reported error belongs to fitted potency, not a dose-level response.'})
    eugenol = product(EXPAND + '/eugenol-evidence-v3', 'plant_measurements.audit.csv')
    claim('eugenol_historical_ratios', EXPAND + '/eugenol-evidence-v3', 'plant_measurements.audit.csv',
          'disposition=accepted', 'germination_ratios', sum(r['disposition'] == 'accepted' for r in eugenol),
          len(eugenol), 'one_study_one_structure', 'historical_derived_response', 'observations')
    row = next(r for r in eugenol if r['disposition'] == 'accepted')
    cells = root / 'analysis/resources/eugenol_paper_plate_cells_v1.csv'
    if sha256(cells) != row['raw_sha256']:
        raise ValueError('Tracked eugenol transcription differs from the release source')
    consumed[cells.relative_to(root).as_posix()] = sha256(cells)
    adoption = next(r for r in adopted if r['family'] == 'Eugenol'
                    and json.loads(r['original_record_json']).get('observation_id') == row['observation_id'])
    trace.append({**{k: row[k] for k in ('observation_id', 'source_locator', 'native_substance', 'full_key',
                                       'native_result_text')},
                  'source_release': row['source_study_id'], 'value': row['native_value'],
                  'relation': row['native_qualifier'], 'unit': row['native_unit'], 'error_kind': row['variance_kind'],
                  'original_release': EXPAND + '/eugenol-evidence-v3', 'original_status': row['disposition'],
                  'adopted_review_id': adoption['review_id'], 'adopted_decision': adoption['decision'],
                  'classification_evidence_id': '', 'classification_disposition': 'not_asserted_by_this_trace',
                  'scope_reason': 'Original and adopted ratio preserved; blank review decision held by strict-v2.',
                  'dose_response_eligible': 'historical_ratio_only', 'quantity': 'germination_percent',
                  'derived_inhibition_percent': row['normalized_inhibition_percent'], 'dose': row['dose'],
                  'dose_unit': row['dose_unit'], 'assumption': row['control_basis'] + '; ' + row['review_decision_reason']})
    for metric, value in [('slots', len(potency)), ('reported', sum(r['value'] != '' for r in potency)),
                          ('missing', sum(r['value'] == '' for r in potency))]:
        claim('pulegone_' + metric, EXPAND + '/pulegone-potency-v3', 'potency_audit.csv', metric,
              metric, value, len(potency), 'one_primary_study', 'author_fitted_potency', 'table cells')
    output.mkdir(parents=True, exist_ok=False)
    products = {}
    if comparisons:
        comparison_rows = product(comparisons, 'metrics.csv')
        comparison_summary = product(comparisons, 'comparison.json', json_data=True)
        for row in comparison_rows:
            metric = 'macro_f1' if row['macro_f1'] else 'MAE'
            claim('ensemble_' + row['comparison'] + '_' + row['model'], comparisons,
                  'metrics.csv', 'comparison=' + row['comparison'] + ';model=' + row['model'],
                  metric, row[metric], row['common_scored'], 'saved_common_development_folds',
                  'retrospective_equal_mean_diagnostic', 'fraction' if metric == 'macro_f1' else
                  'log10(mg/kg)' if row['comparison'] == 'rat_oral_ld50' else 'log10(mg/L)')
        write_csv(output / 'ensemble-metrics.csv', comparison_rows, list(comparison_rows[0]))
        (output / 'ensemble-comparison.json').write_text(json.dumps(comparison_summary, indent=2) + '\n')
        for name in ('ensemble-metrics.csv', 'ensemble-comparison.json'):
            products[name] = sha256(output / name)
    for name, rows in [('models.csv', models), ('claims.csv', claims), ('trace.csv', trace)]:
        write_csv(output / name, rows, list(rows[0]))
        products[name] = sha256(output / name)
    if any(sha256(root / name) != digest for name, digest in consumed.items()):
        raise ValueError('Consumed product changed during report creation')
    result = {'schema_version': 1, 'inputs': consumed, 'products': products,
              'generator_sha256': sha256(__file__), 'models': len(models), 'claims': len(claims),
              'trace_rows': len(trace), 'status': 'development_inventory_no_qualification',
              'registry_sha256': hashlib.sha256(json.dumps(models, sort_keys=True).encode()).hexdigest()}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--data-root', type=Path, default=Path.cwd())
    parser.add_argument('--comparisons', help='Verified comparison bundle, relative to data root')
    args = parser.parse_args()
    print(json.dumps(run(args.data_root, args.output, comparisons=args.comparisons), indent=2))
