"""Nested grouped development of exactly two structure-only membership tasks."""

import argparse
import hashlib
import json
import pickle
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import logit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from allelochemical_release import dump, release, table, verify_products
from allelochemical_splits import read_targets
from allelochemical_thresholds import select
from allelochemical_validation import SEED
from data_sprint import read_csv, sha256
from formula import FORMULA_FEATURES
from structure import DESCRIPTORS, structure_features
from structure_models import feature_matrix

TASKS = ('model_1', 'model_2')


def profiles():
    result = [{'id': 'prior', 'family': 'prior', 'features': 'descriptors', 'complexity': 0}]
    for representation in ('descriptors', 'morgan', 'combined'):
        for c in (.1, 1., 10.):
            result.append({'id': f'lr-{representation}-C{c:g}', 'family': 'logistic',
                           'features': representation, 'C': c, 'class_weight': None,
                           'complexity': 1 if representation == 'descriptors' else 3})
    for representation in ('descriptors', 'morgan'):
        for leaf in (1, 3):
            result.append({'id': f'rf-{representation}-leaf{leaf}', 'family': 'forest',
                           'features': representation, 'min_samples_leaf': leaf,
                           'complexity': 5})
    for k in (1, 3, 5, 10):
        result.append({'id': f'tanimoto-k{k}', 'family': 'nearest_neighbor', 'features': 'morgan',
                       'k': k, 'complexity': 2})
    for representation in ('descriptors', 'combined'):
        result.append({'id': f'lr-{representation}-balanced', 'family': 'logistic',
                       'features': representation, 'C': 1., 'class_weight': 'balanced',
                       'complexity': 3})
    return result


class TanimotoClassifier(ClassifierMixin, BaseEstimator):
    def __init__(self, k=3):
        self.k = k

    def fit(self, x, y):
        self.x_ = np.asarray(x, dtype=bool)
        self.y_ = np.asarray(y, dtype=int)
        self.classes_ = np.array([0, 1])
        return self

    def predict_proba(self, x):
        distances = cdist(np.asarray(x, dtype=bool), self.x_, metric='jaccard')
        order = np.argsort(distances, axis=1, kind='stable')[:, :min(self.k, len(self.y_))]
        p = self.y_[order].mean(axis=1)
        return np.column_stack([1 - p, p])


def estimator(profile):
    if profile['family'] == 'nearest_neighbor':
        return TanimotoClassifier(profile['k'])
    classifier = DummyClassifier(strategy='prior') if profile['family'] == 'prior' else (
        RandomForestClassifier(n_estimators=300, min_samples_leaf=profile['min_samples_leaf'],
                               max_features='sqrt', random_state=SEED, n_jobs=1)
        if profile['family'] == 'forest' else
        LogisticRegression(C=profile['C'], class_weight=profile.get('class_weight'),
                           solver='liblinear', max_iter=2000, random_state=SEED))
    return make_pipeline(SimpleImputer(strategy='median', keep_empty_features=True),
                         StandardScaler(), classifier)


def calibration_fit(probabilities, labels):
    x = logit(np.clip(probabilities, 1e-6, 1 - 1e-6)).reshape(-1, 1)
    return LogisticRegression(C=1e6, solver='lbfgs', max_iter=2000, random_state=SEED).fit(x, labels)


def calibrated(mapping, p):
    return mapping.predict_proba(logit(np.clip(p, 1e-6, 1 - 1e-6)).reshape(-1, 1))[:, 1]


def metrics(rows, score='probability'):
    valid = [r for r in rows if r.get(score) is not None and r.get('actual') is not None]
    if not valid:
        return {'cases': len(rows), 'scored': 0}
    y, p = np.array([r['actual'] for r in valid]), np.array([r[score] for r in valid])
    predicted = p >= .5
    result = {'cases': len(rows), 'scored': len(valid), 'macro_f1': float(f1_score(y, predicted,
              average='macro', labels=[0, 1], zero_division=0)) if len(set(y)) == 2 else None,
              'precision': float(precision_score(y, predicted, zero_division=0)),
              'recall': float(recall_score(y, predicted, zero_division=0)),
              'balanced_accuracy': float(balanced_accuracy_score(y, predicted)) if len(set(y)) == 2 else None,
              'auroc': float(roc_auc_score(y, p)) if len(set(y)) == 2 else None,
              'auprc': float(average_precision_score(y, p)) if len(set(y)) == 2 else None,
              'brier': float(brier_score_loss(y, p)), 'log_loss': float(log_loss(y, p, labels=[0, 1])),
              'confusion': confusion_matrix(y, predicted, labels=[0, 1]).tolist()}
    return result


