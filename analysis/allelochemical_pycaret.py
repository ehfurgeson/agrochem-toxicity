"""Export fixed Model 1 chemistry and protected folds to an isolated PyCaret environment."""

import argparse
import importlib.metadata
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from allelochemical_expansion_comparison import fixed_partitions
from allelochemical_release import dump, release, table, verify_products
from allelochemical_splits import read_targets
from allelochemical_validation import SEED, grouped_targets, source_audit
from data_sprint import read_csv
from formula import FORMULA_FEATURES
from structure import DESCRIPTORS, FINGERPRINT_SIZE, structure_features
from structure_models import feature_matrix


def feature_sets():
    fingerprint = [f'morgan_bit_{i}' for i in range(FINGERPRINT_SIZE)]
    return {
        'physicochemical': ['mw', 'logp', 'tpsa', 'hbd', 'hba', 'rotatable_bonds'],
        'descriptors': list(DESCRIPTORS), 'formula': list(FORMULA_FEATURES),
        'morgan': fingerprint, 'descriptors_morgan': [*DESCRIPTORS, *fingerprint],
        'combined': [*FORMULA_FEATURES, *DESCRIPTORS, *fingerprint],
    }


def inner_partitions(training, seed):
    y = np.array([r['model_1_target'] for r in training])
    groups = np.array([r['global_group'] for r in training])
    if any(len(set(groups[y == c])) < 3 for c in (0, 1)):
        raise ValueError('Insufficient protected inner class groups')
    result = []
    for fit, valid in StratifiedGroupKFold(3, shuffle=True, random_state=seed).split(
            np.zeros(len(y)), y, groups):
        if set(groups[fit]) & set(groups[valid]) or set(y[fit]) != {0, 1}:
            raise ValueError('Invalid protected inner partition')
        result.append({'train': fit.tolist(), 'validation': valid.tolist()})
    return result


def run(labels, evaluation, validation, output, reference=None):
    labels, evaluation, validation = map(Path, (labels, evaluation, validation))
    for directory in (labels, evaluation, validation):
        verify_products(directory)
    targets = read_targets(labels / 'compound_labels.csv')
    targets = grouped_targets(targets, source_audit(read_csv(labels / 'evidence_ledger.csv')),
                              'primary_joint')
    fold_rows = read_csv(validation / 'primary_joint_folds.csv')
    folds = {r['full_key']: int(r['fold']) for r in fold_rows}
    if len(folds) != len(fold_rows):
        raise ValueError('Duplicate frozen folds')
    parts, audit = fixed_partitions(targets, targets, folds,
                                    read_targets(evaluation / 'compound_labels.csv'))
    cohort = sorted([r for r in targets if r['model_1_target'] is not None],
                    key=lambda r: r['full_key'])
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in cohort}
    valid = [r for r in cohort if features[r['full_key']]['structure_status'] == 'valid']
    if any(features[r['full_key']]['structure_inchikey'] != r['full_key'] for r in valid):
        raise ValueError('Feature identity mismatch')
    indices = {r['full_key']: i for i, r in enumerate(valid)}
    design = []
    for fold, _, train, test in parts:
        fit = [r for r in train if r['full_key'] in indices]
        scored = [r for r in test if r['full_key'] in indices]
        if {r['global_group'] for r in fit} & {r['global_group'] for r in test}:
            raise ValueError('Outer protected-component leakage')
        design.append({'fold': fold, 'train': [indices[r['full_key']] for r in fit],
                       'test': [indices[r['full_key']] for r in scored],
                       'abstention_keys': [r['full_key'] for r in test if r['full_key'] not in indices],
                       'inner': inner_partitions(fit, SEED + fold)})
    sets = feature_sets()
    matrix = feature_matrix([features[r['full_key']] for r in valid], 'combined')
    inputs = [p / name for p in (labels, evaluation) for name in
              ('manifest.json', 'compound_labels.csv')]
    inputs += [labels / 'evidence_ledger.csv', validation / 'manifest.json',
               validation / 'primary_joint_folds.csv']
    reference_rows = []
    if reference is not None:
        reference = Path(reference)
        verify_products(reference)
        inputs += [reference / 'manifest.json', reference / 'matched_predictions.csv']
        reference_rows = [r for r in read_csv(reference / 'matched_predictions.csv')
                          if r['condition'] == 'expanded_membership' and
                          r['profile'] == 'lr-combined-balanced']
    with release(output, inputs) as dest:
        np.savez_compressed(dest / 'features.npz', x=matrix,
                            y=np.array([r['model_1_target'] for r in valid], dtype=int))
        dump(dest / 'design.json', {
            'seed': SEED, 'feature_sets': sets, 'columns': sets['combined'], 'partitions': design,
            'rows': [{k: r[k] for k in ('full_key', 'global_group', 'model_1_target')} for r in valid],
            'accepted_classes': dict(Counter(r['model_1_target'] for r in cohort)),
            'fit_classes': dict(Counter(r['model_1_target'] for r in valid)),
            'feature_abstentions': len(cohort) - len(valid),
            'nonfinite_values_by_feature': {c: int(n) for c, n in
                zip(sets['combined'], np.sum(~np.isfinite(matrix), axis=0), strict=True) if n},
            'source_versions': {p: importlib.metadata.version(p) for p in
                                ('rdkit', 'scikit-learn', 'numpy')},
            'selection': 'Three protected inner folds; mean macro F1, AUROC then fixed feature order '
                         'break ties. Outer outcomes never choose features.',
            'qualification': 'NOT_RUN', 'model_2_changed': False,
        })
        table(dest / 'outer_membership_audit.csv', audit)
        table(dest / 'existing_reference_predictions.csv', reference_rows,
              list(reference_rows[0]) if reference_rows else ['full_key', 'probability'])
    return {'fit_structures': len(valid), 'feature_sets': {k: len(v) for k, v in sets.items()},
            'outer_cases': sum(len(p['test']) + len(p['abstention_keys']) for p in design),
            'scored_cases': sum(len(p['test']) for p in design)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('labels', 'evaluation', 'validation', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--reference', type=Path)
    args = parser.parse_args()
    print(run(args.labels, args.evaluation, args.validation, args.output, args.reference))
