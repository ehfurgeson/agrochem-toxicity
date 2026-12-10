"""Two-stage PyCaret exploration with frozen outer and protected inner partitions."""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import platform
import shutil
import tempfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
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
from sklearn.model_selection import BaseCrossValidator
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, LinearSVC

SEED = 20261202
MODEL_NAMES = ('logistic', 'random_forest', 'extra_trees', 'xgboost', 'lightgbm',
               'svm_rbf', 'svm_linear', 'knn', 'naive_bayes', 'dummy')
ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def table(path, rows):
    rows = list(rows)
    with Path(path).open('w', newline='') as stream:
        fields = list(dict.fromkeys(k for row in rows for k in row)) or ['status']
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: json.dumps(v) if isinstance(v, (dict, list)) else v
                         for k, v in row.items()} for row in rows)


def verify(directory):
    directory = Path(directory).resolve()
    manifest = json.loads((directory / 'manifest.json').read_text())
    for name, expected in manifest['products'].items():
        path = (directory / name).resolve()
        if not path.is_relative_to(directory) or digest(path) != expected:
            raise ValueError('Benchmark input product hash mismatch')
    return manifest


@contextmanager
def release(output, inputs):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    hashes = {str(Path(p).resolve()): digest(p) for p in inputs}
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='.' + output.name + '-', dir=output.parent))
    try:
        yield stage
        if any(digest(p) != h for p, h in hashes.items()):
            raise ValueError('Benchmark input changed during run')
        dump(stage / 'manifest.json', {
            'inputs': hashes, 'python': platform.python_version(),
            'versions': {p: importlib.metadata.version(p) for p in
                         ('pycaret', 'scikit-learn', 'numpy', 'pandas', 'xgboost', 'lightgbm')},
            'products': {str(p.relative_to(stage)): digest(p) for p in stage.rglob('*') if p.is_file()},
        })
        if output.exists():
            raise FileExistsError(output)
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


class FrozenCV(BaseCrossValidator):
    def __init__(self, partitions):
        self.partitions = partitions

    def get_n_splits(self, X=None, y=None, groups=None):
        return len(self.partitions)

    def split(self, X, y=None, groups=None):
        for part in self.partitions:
            yield np.array(part['train']), np.array(part['validation'])


def load_export(directory):
    verify(directory)
    directory = Path(directory)
    design = json.loads((directory / 'design.json').read_text())
    with np.load(directory / 'features.npz', allow_pickle=False) as arrays:
        x, y = arrays['x'], arrays['y']
    rows, columns = design['rows'], design['columns']
    if (x.shape != (len(rows), len(columns)) or len(y) != len(rows) or
            len({r['full_key'] for r in rows}) != len(rows) or len(set(columns)) != len(columns) or
            any(int(value) != row['model_1_target'] for value, row in zip(y, rows, strict=True))):
        raise ValueError('Feature matrix, identity or target mismatch')
    if any(set(features) - set(columns) for features in design['feature_sets'].values()):
        raise ValueError('Unknown feature columns')
    seen = set()
    for part in design['partitions']:
        train, test = part['train'], part['test']
        if (len(set(train)) != len(train) or len(set(test)) != len(test) or
                set(train) & set(test) or set(test) & seen or
                any(i < 0 or i >= len(rows) for i in train + test) or set(y[train]) != {0, 1}):
            raise ValueError('Invalid outer membership')
        seen.update(test)
        if {rows[i]['global_group'] for i in train} & {rows[i]['global_group'] for i in test}:
            raise ValueError('Outer protected-group leakage')
        covered = []
        for inner in part['inner']:
            a, b = inner['train'], inner['validation']
            if (len(set(a)) != len(a) or len(set(b)) != len(b) or
                    set(a) & set(b) or set(a) | set(b) != set(range(len(train))) or
                    set(y[np.array(train)[a]]) != {0, 1}):
                raise ValueError('Invalid inner membership')
            if ({rows[train[i]]['global_group'] for i in a} &
                    {rows[train[i]]['global_group'] for i in b}):
                raise ValueError('Inner protected-group leakage')
            covered.extend(b)
        if sorted(covered) != list(range(len(train))):
            raise ValueError('Inner validation must partition the training set')
    return design, x, y


