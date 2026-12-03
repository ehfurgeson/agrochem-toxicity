"""Compare added training membership on common unchanged evaluation targets."""

import argparse
from pathlib import Path

from allelochemical_models import _fit_predict, applicability, metrics, profiles
from allelochemical_release import dump, release, table, verify_products
from allelochemical_sensitivity import CANONICAL
from allelochemical_splits import read_targets
from allelochemical_thresholds import select
from data_sprint import read_csv
from structure import structure_features


def run(previous, expanded, validation, output, configs=None):
    previous, expanded, validation = map(Path, (previous, expanded, validation))
    for path in (previous, expanded, validation):
        verify_products(path)
    old = {r['full_key']: r for r in read_targets(previous / 'compound_labels.csv')}
    targets = read_targets(expanded / 'compound_labels.csv')
    groups = {r['full_key']: r['global_group'] for r in read_csv(validation / 'primary_joint_groups.csv')}
    folds = {r['full_key']: int(r['fold']) for r in read_csv(validation / 'primary_joint_folds.csv')}
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in targets}
    configs = configs or [p for p in profiles() if p['id'] in CANONICAL]
    predictions, summaries, risks = [], [], []
    for task in ('model_1', 'model_2'):
        target = task + '_target'
        rows = [{**r, 'global_group': groups[r['full_key']], 'fold': folds[r['full_key']]}
                for r in targets if r[target] is not None]
        old_keys = {key for key, r in old.items() if r[target] is not None}
        shared = {r['full_key'] for r in rows if r['full_key'] in old_keys and
                  r[target] == old[r['full_key']][target]}
        for fold in range(5):
            train = [r for r in rows if r['fold'] != fold]
            test = [r for r in rows if r['fold'] == fold and r['full_key'] in shared]
            for membership in ('previous_membership_corrected_labels', 'expanded_membership'):
                training = train if membership == 'expanded_membership' else [r for r in train if r['full_key'] in old_keys]
                if {r['global_group'] for r in training} & {r['global_group'] for r in test}:
                    raise ValueError('Comparison group leakage')
                domain = applicability(training, test, features, target)
                for profile in configs:
                    _, scores = _fit_predict(training, test, features, target, profile)
                    predictions.extend({'task': task, 'membership': membership, 'profile': profile['id'],
                        'fold': fold, 'full_key': r['full_key'], 'global_group': r['global_group'],
                        'actual': r[target], 'probability': scores.get(r['full_key']),
                        'train_cases': len(training), **domain[r['full_key']]} for r in test)
        for profile in configs:
            for membership in ('previous_membership_corrected_labels', 'expanded_membership'):
                subset = [r for r in predictions if r['task'] == task and r['profile'] == profile['id']
                          and r['membership'] == membership]
                if len(subset) != len(shared) or {r['full_key'] for r in subset} != shared:
                    raise ValueError('Unmatched training-addition evaluation cohort')
                summaries.append({'task': task, 'profile': profile['id'], 'membership': membership,
                                  **metrics(subset)})
                _, candidates = select(subset)
                risks.extend({'task': task, 'profile': profile['id'], 'membership': membership, **r}
                             for r in candidates)
    with release(output, [p / 'manifest.json' for p in (previous, expanded, validation)] +
                 [previous / 'compound_labels.csv', expanded / 'compound_labels.csv',
                  validation / 'primary_joint_groups.csv', validation / 'primary_joint_folds.csv']) as dest:
        table(dest / 'matched_predictions.csv', predictions)
        table(dest / 'matched_metrics.csv', summaries)
        table(dest / 'matched_risk_coverage.csv', risks)
        dump(dest / 'comparison_design.json', {
            'estimand': 'Added training membership on shared evaluation cases with unchanged reference labels',
            'protection': 'Identical expanded global chemistry/study groups and outer folds for both conditions',
            'labels': 'Both training conditions use corrected current labels. Changed reference cases are excluded '
                      'from evaluation, not silently counted as errors under old targets.',
            'scope': 'Fixed canonical profiles; no model selection or calibration. Exploratory development, '
                     'not independent qualification. Full expanded cohort results are separate.',
            'qualification': 'NOT_RUN'})
    return summaries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('previous', 'expanded', 'validation', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.previous, args.expanded, args.validation, args.output)