def representatives(rows):
    chosen = {}
    for row in rows:
        key = hashlib.sha256((str(SEED) + ':' + row['full_key']).encode()).hexdigest()
        group = row['global_group']
        if group not in chosen or key < chosen[group][0]:
            chosen[group] = (key, row)
    return [chosen[g][1] for g in sorted(chosen)]


def applicability(train, test, features, target):
    valid_train = [r for r in train if features[r['full_key']]['structure_status'] == 'valid']
    train_fp = np.array([features[r['full_key']]['fingerprint'] for r in valid_train], dtype=bool)
    result = {}
    descriptor = np.array([[features[r['full_key']][k] for k in DESCRIPTORS] for r in valid_train])
    lower, upper = descriptor.min(axis=0), descriptor.max(axis=0)
    for row in test:
        key, f = row['full_key'], features[row['full_key']]
        if f['structure_status'] != 'valid':
            result[key] = {'similarity': None, 'feature_status': f['structure_status']}
            continue
        sim = 1 - cdist(np.array([f['fingerprint']], dtype=bool), train_fp, metric='jaccard')[0]
        nearest = int(np.argmax(sim))
        result[key] = {'similarity': float(sim[nearest]), 'nearest_training_key': valid_train[nearest]['full_key'],
                       'feature_status': 'valid', 'unseen_scaffold': f['scaffold'] not in
                       {features[r['full_key']]['scaffold'] for r in valid_train},
                       'descriptor_range_violations': int(np.sum((np.array([f[k] for k in DESCRIPTORS]) < lower) |
                                                                 (np.array([f[k] for k in DESCRIPTORS]) > upper)))}
        for c in (0, 1):
            subset = [i for i, r in enumerate(valid_train) if r[target] == c]
            best = max(subset, key=lambda i: sim[i]) if subset else None
            result[key][f'similarity_class_{c}'] = float(sim[best]) if best is not None else None
            result[key][f'nearest_class_{c}'] = valid_train[best]['full_key'] if best is not None else None
    return result


def _fit_predict(train, test, features, target, profile):
    good_train = [r for r in train if features[r['full_key']]['structure_status'] == 'valid']
    good_test = [r for r in test if features[r['full_key']]['structure_status'] == 'valid']
    if {r[target] for r in good_train} != {0, 1}:
        raise ValueError('Training split lacks both feature-supported classes')
    model = estimator(profile)
    x = feature_matrix([features[r['full_key']] for r in good_train], profile['features'])
    model.fit(x, [r[target] for r in good_train])
    probabilities = model.predict_proba(feature_matrix([features[r['full_key']] for r in good_test],
                                      profile['features']))[:, 1] if good_test else []
    return model, {r['full_key']: float(p) for r, p in zip(good_test, probabilities, strict=True)}


def candidate_rank(candidate, inner):
    rule, _ = select(representatives(inner))
    m = metrics(inner)
    # Inner decisions only; outer labels cannot choose profiles, mapping or thresholds.
    return (-(rule['selection_status'] == 'DESCRIPTIVE_BOUND_MET') if rule else 0,
            -rule['coverage'] if rule else 0, rule['observed_for'] if rule else 1,
            -m.get('auprc', 0), candidate['complexity'], candidate['id'])