def pipeline(name, columns, y, inner):
    select = ColumnTransformer([('chemistry', 'passthrough', columns)], remainder='drop')
    preprocessing = [('select', select),
                     ('impute', SimpleImputer(strategy='median', keep_empty_features=True))]
    if name not in {'random_forest', 'extra_trees', 'xgboost', 'lightgbm', 'dummy'}:
        preprocessing.append(('scale', StandardScaler()))
    models = {
        'logistic': lambda: LogisticRegression(C=1, class_weight='balanced', solver='liblinear',
                                               max_iter=2000, random_state=SEED),
        'random_forest': lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
            max_features='sqrt', class_weight='balanced_subsample', random_state=SEED, n_jobs=1),
        'extra_trees': lambda: ExtraTreesClassifier(n_estimators=300, min_samples_leaf=2,
            max_features='sqrt', class_weight='balanced', random_state=SEED, n_jobs=1),
        'svm_rbf': lambda: SVC(C=1, kernel='rbf', gamma='scale', class_weight='balanced',
                               probability=False, random_state=SEED),
        'svm_linear': lambda: LinearSVC(C=1, class_weight='balanced', dual='auto',
                                        max_iter=10000, random_state=SEED),
        'knn': lambda: KNeighborsClassifier(n_neighbors=5, weights='distance', n_jobs=1),
        'naive_bayes': lambda: GaussianNB(priors=[.5, .5]),
        'dummy': lambda: DummyClassifier(strategy='prior'),
    }
    if name == 'xgboost':
        from xgboost import XGBClassifier
        model = XGBClassifier(n_estimators=200, max_depth=3, learning_rate=.05, subsample=.8,
                              colsample_bytree=.8, reg_lambda=1, eval_metric='logloss',
                              scale_pos_weight=float(np.sum(y == 0) / np.sum(y == 1)),
                              random_state=SEED, n_jobs=1, tree_method='hist')
    elif name == 'lightgbm':
        from lightgbm import LGBMClassifier
        model = LGBMClassifier(n_estimators=200, num_leaves=15, learning_rate=.05,
                               min_child_samples=20, class_weight='balanced',
                               random_state=SEED, n_jobs=1, verbosity=-1, deterministic=True,
                               force_col_wise=True)
    else:
        model = models[name]()
    result = Pipeline([*preprocessing, ('model', model)])
    if name.startswith('svm_'):
        return CalibratedClassifierCV(result, method='sigmoid', cv=list(FrozenCV(inner).split(y)),
                                      ensemble=True, n_jobs=1)
    return result


def experiment(design, x, y, part):
    from pycaret.classification import ClassificationExperiment
    train, test = part['train'], part['test']
    frame = pd.DataFrame(x, columns=design['columns'],
                         index=[r['full_key'] for r in design['rows']])
    frame['target'] = y
    exp = ClassificationExperiment()
    exp.setup(data=frame.iloc[train], test_data=frame.iloc[test], target='target',
              preprocess=False, fold_strategy=FrozenCV(part['inner']),
              data_split_shuffle=False, n_jobs=1, session_id=SEED,
              html=False, verbose=False, system_log=False, log_experiment=False, memory=False)
    exp.add_metric('macro_f1', 'Macro F1', f1_score, average='macro', zero_division=0)
    if (list(exp.get_config('X_train').index) != list(frame.iloc[train].index) or
            list(exp.get_config('X_test').index) != list(frame.iloc[test].index) or
            not np.array_equal(exp.get_config('y_train').to_numpy(), y[train])):
        raise ValueError('PyCaret changed the frozen data partition/order')
    return exp, frame.iloc[test].drop(columns='target')


