"""Model 1 additions on frozen baseline cases, with expanded-component protection."""

import argparse
from pathlib import Path

from allelochemical_models import _fit_predict, applicability, metrics, profiles
from allelochemical_release import dump, release, table, verify_products
from allelochemical_sensitivity import CANONICAL
from allelochemical_splits import read_targets
from allelochemical_thresholds import evaluate as screening_metrics
from allelochemical_thresholds import select
from allelochemical_validation import grouped_targets, source_audit
from data_sprint import read_csv
from structure import structure_features

TARGET = 'model_1_target'


def fixed_partitions(previous, expanded, folds, evaluation=None):
    """Never move old evaluation cases to make room for new connected compounds.

    Expanded transitive chemistry/study components can join old folds. In that
    case remove linked old training cases in BOTH conditions as well as new rows.
    Protect every original fold member, including cases absent from Model 1.
    """
    old = {r['full_key']: r for r in previous}
    evaluation = previous if evaluation is None else evaluation
    reference = {r['full_key']: r for r in evaluation}
    current = {r['full_key']: r for r in expanded}
    if len(current) != len(expanded) or len(old) != len(previous):
        raise ValueError('Duplicate exact identities')
    if set(old) - set(current):
        raise ValueError('Expansion removed baseline identities')
    if len(reference) != len(evaluation) or set(reference) - set(old):
        raise ValueError('Evaluation identities must be unique and retained in the training baseline')
    previous_members = {k for k, r in old.items() if r[TARGET] is not None}
    required = {k for k, r in reference.items() if r[TARGET] is not None}
    if required - set(folds):
        raise ValueError('Missing frozen baseline folds')
    if set(folds) - set(current):
        raise ValueError('Frozen fold member missing from expansion')
    if len(set(folds.values())) < 2:
        raise ValueError('Multiple frozen folds required')
    unchanged = {k for k in required if reference[k][TARGET] == current[k][TARGET]}
    eligible = [r for r in expanded if r[TARGET] is not None]
    partitions, audit = [], []
    for fold in sorted(set(folds.values())):
        protected = {current[k]['global_group'] for k, f in folds.items() if f == fold}
        test = [current[k] for k in sorted(unchanged) if folds[k] == fold]
        train = [r for r in eligible if r['global_group'] not in protected and
                 folds.get(r['full_key']) != fold]
        baseline = [r for r in train if r['full_key'] in previous_members]
        if not test or {r[TARGET] for r in baseline} != {0, 1}:
            raise ValueError('Insufficient fixed-fold Model 1 support')
        partitions.append((fold, baseline, train, test))
        for row in eligible:
            key = row['full_key']
            audit.append({'fold': fold, 'full_key': key, 'global_group': row['global_group'],
                          'baseline_training_member': key in {r['full_key'] for r in baseline},
                          'expanded_training_member': key in {r['full_key'] for r in train},
                          'evaluation_member': key in {r['full_key'] for r in test},
                          'protected_component': row['global_group'] in protected,
                          'changed_baseline_target': key in required and key not in unchanged})
    return partitions, audit


def compare(partitions, features, configs):
    predictions, summaries, risks, rules = [], [], [], []
    # Complete the baseline first. Provisional scores never select its rule.
    for condition in ('baseline_membership', 'expanded_membership'):
        for fold, baseline, expanded, test in partitions:
            train = baseline if condition == 'baseline_membership' else expanded
            if {r['global_group'] for r in train} & {r['global_group'] for r in test}:
                raise ValueError('Expanded-component leakage')
            domain = applicability(train, test, features, TARGET)
            for profile in configs:
                _, scores = _fit_predict(train, test, features, TARGET, profile)
                predictions.extend({'condition': condition, 'profile': profile['id'],
                    'fold': fold, 'full_key': r['full_key'], 'global_group': r['global_group'],
                    'actual': r[TARGET], 'probability': scores.get(r['full_key']),
                    'train_cases': len(train), **domain[r['full_key']]} for r in test)
        for profile in configs:
            rows = [r for r in predictions if r['condition'] == condition and
                    r['profile'] == profile['id']]
            summaries.append({'condition': condition, 'profile': profile['id'], **metrics(rows)})
            if condition == 'baseline_membership':
                chosen, _ = select(rows)
                rules.append({'profile': profile['id'], 'rule': chosen})
            rule = next(r['rule'] for r in rules if r['profile'] == profile['id'])
            risks.append({'condition': condition, 'profile': profile['id'],
                          **(screening_metrics(rows, rule['threshold'], rule['domain']) if rule else
                             {'cases': len(rows), 'status': 'NO_BASELINE_SCREENING_RULE'})})
    return predictions, summaries, risks, rules