def evaluate(task_rows, features, target, configs=None, nested=True):
    configs = configs or profiles()
    predictions, selection, weights = [], [], []
    fold_values = sorted({r['fold'] for r in task_rows})
    if len(fold_values) < 3:
        raise ValueError('At least three protected folds required for nested evaluation')
    for outer in fold_values:
        train = [r for r in task_rows if r['fold'] != outer]
        test = [r for r in task_rows if r['fold'] == outer]
        if {r['global_group'] for r in train} & {r['global_group'] for r in test}:
            raise ValueError('Outer group leakage')
        domain = applicability(train, test, features, target)
        inner_by_profile, outer_rows = {}, {}
        inner_splits = []
        if nested:
            for held in (v for v in fold_values if v != outer):
                inner_train = [r for r in train if r['fold'] != held]
                inner_test = [r for r in train if r['fold'] == held]
                if {r['global_group'] for r in inner_train} & {r['global_group'] for r in inner_test}:
                    raise ValueError('Inner group leakage')
                inner_splits.append((inner_train, inner_test, applicability(inner_train, inner_test, features, target)))
        for profile in configs:
            inner = []
            if nested:
                for inner_train, inner_test, domains in inner_splits:
                    _, scores = _fit_predict(inner_train, inner_test, features, target, profile)
                    inner.extend({'full_key': r['full_key'], 'global_group': r['global_group'],
                                  'actual': r[target], 'probability': scores.get(r['full_key']),
                                  **domains[r['full_key']]} for r in inner_test)
            _, scores = _fit_predict(train, test, features, target, profile)
            raw = [{'full_key': r['full_key'], 'global_group': r['global_group'], 'fold': outer,
                    'actual': r[target], 'probability': scores.get(r['full_key']),
                    **domain[r['full_key']]} for r in test]
            outer_rows[profile['id']] = raw
            predictions.extend({**r, 'profile': profile['id'], 'calibration': 'raw'} for r in raw)
            if nested:
                known = [r for r in inner if r['probability'] is not None]
                mapping = calibration_fit(np.array([r['probability'] for r in known]),
                                          [r['actual'] for r in known])
                for row in raw:
                    p = row['probability']
                    predictions.append({**row, 'profile': profile['id'], 'calibration': 'sigmoid',
                                        'probability': float(calibrated(mapping, np.array([p]))[0])
                                        if p is not None else None})
                inner_by_profile[profile['id']] = inner
        if nested:
            chosen = min(configs, key=lambda p: candidate_rank(p, inner_by_profile[p['id']]))
            rule, _ = select(representatives(inner_by_profile[chosen['id']]))
            selection.append({'fold': outer, 'profile': chosen['id'], 'rule': rule,
                              'selection_data': 'inner grouped OOF within outer training only'})
            for row in outer_rows[chosen['id']]:
                predictions.append({**row, 'profile': 'nested_selected', 'selected_profile': chosen['id'],
                                    'calibration': 'raw', 'threshold': rule['threshold'] if rule else None,
                                    'domain': rule['domain'] if rule else None})
    summaries, curves = [], []
    for profile in [p['id'] for p in configs] + (['nested_selected'] if nested else []):
        for calibration in ('raw', 'sigmoid') if profile != 'nested_selected' and nested else ('raw',):
            rows = [r for r in predictions if r['profile'] == profile and r['calibration'] == calibration]
            for weighting, subset in [('compound', rows), ('group_representative', representatives(rows))]:
                summaries.append({'profile': profile, 'calibration': calibration, 'weighting': weighting,
                                  'fold': 'pooled', **metrics(subset)})
            for fold in fold_values:
                summaries.append({'profile': profile, 'calibration': calibration, 'weighting': 'compound',
                                  'fold': str(fold), **metrics([r for r in rows if r['fold'] == fold])})
            _, rules = select(rows)
            curves.extend({'profile': profile, 'calibration': calibration, **r} for r in rules)
    return predictions, summaries, curves, selection, weights