def predictions(model, design, part, test, model_name, representation, strategy):
    probabilities = model.predict_proba(test)
    column = list(model.classes_).index(1)
    result = []
    for i, probability in zip(part['test'], probabilities[:, column], strict=True):
        row = design['rows'][i]
        p = float(probability)
        if not np.isfinite(p) or not 0 <= p <= 1:
            raise ValueError('Invalid predicted probability')
        result.append({**row, 'fold': part['fold'], 'actual': row['model_1_target'],
                       'model': model_name, 'representation': representation,
                       'strategy': strategy, 'probability': p})
    return result


def metrics(rows):
    actual = [r['actual'] for r in rows]
    probabilities = [r['probability'] for r in rows]
    predicted = [p >= .5 for p in probabilities]
    tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
    negatives = int(tn + fn)
    return {'scored': len(rows), 'macro_f1': float(f1_score(actual, predicted, average='macro',
                                                         zero_division=0)),
            'positive_f1': float(f1_score(actual, predicted, zero_division=0)),
            'precision': float(precision_score(actual, predicted, zero_division=0)),
            'recall': float(recall_score(actual, predicted, zero_division=0)),
            'balanced_accuracy': float(balanced_accuracy_score(actual, predicted)),
            'accuracy': float(accuracy_score(actual, predicted)),
            'auroc': float(roc_auc_score(actual, probabilities)) if len(set(actual)) == 2 else None,
            'auprc': float(average_precision_score(actual, probabilities)),
            'brier': float(brier_score_loss(actual, probabilities)),
            'log_loss': float(log_loss(actual, probabilities, labels=[0, 1])),
            'tn': int(tn), 'fp': int(fp), 'fn': int(fn), 'tp': int(tp),
            'false_omission_rate': float(fn / negatives) if negatives else None,
            'for_upper_95_descriptive': float(beta.ppf(.95, fn + 1, tn)) if tn else 1.,
            'threshold': .5}


def choose_feature(scores, order):
    return max(order, key=lambda name: (scores[name]['macro_f1'], scores[name]['auroc'],
                                        -order.index(name)))


def input_files(export):
    project = Path(__file__).parent
    return [Path(export) / name for name in ('manifest.json', 'design.json', 'features.npz')] + [
        Path(__file__), project / 'pyproject.toml', project / 'uv.lock']


def feature_stage(export, output):
    design, x, y = load_export(export)
    all_predictions, inner_results, selected = [], [], []
    with release(output, input_files(export)) as dest:
        for part in design['partitions']:
            exp, test = experiment(design, x, y, part)
            scores = {}
            for name, columns in design['feature_sets'].items():
                model = exp.create_model(pipeline('logistic', columns, y[part['train']], part['inner']),
                                         cross_validation=True, round=8, verbose=False,
                                         error_score='raise')
                grid = exp.pull()
                scores[name] = {'macro_f1': float(grid.loc['Mean', 'Macro F1']),
                                'auroc': float(grid.loc['Mean', 'AUC'])}
                for label, values in grid.iterrows():
                    inner_results.append({'outer_fold': part['fold'], 'representation': name,
                                          'inner_fold': str(label), **values.to_dict()})
                all_predictions.extend(predictions(model, design, part, test, 'logistic', name, 'fixed_features'))
                print(f'features outer={part["fold"]} {name}: inner macro F1={scores[name]["macro_f1"]:.4f}', flush=True)
            chosen = choose_feature(scores, list(design['feature_sets']))
            selected.append({'fold': part['fold'], 'representation': chosen,
                             'selection_used': 'protected inner CV only', **scores[chosen]})
        summaries = [{'representation': name, 'n_features': len(columns), **metrics([
            r for r in all_predictions if r['representation'] == name])}
            for name, columns in design['feature_sets'].items()]
        table(dest / 'predictions.csv', all_predictions)
        table(dest / 'inner_scores.csv', inner_results)
        table(dest / 'metrics.csv', summaries)
        dump(dest / 'selected_features.json', selected)
        dump(dest / 'design.json', {'stage': 'features', 'primary_metric': 'inner mean macro F1',
            'selected_features': dict(Counter(r['representation'] for r in selected)),
            'outer_metrics_used_for_selection': False, 'qualification': 'NOT_RUN',
            'limits': 'Exploratory original-cohort evaluation; previous scientific/model decisions '
                      'have already inspected these cases. No independent qualification.'})
    return summaries