def run(previous, expanded, validation, output, configs=None, evaluation=None):
    previous, expanded, validation = map(Path, (previous, expanded, validation))
    for directory in (previous, expanded, validation):
        verify_products(directory)
    old = read_targets(previous / 'compound_labels.csv')
    if evaluation is not None:
        evaluation = Path(evaluation)
        verify_products(evaluation)
    reference = read_targets(evaluation / 'compound_labels.csv') if evaluation is not None else old
    targets = read_targets(expanded / 'compound_labels.csv')
    ledger = read_csv(expanded / 'evidence_ledger.csv')
    targets = grouped_targets(targets, source_audit(ledger), 'primary_joint')
    fold_rows = read_csv(validation / 'primary_joint_folds.csv')
    folds = {r['full_key']: int(r['fold']) for r in fold_rows}
    if len(folds) != len(fold_rows):
        raise ValueError('Duplicate frozen fold identities')
    parts, audit = fixed_partitions(old, targets, folds, reference)
    needed = {r['full_key']: r for _, baseline, train, test in parts
              for r in [*baseline, *train, *test]}
    features = {k: structure_features(r['canonical_smiles']) for k, r in needed.items()}
    for key, feature in features.items():
        if feature['structure_status'] == 'valid' and feature['structure_inchikey'] != key:
            raise ValueError('Structure identity mismatch')
    configs = configs or [p for p in profiles() if p['id'] in CANONICAL]
    inputs = [p / name for p in (previous, expanded) for name in
              ('manifest.json', 'compound_labels.csv', 'evidence_ledger.csv')]
    inputs += [validation / 'manifest.json', validation / 'primary_joint_folds.csv']
    if evaluation is not None:
        inputs += [evaluation / 'manifest.json', evaluation / 'compound_labels.csv']
    with release(output, inputs) as dest:
        predictions, summaries, risks, rules = compare(parts, features, configs)
        table(dest / 'matched_predictions.csv', predictions)
        table(dest / 'matched_metrics.csv', summaries)
        table(dest / 'baseline_rule_risk.csv', risks)
        table(dest / 'training_membership_audit.csv', audit)
        dump(dest / 'baseline_rules.json', rules)
        dump(dest / 'comparison_design.json', {
            'task': 'model_1', 'evaluation': 'Unchanged original targets and frozen original folds',
            'evaluation_labels': str(evaluation if evaluation is not None else previous),
            'protection': 'Expanded transitive primary-joint groups protect every original fold member; '
                          'linked original training rows are removed in both conditions',
            'new_compounds': 'Training only when outside all components protected for that fold',
            'profiles': configs, 'calibration': 'raw fixed profiles; no new selection or tuning',
            'screening_rule': 'Selected only on baseline OOF predictions, then fixed in expansion',
            'limits': 'Exploratory paired development. Baseline rule search bounds remain descriptive. '
                      'No automatic model promotion or Model 2 fitting.',
            'qualification': 'NOT_RUN'})
    return summaries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('previous', 'expanded', 'validation', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--include-profile', action='append', default=[],
                        choices=[p['id'] for p in profiles()],
                        help='Include an existing prespecified profile alongside the canonical seven')
    parser.add_argument('--evaluation-labels', type=Path,
                        help='Original frozen evaluation reference when previous includes training-only additions')
    args = parser.parse_args()
    configs = [p for p in profiles() if p['id'] in (*CANONICAL, *args.include_profile)]
    run(args.previous, args.expanded, args.validation, args.output, configs, args.evaluation_labels)
