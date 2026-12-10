"""Fixed formula-only PyCaret fits on exported protected toxicity partitions."""

import argparse
import json
import time
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from run_benchmark import digest, dump, release, table, verify
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (
    ExtraTreesClassifier,
    ExtraTreesRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    balanced_accuracy_score,
    f1_score,
    mean_absolute_error,
    r2_score,
    roc_auc_score,
)
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, SVR, LinearSVC, LinearSVR

REGRESSORS = ('dummy', 'ridge', 'ridge_alpha10', 'forest', 'forest_sqrt', 'extra_trees',
              'svm_linear', 'svm_rbf', 'xgboost', 'lightgbm')
CLASSIFIERS = ('dummy', 'logistic', 'forest', 'forest_sqrt', 'extra_trees',
               'svm_linear', 'svm_rbf', 'knn', 'naive_bayes', 'xgboost', 'lightgbm')


def load_task(export, task_id):
    export = Path(export)
    verify(export)
    data = json.loads((export / task_id / 'design.json').read_text())
    with np.load(export / task_id / 'features.npz', allow_pickle=False) as arrays:
        x, y = arrays['x'], arrays['y']
    rows = data['rows']
    if (x.shape != (len(rows), len(data['columns'])) or len(y) != len(rows)
            or len(data['formula_columns']) != 27 or len(set(data['formula_columns'])) != 27
            or len({r['row_id'] for r in rows}) != len(rows)
            or not np.array_equal(y, [r['target'] for r in rows])
            or np.isinf(x).any() or not np.isfinite(y).all()):
        raise ValueError('Invalid matrix, formula columns, identities or targets')
    covered = defaultdict(set)
    for part in data['partitions']:
        a, b = part['train'], part['test']
        if (not a or not b or set(a) & set(b) or len(set(a)) != len(a) or len(set(b)) != len(b)
                or min(a+b) < 0 or max(a+b) >= len(rows)
                or covered[part['protocol']] & set(b)):
            raise ValueError('Invalid frozen partition or repeated evaluation cases')
        covered[part['protocol']].update(b)
        if {rows[i]['chemical_group'] for i in a} & {rows[i]['chemical_group'] for i in b}:
            raise ValueError('Protected chemical leakage')
        if part.get('protect_study') and {rows[i]['study'] for i in a} & {rows[i]['study'] for i in b}:
            raise ValueError('Protected study leakage')
    return data, x, y


class FrozenWeightPipeline(Pipeline):
    """Route fixed training weights inside sklearn, avoiding PyCaret 3.3.2 kwargs routing."""

    def __init__(self, steps, sample_weight=None):
        self.sample_weight = sample_weight
        super().__init__(steps)

    def fit(self, X, y=None, **params):
        if self.sample_weight is not None:
            if len(self.sample_weight) != len(X):
                raise ValueError('Frozen training weights differ from the training partition')
            params['model__sample_weight'] = self.sample_weight
        return super().fit(X, y, **params)


def estimator(kind, name, columns, y, seed, weights=None):
    steps = [('select', ColumnTransformer([('features', 'passthrough', columns)], remainder='drop')),
             ('impute', SimpleImputer(strategy='median', keep_empty_features=True))]
    if name in {'ridge', 'ridge_alpha10', 'logistic', 'svm_linear', 'svm_rbf', 'knn', 'naive_bayes'}:
        steps.append(('scale', StandardScaler()))
    tree = {'n_estimators': 200, 'min_samples_leaf': 5, 'random_state': seed, 'n_jobs': 1}
    if kind == 'regression':
        models = {'dummy': lambda: DummyRegressor(strategy='median'),
                  'ridge': lambda: Ridge(alpha=1), 'ridge_alpha10': lambda: Ridge(alpha=10),
                  'forest': lambda: RandomForestRegressor(max_features=1., **tree),
                  'forest_sqrt': lambda: RandomForestRegressor(max_features='sqrt', **tree),
                  'extra_trees': lambda: ExtraTreesRegressor(max_features=1., **tree),
                  'svm_linear': lambda: LinearSVR(C=1, dual='auto', max_iter=10000, random_state=seed),
                  'svm_rbf': lambda: SVR(C=1, gamma='scale', epsilon=.1)}
    else:
        tree['class_weight'] = 'balanced'
        models = {'dummy': lambda: DummyClassifier(strategy='prior'),
                  'logistic': lambda: LogisticRegression(C=1, class_weight='balanced',
                      solver='liblinear', max_iter=2000, random_state=seed),
                  'forest': lambda: RandomForestClassifier(max_features=1., **tree),
                  'forest_sqrt': lambda: RandomForestClassifier(max_features='sqrt', **tree),
                  'extra_trees': lambda: ExtraTreesClassifier(max_features='sqrt', **tree),
                  'svm_linear': lambda: LinearSVC(C=1, class_weight='balanced', dual='auto',
                                                 max_iter=10000, random_state=seed),
                  'svm_rbf': lambda: SVC(C=1, gamma='scale', class_weight='balanced', probability=False),
                  'knn': lambda: KNeighborsClassifier(n_neighbors=5, weights='distance', n_jobs=1),
                  'naive_bayes': lambda: GaussianNB(priors=np.ones(len(np.unique(y)))/len(np.unique(y)))}
    if name == 'xgboost':
        from xgboost import XGBClassifier, XGBRegressor
        options = {'n_estimators': 200, 'max_depth': 3, 'learning_rate': .05, 'subsample': .8,
                   'colsample_bytree': .8, 'reg_lambda': 1, 'random_state': seed, 'n_jobs': 1,
                   'tree_method': 'hist'}
        if kind == 'classification' and len(set(y)) == 2:
            options['scale_pos_weight'] = float(np.sum(y == 0)/np.sum(y == 1))
        model = (XGBRegressor if kind == 'regression' else XGBClassifier)(**options)
    elif name == 'lightgbm':
        from lightgbm import LGBMClassifier, LGBMRegressor
        options = {'n_estimators': 200, 'num_leaves': 15, 'learning_rate': .05,
                   'min_child_samples': 20, 'random_state': seed, 'n_jobs': 1, 'verbosity': -1,
                   'deterministic': True, 'force_col_wise': True}
        if kind == 'classification':
            options['class_weight'] = 'balanced'
        model = (LGBMRegressor if kind == 'regression' else LGBMClassifier)(**options)
    else:
        model = models[name]()
    return FrozenWeightPipeline([*steps, ('model', model)], sample_weight=weights)