def model_stage(export, feature_results, output):
    design, x, y = load_export(export)
    verify(feature_results)
    selected_path = Path(feature_results) / 'selected_features.json'
    selected = {r['fold']: r['representation'] for r in json.loads(selected_path.read_text())}
    if set(selected) != {p['fold'] for p in design['partitions']}:
        raise ValueError('Feature selection does not match the outer folds')
    feature_manifest = json.loads((Path(feature_results) / 'manifest.json').read_text())
    if feature_manifest['inputs'].get(str((Path(export) / 'manifest.json').resolve())) != digest(
            Path(export) / 'manifest.json'):
        raise ValueError('Feature stage used a different export')
    all_predictions, settings, fit_support = [], [], []
    with release(output, [*input_files(export), selected_path,
                          Path(feature_results) / 'manifest.json']) as dest:
        for part in design['partitions']:
            exp, test = experiment(design, x, y, part)
            strategies = {'nested_selected': selected[part['fold']], 'current_combined': 'combined'}
            for strategy, representation in strategies.items():
                for name in MODEL_NAMES:
                    estimator = pipeline(name, design['feature_sets'][representation],
                                         y[part['train']], part['inner'])
                    settings.append({'fold': part['fold'], 'strategy': strategy, 'model': name,
                                     'estimator': repr(estimator)})
                    model = exp.create_model(estimator, cross_validation=False, round=8, verbose=False)
                    result = predictions(model, design, part, test, name, representation, strategy)
                    all_predictions.extend(result)
                    fit_support.append({'fold': part['fold'], 'strategy': strategy, 'model': name,
                        'representation': representation, 'train': len(part['train']),
                        'train_classes': dict(Counter(int(v) for v in y[part['train']])),
                        'test': len(part['test']), 'abstentions': len(part['abstention_keys'])})
                    print(f'models outer={part["fold"]} {strategy}/{representation}/{name}', flush=True)
        summaries = [{'strategy': strategy, 'model': name, **metrics([
            r for r in all_predictions if r['strategy'] == strategy and r['model'] == name])}
            for strategy in ('nested_selected', 'current_combined') for name in MODEL_NAMES]
        table(dest / 'predictions.csv', all_predictions)
        table(dest / 'metrics.csv', summaries)
        table(dest / 'fold_metrics.csv', [{'strategy': strategy, 'model': name, 'fold': part['fold'],
            **metrics([r for r in all_predictions if r['strategy'] == strategy and
                       r['model'] == name and r['fold'] == part['fold']])}
            for strategy in ('nested_selected', 'current_combined')
            for name in MODEL_NAMES for part in design['partitions']])
        table(dest / 'fit_support.csv', fit_support)
        dump(dest / 'estimator_settings.json', settings)
        dump(dest / 'design.json', {'stage': 'models', 'models': list(MODEL_NAMES),
            'feature_choices': selected, 'model_2_changed': False, 'threshold': .5,
            'svm_calibration': 'Sigmoid calibration using the frozen protected inner partitions; '
                               'each calibrator fits its own complete preprocessing pipeline.',
            'qualification': 'NOT_RUN', 'hyperparameter_search': False,
            'limits': 'Multiple exploratory model comparisons; reporting the best observed '
                      'score is not unbiased model selection or qualification. Fixed original '
                      'cases, unequal fold sizes, no threshold tuning or model promotion.'})
    return summaries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['features', 'models'])
    parser.add_argument('export', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--feature-results', type=Path)
    args = parser.parse_args()
    if args.stage == 'features':
        result = feature_stage(args.export, args.output)
    else:
        if args.feature_results is None:
            parser.error('models requires --feature-results')
        result = model_stage(args.export, args.feature_results, args.output)
    print(json.dumps(result, indent=2))