def run(labels, validation, output, protocol='primary_joint', nested=True):
    labels, validation = Path(labels), Path(validation)
    for directory in (labels, validation):
        verify_products(directory)
    design = json.loads((validation / 'validation_design.json').read_text())
    if protocol not in design['protocols']:
        raise ValueError('Unrecognized protocol')
    targets = read_targets(labels / 'compound_labels.csv')
    group_rows = read_csv(validation / f'{protocol}_groups.csv')
    groups = {r['full_key']: r['global_group'] for r in group_rows}
    folds = {r['full_key']: int(r['fold']) for r in read_csv(validation / f'{protocol}_folds.csv')}
    if any(design['protocols'][protocol][t]['status'] != 'SUPPORTED_DEVELOPMENT' for t in TASKS):
        raise ValueError('Five-fold development support required')
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in targets}
    # Computational exact identity is checked again before any model sees a row.
    for row in targets:
        f = features[row['full_key']]
        if f['structure_status'] == 'valid' and f['structure_inchikey'] != row['full_key']:
            raise ValueError('Structure identity changed')
    inputs = [labels / 'manifest.json', labels / 'compound_labels.csv', validation / 'manifest.json',
              validation / f'{protocol}_folds.csv', validation / f'{protocol}_groups.csv',
              validation / 'validation_design.json']
    results = {}
    with release(output, inputs) as dest:
        dump(dest / 'profiles.json', profiles())
        for task in TASKS:
            target = task + '_target'
            rows = [{**r, 'global_group': groups[r['full_key']], 'fold': folds[r['full_key']]}
                    for r in targets if r[target] is not None]
            preds, summaries, curves, selected, _ = evaluate(rows, features, target, nested=nested)
            folder = dest / task
            folder.mkdir()
            table(folder / 'out_of_fold.csv', preds)
            table(folder / 'metrics.csv', summaries)
            table(folder / 'risk_coverage.csv', curves)
            dump(folder / 'nested_selection.json', selected)
            valid = [r for r in rows if features[r['full_key']]['structure_status'] == 'valid']
            results[task] = {'eligible': len(rows), 'feature_valid': len(valid),
                             'positives': sum(r[target] == 1 for r in rows),
                             'negatives': sum(r[target] == 0 for r in rows),
                             'protocol': protocol, 'nested': nested,
                             'qualification': 'NOT_RUN'}
            if nested:
                # Final candidate uses development only. Its pooled profile selection
                # performance is optimistic; nested_selected estimates the selector.
                raw = {p['id']: [r for r in preds if r['profile'] == p['id'] and r['calibration'] == 'raw']
                       for p in profiles()}
                chosen = min(profiles(), key=lambda p: candidate_rank(p, raw[p['id']]))
                model, _ = _fit_predict(rows, [], features, target, chosen)
                known = [r for r in raw[chosen['id']] if r['probability'] is not None]
                mapping = calibration_fit(np.array([r['probability'] for r in known]),
                                          [r['actual'] for r in known])
                with (folder / 'development_candidate.pkl').open('wb') as stream:
                    pickle.dump({'model': model, 'sigmoid': mapping, 'profile': chosen,
                                 'training_keys': [r['full_key'] for r in valid]}, stream)
                if chosen['family'] == 'logistic':
                    columns = (FORMULA_FEATURES if chosen['features'] == 'combined' else []) + (
                        DESCRIPTORS if chosen['features'] != 'morgan' else []) + (
                        [f'morgan_bit_{i}' for i in range(2048)] if chosen['features'] != 'descriptors' else [])
                    coefficients = model[-1].coef_[0]
                    table(folder / 'candidate_coefficients.csv', [
                        {'feature': name, 'coefficient_scaled': float(coef),
                         'coefficient_native_feature_unit': float(coef / scale),
                         'interpretation': 'Associational membership prediction; not causal mechanism'}
                        for name, coef, scale in zip(columns, coefficients, model[-2].scale_, strict=True)])
                metadata = {'status': 'DEVELOPMENT_CANDIDATE_NOT_QUALIFIED', 'profile': chosen,
                            'training_keys': [r['full_key'] for r in valid],
                            'training_groups': sorted({r['global_group'] for r in valid}),
                            'target_policy': sorted({r['label_policy_id'] for r in rows}),
                            'fingerprint': {'radius': 2, 'bits': 2048, 'chirality': True},
                            'descriptor_features': DESCRIPTORS,
                            'feature_construction': 'structure_models.feature_matrix; combined includes maintained formula features',
                            'artifact_sha256': sha256(folder / 'development_candidate.pkl'),
                            'qualification_status': 'NOT_RUN', 'operating_rule_frozen': False,
                            'artifact_warning': 'Trusted local artifact only; never load arbitrary pickle files'}
                dump(folder / 'development_candidate.json', metadata)
                results[task]['candidate'] = chosen['id']
        import rdkit
        import sklearn
        dump(dest / 'development_summary.json', {'tasks': results, 'rdkit': rdkit.__version__,
             'sklearn': sklearn.__version__, 'seed': SEED, 'features_only': True,
             'independent_qualification': 'NOT_RUN', 'protocol': protocol,
             'limitations': ['Repository-only comparator ascertainment', 'Unknown original-study dependence remains unknown',
                            'Shared secondary documentation ascertainment bias', 'Curated-cohort class prevalence',
                            'All data used only for development; no reserved threshold-selection population',
                            'Pointwise search bounds are descriptive and not qualification guarantees']})
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('labels', 'validation', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--protocol', choices=('primary_joint', 'chemistry'), default='primary_joint')
    parser.add_argument('--no-nested', action='store_true', help='Fixed-profile raw-score diagnostic only')
    args = parser.parse_args()
    print(json.dumps(run(args.labels, args.validation, args.output, args.protocol,
                         not args.no_nested), indent=2))