def metrics(rows, kind):
    actual = np.array([r['actual'] for r in rows])
    predicted = np.array([r['predicted'] for r in rows])
    if kind == 'regression':
        return {'n': len(rows), 'mae': float(mean_absolute_error(actual, predicted)),
                'rmse': float(np.sqrt(np.mean((actual-predicted)**2))),
                'r2': float(r2_score(actual, predicted)) if len(rows)>1 else None,
                'spearman': float(spearmanr(actual, predicted).statistic)
                if len(set(predicted))>1 and len(set(actual))>1 else None}
    score = [r.get('score') for r in rows]
    return {'n': len(rows), 'macro_f1': float(f1_score(actual, predicted, average='macro', zero_division=0)),
            'balanced_accuracy': float(balanced_accuracy_score(actual, predicted)),
            'accuracy': float(np.mean(actual == predicted)),
            'auroc': float(roc_auc_score(actual, score)) if len(set(actual)) == 2
            and all(s is not None for s in score) else None}


def run_task(export, output, task_id, names=None):
    data, x, y = load_task(export, task_id)
    kind = data['kind']
    models = tuple(names) if names else (REGRESSORS if kind == 'regression' else CLASSIFIERS)
    if names is None and data['condition'] == 'legacy' and kind == 'regression':
        models = ('dummy', 'ridge', 'ridge_alpha10', 'forest', 'forest_sqrt')
    output = Path(output) / task_id
    if output.exists():
        checkpoint = verify(output)
        if checkpoint['inputs'].get(str(Path(__file__).resolve())) != digest(Path(__file__)):
            raise ValueError('Existing checkpoint used different benchmark code')
        saved = json.loads((output / 'design.json').read_text())
        if (saved['export_manifest'] != digest(Path(export) / 'manifest.json')
                or saved['models'] != list(models)):
            raise ValueError('Existing checkpoint used a different export')
        return task_id, 'reused'
    from pycaret.classification import ClassificationExperiment
    from pycaret.regression import RegressionExperiment
    seed = 20261117 if data['endpoint'].startswith('rat_oral') else 20261112
    frame = pd.DataFrame(x, columns=data['columns'], index=[r['row_id'] for r in data['rows']])
    frame['target'] = y.astype(int) if kind == 'classification' else y
    results, support, settings, failures = [], [], [], []
    inputs = [Path(export) / 'manifest.json', Path(export) / task_id / 'design.json',
              Path(export) / task_id / 'features.npz', Path(__file__),
              Path(__file__).with_name('run_benchmark.py'),
              Path(__file__).with_name('pyproject.toml'), Path(__file__).with_name('uv.lock')]
    with release(output, inputs) as dest:
        for part in data['partitions']:
            a, b = part['train'], part['test']
            experiment = (RegressionExperiment if kind == 'regression' else ClassificationExperiment)()
            experiment.setup(data=frame.iloc[a], test_data=frame.iloc[b], target='target',
                preprocess=False, fold=2, data_split_shuffle=False, n_jobs=1, session_id=seed,
                html=False, verbose=False, system_log=False, log_experiment=False, memory=False)
            if (list(experiment.get_config('X_train').index) != list(frame.iloc[a].index)
                    or list(experiment.get_config('X_test').index) != list(frame.iloc[b].index)
                    or not np.allclose(experiment.get_config('y_train').to_numpy(), y[a],
                                       rtol=2e-7, atol=1e-7)):
                raise ValueError('PyCaret changed frozen training/test rows or targets')
            rounding = float(np.max(np.abs(experiment.get_config('y_train').to_numpy()-y[a])))
            weights = None
            if part.get('inverse_compound_weight'):
                counts = Counter(data['rows'][i]['full_key'] for i in a)
                weights = np.array([1/counts[data['rows'][i]['full_key']] for i in a])
            conditions = [('formula', name, data['formula_columns']) for name in models]
            conditions.append(('descriptors', 'forest', data['reference_columns']))
            for representation, name, columns in conditions:
                start = time.monotonic()
                candidate = estimator(kind, name, columns, y[a], seed, weights)
                try:
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter('always')
                        fitted = experiment.create_model(candidate, cross_validation=False,
                            round=8, verbose=False)
                    test = frame.iloc[b].drop(columns='target')
                    predicted = fitted.predict(test)
                    score = np.full(len(b), np.nan)
                    if kind == 'classification' and len(set(y)) == 2:
                        if hasattr(fitted, 'predict_proba'):
                            score = fitted.predict_proba(test)[:, list(fitted.classes_).index(1)]
                            if not np.isfinite(score).all():
                                raise ValueError('Nonfinite class probabilities')
                            predicted = (score >= .5).astype(int)
                        elif hasattr(fitted, 'decision_function'):
                            score = fitted.decision_function(test)
                    if not np.isfinite(predicted).all():
                        raise ValueError('Nonfinite predictions')
                    results.extend({'task_id': task_id, 'endpoint': data['endpoint'],
                        'condition': data['condition'], 'protocol': part['protocol'], 'fold': part['fold'],
                        'kind': kind, 'representation': representation, 'model': name,
                        'row_id': data['rows'][i]['row_id'], 'full_key': data['rows'][i]['full_key'],
                        'actual': float(y[i]), 'predicted': float(predicted[j]),
                        'score': float(score[j]) if np.isfinite(score[j]) else None}
                        for j, i in enumerate(b))
                    support.append({'protocol': part['protocol'], 'fold': part['fold'],
                        'representation': representation, 'model': name, 'train_n': len(a),
                        'test_n': len(b), 'feature_count': len(columns), 'protected_overlap': 0,
                        'pycaret_training_target_max_rounding': rounding,
                        'seconds': time.monotonic()-start,
                        'warnings': '; '.join(sorted({str(w.message) for w in caught}))})
                    settings.append({'representation': representation, 'model': name,
                                     'fold': part['fold'], 'estimator': repr(candidate)})
                except (ValueError, TypeError, RuntimeError) as exc:
                    if representation == 'descriptors' or name == 'forest':
                        raise
                    failures.append({'protocol': part['protocol'], 'fold': part['fold'],
                        'representation': representation, 'model': name, 'error': repr(exc)})
                print(f'{task_id} {part["protocol"]}/{part["fold"]} {representation}/{name}', flush=True)
        grouped = defaultdict(list)
        for row in results:
            grouped[row['protocol'], row['representation'], row['model']].append(row)
        summaries = []
        for (protocol, representation, name), rows in grouped.items():
            expected = sum(len(p['test']) for p in data['partitions'] if p['protocol']==protocol)
            if len(rows) != expected:
                continue  # Keep failed/partial predictions but do not report a favorable subset.
            summaries.append({'task_id': task_id, 'endpoint': data['endpoint'],
                'condition': data['condition'], 'kind': kind, 'unit': data['unit'],
                'protocol': protocol, 'representation': representation, 'model': name,
                **metrics(rows, kind)})
        table(dest / 'predictions.csv', results); table(dest / 'metrics.csv', summaries)
        table(dest / 'support.csv', support); table(dest / 'failures.csv', failures)
        dump(dest / 'settings.json', settings)
        dump(dest / 'design.json', {'export_manifest': digest(Path(export)/'manifest.json'),
            'task_id': task_id, 'formula_columns': data['formula_columns'], 'models': list(models),
            'training_only_preprocessing': True, 'search': False, 'promotion': False,
            'svm_scores': 'Uncalibrated margins; default class decisions. Other binary models '
                          'use fixed probability threshold 0.5; no calibration or threshold search.'})
    return task_id, 'completed'


def run(export, output, tasks=None, workers=2, models=None):
    root = json.loads((Path(export)/'design.json').read_text())
    selected = tasks or root['tasks']
    if set(selected)-set(root['tasks']):
        raise ValueError('Unknown task')
    jobs = [(export, output, task, models) for task in selected]
    if workers == 1:
        return [run_task(*job) for job in jobs]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(run_task, *job) for job in jobs]
        return [f.result() for f in futures]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', type=Path); parser.add_argument('output', type=Path)
    parser.add_argument('--tasks', nargs='+'); parser.add_argument('--models', nargs='+')
    parser.add_argument('--workers', type=int, default=2)
    print(run(**vars(parser.parse_args())))
