"""Compare fixed continuous oral models on the existing frozen-A chemical folds."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import rdFingerprintGenerator
from scipy.sparse import csr_matrix
from sklearn import __version__ as sklearn_version
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data_sprint import read_csv, sha256, write_csv
from evidence_models import merged_groups, regression_metrics
from evidence_release import FEATURES
from plant_assay_regression import cluster_mae_interval
from sprint_report import verify_bundle

ALPHA = 10.0
FOLDS = 5
GENERATOR = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048, includeChirality=True)
REFERENCE_PROFILES = {'median': 'stored_median', 'ridge': 'stored_descriptor_ridge_alpha1',
                      'forest': 'stored_descriptor_forest'}


def align_reference(cohort, universe, memberships, predictions):
    """Reject changed targets, partial cohorts and protected chemical-group leakage."""
    keys = [r['full_key'] for r in cohort]
    if not keys or len(set(keys)) != len(keys):
        raise ValueError('A nonempty unique frozen-A cohort is required')
    universe_keys = [r['full_key'] for r in universe]
    member_keys = [r['full_key'] for r in memberships]
    if (len(set(universe_keys)) != len(universe_keys) or len(set(member_keys)) != len(member_keys)
            or set(universe_keys) != set(member_keys) or not set(keys) <= set(universe_keys)):
        raise ValueError('Reference memberships must cover the complete shared chemical universe')
    by_key = {r['full_key']: r for r in memberships}
    folds = np.array([int(by_key[r['full_key']]['fold']) for r in universe])
    if set(folds) != set(range(FOLDS)):
        raise ValueError('The reference must contain the existing five folds')
    groups = merged_groups(universe)
    if any(len(set(folds[groups == group])) != 1 for group in set(groups)):
        raise ValueError('Reference split leaks a connected chemical group')
    # Also recheck the frozen cohort's own structure metadata against that universe.
    wider = {r['full_key']: r for r in universe}
    for row in cohort:
        if any(row[k] != wider[row['full_key']][k] for k in ('connectivity', 'scaffold', 'smiles')):
            raise ValueError('Frozen-A chemical identity differs from the shared universe')
    targets = np.array([float(r['target_log10_mg_kg']) for r in cohort])
    if not np.isfinite(targets).all():
        raise ValueError('Only finite exact frozen-A targets are supported')
    reference = {}
    for old, name in REFERENCE_PROFILES.items():
        rows = [r for r in predictions if r['scenario'] == 'frozen_A'
                and r['task'] == 'regression' and r['evaluation_stratum'] == 'frozen_A'
                and r['profile'] == old]
        indexed = {r['full_key']: r for r in rows}
        if len(rows) != len(keys) or set(indexed) != set(keys):
            raise ValueError('Every reference model must predict the same frozen-A cases once')
        for row, observed in zip(cohort, targets, strict=True):
            prediction = indexed[row['full_key']]
            if (float(prediction['observed']) != observed
                    or int(prediction['fold']) != int(by_key[row['full_key']]['fold'])
                    or not math.isfinite(float(prediction['predicted']))):
                raise ValueError('Reference target or fold mismatch, or nonfinite prediction')
        reference[name] = np.array([float(indexed[k]['predicted']) for k in keys])
    universe_group = dict(zip(universe_keys, groups, strict=True))
    return (np.array([int(by_key[k]['fold']) for k in keys]),
            np.array([universe_group[k] for k in keys]), targets, reference)


def features(cohort):
    fingerprints = []
    for row in cohort:
        mol = Chem.MolFromSmiles(row['smiles'])
        if (mol is None or len(Chem.GetMolFrags(mol)) != 1
                or Chem.MolToInchiKey(mol) != row['full_key']):
            raise ValueError('Fingerprint input must match its exact single-structure key')
        fingerprints.append(GENERATOR.GetFingerprint(mol))
    morgan = csr_matrix(np.array([fp.ToList() for fp in fingerprints], dtype=np.float64))
    descriptors = np.array([[float(row[f]) for f in FEATURES] for row in cohort])
    if not np.isfinite(descriptors).all():
        raise ValueError('Descriptor inputs must be finite')
    return descriptors, morgan, fingerprints


def evaluate(cohort, folds, groups, targets, reference):
    descriptors, morgan, fingerprints = features(cohort)
    predictions = {**reference, 'descriptor_ridge_alpha10': np.full(len(cohort), np.nan),
                   'morgan_ridge_alpha10': np.full(len(cohort), np.nan)}
    weights, support = [], []
    similarity = np.full(len(cohort), np.nan)
    for fold in range(FOLDS):
        train, test = np.flatnonzero(folds != fold), np.flatnonzero(folds == fold)
        if not len(train) or not len(test) or set(groups[train]) & set(groups[test]):
            raise ValueError('Empty fold or chemical-group leakage')
        support.append({'fold': fold, 'train_n': len(train), 'test_n': len(test),
                        'train_chemical_groups': len(set(groups[train])),
                        'test_chemical_groups': len(set(groups[test]))})
        models = {
            'descriptor_ridge_alpha10': (make_pipeline(StandardScaler(), Ridge(alpha=ALPHA)),
                                         descriptors, FEATURES),
            'morgan_ridge_alpha10': (Ridge(alpha=ALPHA, solver='lsqr', tol=1e-6), morgan,
                                    [f'hashed_bit_{i}' for i in range(2048)]),
        }
        for name, (model, matrix, names) in models.items():
            model.fit(matrix[train], targets[train])
            predictions[name][test] = model.predict(matrix[test])
            fitted = model[-1] if hasattr(model, 'steps') else model
            weights.extend({'profile': name, 'fold': fold, 'feature': feature,
                            'weight': float(weight)}
                           for feature, weight in zip(names, fitted.coef_, strict=True))
        for i in test:
            similarity[i] = max(DataStructs.BulkTanimotoSimilarity(
                fingerprints[i], [fingerprints[j] for j in train]))
        print(f'Oral fingerprint regression fold {fold} complete', flush=True)
    if any(not np.isfinite(p).all() for p in predictions.values()):
        raise ValueError('Every profile must have one finite out-of-fold prediction per compound')
    metrics = [{'profile': name, 'n': len(targets), **regression_metrics(targets, pred)}
               for name, pred in predictions.items()]
    intervals = [{'profile': 'morgan_ridge_alpha10', 'baseline': name,
                  **cluster_mae_interval(targets, baseline, predictions['morgan_ridge_alpha10'], groups)}
                 for name, baseline in predictions.items() if name != 'morgan_ridge_alpha10']
    fold_metrics = [{'profile': name, 'fold': fold, 'n': int(np.sum(folds == fold)),
                     **regression_metrics(targets[folds == fold], pred[folds == fold])}
                    for name, pred in predictions.items() for fold in range(FOLDS)]
    records = [{'full_key': row['full_key'], 'fold': int(folds[i]), 'chemical_group': groups[i],
                'profile': name, 'observed_log10_mg_kg': targets[i], 'predicted_log10_mg_kg': pred[i],
                'nearest_training_morgan_tanimoto': similarity[i]}
               for name, pred in predictions.items() for i, row in enumerate(cohort)]
    return records, metrics, intervals, weights, support, fold_metrics


def run(release, reference, output):
    release, reference = Path(release).resolve(), Path(reference).resolve()
    verify_bundle(release)
    verify_bundle(reference)
    inputs = {str(p): sha256(p) for p in (
        release / 'manifest.json', reference / 'manifest.json',
        release / 'frozen_A_compounds.csv', release / 'all_accepted_classification_compounds.csv',
        reference / 'split_membership.csv', reference / 'predictions.csv')}
    for name in ('oral_fingerprint_regression.py', 'evidence_models.py', 'evidence_release.py',
                 'collect_evidence_sources.py', 'plant_assay_regression.py', 'data_sprint.py',
                 'sprint_report.py', 'uv.lock'):
        path = Path(__file__).with_name(name).resolve()
        inputs[str(path)] = sha256(path)
    cohort = sorted(read_csv(release / 'frozen_A_compounds.csv'), key=lambda r: r['full_key'])
    args = align_reference(cohort, read_csv(release / 'all_accepted_classification_compounds.csv'),
                           read_csv(reference / 'split_membership.csv'),
                           read_csv(reference / 'predictions.csv'))
    # Validate all reference inputs before reserving a new immutable output destination.
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    products = evaluate(cohort, *args)
    for name, records in zip(('predictions', 'metrics', 'paired_intervals', 'weights', 'support',
                              'fold_metrics'),
                             products, strict=True):
        write_csv(output / f'{name}.csv', records, list(records[0]))
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Oral experiment input changed; no completion manifest written')
    manifest = {
        'status': 'exploratory_chemical_holdout_only', 'inputs': inputs,
        'configuration': {'ridge_alpha': ALPHA, 'morgan_radius': 2, 'morgan_bits': 2048,
                          'include_chirality': True, 'fingerprint_solver': 'lsqr',
                          'fingerprint_solver_tolerance': 1e-6, 'folds': FOLDS,
                          'rdkit': rdBase.rdkitVersion, 'sklearn': sklearn_version},
        'cohort_n': len(cohort), 'training_policy': 'Frozen A only; no source expansion or tuning',
        'limits': 'Existing previously evaluated chemical folds, not untouched studies. '
                  'Related descriptor and fingerprint ridge fits are not independent evidence votes. '
                  'Group intervals condition on these predictions; no retraining or multiplicity '
                  'adjustment. Hashed bit weights have collisions and are not causal attribution. '
                  'No calibration, screening threshold, candidate scoring or model promotion.',
        'products': {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()},
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return products[1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', required=True, type=Path)
    parser.add_argument('--reference', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.reference, args.output), indent=2))
