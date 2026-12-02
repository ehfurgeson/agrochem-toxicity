"""Development policy sensitivity and preserved full-source transfer stress."""

import argparse
import json
from collections import Counter
from pathlib import Path

from allelochemical_models import _fit_predict, applicability, evaluate, metrics, profiles
from allelochemical_release import dump, release, table, verify_products
from allelochemical_splits import read_targets
from allelochemical_validation import grouped_targets, source_audit
from data_sprint import read_csv
from structure import structure_features

CANONICAL = ('prior', 'lr-descriptors-C1', 'lr-morgan-C1', 'lr-combined-C1',
             'rf-descriptors-leaf3', 'rf-morgan-leaf3', 'tanimoto-k3')


def policy_cohort(targets, task, experiment):
    target = task + '_target'
    result = []
    for original in targets:
        row = dict(original)
        tiers = set(row['supported_evidence_tiers'])
        actual = row[task + '_permissive_target'] if experiment == 'P1_P2_P3' else row[target]
        if actual is None:
            continue
        if actual == 1 and experiment == 'P1_only' and 'P1' not in tiers:
            continue
        if actual == 1 and experiment == 'primary_response_positive' and 'P2' not in tiers:
            continue
        if actual == 0 and experiment == 'N2_only' and 'N2' not in tiers:
            continue
        if actual == 0 and experiment == 'N3_only' and 'N3' not in tiers:
            continue
        row[target] = actual
        result.append(row)
    return result


def run(labels, validation, output):
    labels, validation = Path(labels), Path(validation)
    verify_products(labels)
    verify_products(validation)
    targets = read_targets(labels / 'compound_labels.csv')
    ledger = read_csv(labels / 'evidence_ledger.csv')
    audit = source_audit(ledger)
    primary = {r['full_key']: r['global_group'] for r in grouped_targets(targets, audit, 'primary_joint')}
    full = {r['full_key']: r['global_group'] for r in grouped_targets(targets, audit, 'all_sources')}
    folds = {r['full_key']: int(r['fold']) for r in read_csv(validation / 'primary_joint_folds.csv')}
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in targets}
    configs = [p for p in profiles() if p['id'] in CANONICAL]
    results, policy_metrics, transfer_metrics, transfer_predictions = [], [], [], []
    with release(output, [labels / 'manifest.json', labels / 'compound_labels.csv',
                          labels / 'evidence_ledger.csv', validation / 'manifest.json',
                          validation / 'primary_joint_folds.csv']) as dest:
        for task in ('model_1', 'model_2'):
            target = task + '_target'
            for experiment in ('P1_P2', 'P1_only', 'P1_P2_P3', 'N2_only', 'N3_only', 'primary_response_positive'):
                if task == 'model_1' and experiment in ('N2_only', 'N3_only'):
                    continue
                cohort = policy_cohort(targets, task, experiment)
                # New permissive-only positives not already in the main union
                # receive their existing protected component's fold, never a new
                # independent random assignment. If unavailable, report deficit.
                group_fold = {primary[key]: fold for key, fold in folds.items()}
                missing = [r for r in cohort if primary[r['full_key']] not in group_fold]
                rows = [{**r, 'global_group': primary[r['full_key']],
                         'fold': group_fold.get(primary[r['full_key']])} for r in cohort]
                counts = {str(c): sum(r[target] == c for r in rows) for c in (0, 1)}
                group_counts = {str(c): len({r['global_group'] for r in rows if r[target] == c}) for c in (0, 1)}
                supported = not missing and min(group_counts.values()) >= 5 and all(
                    {r[target] for r in rows if (r['fold'] == fold) == held} == {0, 1}
                    for fold in range(5) for held in (True, False))
                result = {'task': task, 'experiment': experiment, 'class_counts': counts,
                          'class_group_counts': group_counts, 'new_groups_without_main_fold': len(missing),
                          'evidence_composition': dict(Counter(t for r in rows for t in r['supported_evidence_tiers'])),
                          'target_overlap_main': sum(r[target] == next(t[target] for t in targets
                                                    if t['full_key'] == r['full_key']) for r in rows),
                          'status': 'EXPLORATORY_DEVELOPMENT' if supported else 'INSUFFICIENT_GROUP_SUPPORT',
                          'interpretation': 'Policy-specific cohorts differ; score differences are not controlled model improvements',
                          'qualification_status': 'NOT_RUN'}
                results.append(result)
                if supported and experiment != 'P1_P2':
                    preds, summary, curves, _, _ = evaluate(rows, features, target, configs, nested=False)
                    table(dest / f'{task}_{experiment}_predictions.csv', preds)
                    table(dest / f'{task}_{experiment}_risk_coverage.csv', curves)
                    policy_metrics.extend({'task': task, 'experiment': experiment, **r} for r in summary)
            # Stress the exact old graph instead of dropping a secondary edge and
            # suppressing the consequence. Each positive-bearing component is held
            # out in its entirety; no tuning, no calibration, no five-fold claim.
            eligible = [r for r in targets if r[target] is not None]
            positive_groups = sorted({full[r['full_key']] for r in eligible if r[target] == 1})
            for group in positive_groups:
                train = [r for r in eligible if full[r['full_key']] != group]
                test = [r for r in eligible if full[r['full_key']] == group]
                domain = applicability(train, test, features, target)
                for config in configs:
                    if {r[target] for r in train if features[r['full_key']]['structure_status'] == 'valid'} != {0, 1}:
                        transfer_metrics.append({'task': task, 'group': group, 'profile': config['id'],
                                                 'status': 'INSUFFICIENT_TRAINING_CLASS'})
                        continue
                    _, probabilities = _fit_predict(train, test, features, target, config)
                    predictions = [{'task': task, 'group': group, 'profile': config['id'],
                                    'full_key': r['full_key'], 'global_group': group,
                                    'actual': r[target], 'probability': probabilities.get(r['full_key']),
                                    **domain[r['full_key']]} for r in test]
                    transfer_predictions.extend(predictions)
                    transfer_metrics.append({'task': task, 'group': group, 'profile': config['id'],
                                             'status': 'EXPLORATORY_SOURCE_COMPONENT_HOLDOUT',
                                             'train_positives': sum(r[target] == 1 for r in train),
                                             'test_positives': sum(r[target] == 1 for r in test),
                                             **metrics(predictions)})
        table(dest / 'policy_support.csv', results)
        table(dest / 'policy_metrics.csv', policy_metrics)
        table(dest / 'all_source_transfer_metrics.csv', transfer_metrics)
        table(dest / 'all_source_transfer_predictions.csv', transfer_predictions)
        dump(dest / 'sensitivity_limits.json', {
            'all_primary_evidence_only': 'NOT_ESTABLISHED: P2 verifies primary response, but natural-occurrence '
                                         'support may use secondary documentation. Do not relabel this as '
                                         'entirely primary-source evidence.',
            'common_subset_comparison': 'Matched fixed-profile comparisons within each policy; cross-policy '
                                        'scores remain incomparable without common cohorts. See primary '
                                        'OOF domain diagnostics for matched chemically overlapping cases.',
            'all_sources': 'Only positive-bearing components are transfer-stressed; not whole-population '
                           'coverage and not independent qualification. Single-class test metrics retain null AUROC.',
            'qualification': 'NOT_RUN', 'main_policy_changed': False})
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('labels', 'validation', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.labels, args.validation, args.output), indent=2))
