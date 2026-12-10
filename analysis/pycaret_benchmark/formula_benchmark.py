"""Add a fixed formula-only condition to the frozen PyCaret model comparison."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from run_benchmark import (
    MODEL_NAMES,
    digest,
    dump,
    experiment,
    input_files,
    load_export,
    metrics,
    pipeline,
    predictions,
    release,
    table,
    verify,
)


def read(path):
    with Path(path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def fit(export, output):
    design, x, y = load_export(export)
    columns = design['feature_sets']['formula']
    all_predictions, support, settings = [], [], []
    with release(output, [*input_files(export), Path(__file__)]) as dest:
        for part in design['partitions']:
            exp, test = experiment(design, x, y, part)
            for name in MODEL_NAMES:
                estimator = pipeline(name, columns, y[part['train']], part['inner'])
                settings.append({'fold': part['fold'], 'model': name, 'estimator': repr(estimator)})
                model = exp.create_model(estimator, cross_validation=False, round=8, verbose=False)
                all_predictions.extend(predictions(model, design, part, test, name, 'formula',
                                                    'fixed_formula'))
                support.append({'fold': part['fold'], 'model': name, 'n_features': len(columns),
                    'train': len(part['train']), 'test': len(part['test']),
                    'train_classes': dict(Counter(int(v) for v in y[part['train']])),
                    'abstentions': len(part['abstention_keys'])})
                print(f'formula outer={part["fold"]} {name}', flush=True)
        summaries = [{'strategy': 'fixed_formula', 'model': name, **metrics([
            r for r in all_predictions if r['model'] == name])} for name in MODEL_NAMES]
        table(dest / 'predictions.csv', all_predictions)
        table(dest / 'metrics.csv', summaries)
        table(dest / 'fold_metrics.csv', [{'model': name, 'fold': part['fold'], **metrics([
            r for r in all_predictions if r['model'] == name and r['fold'] == part['fold']])}
            for name in MODEL_NAMES for part in design['partitions']])
        table(dest / 'fit_support.csv', support)
        dump(dest / 'estimator_settings.json', settings)
        dump(dest / 'design.json', {
            'strategy': 'fixed_formula', 'feature_columns': columns,
            'models': list(MODEL_NAMES), 'model_2_changed': False,
            'hyperparameter_search': False, 'threshold': .5, 'qualification': 'NOT_RUN',
            'scope': 'User-requested follow-up after inspecting the earlier feature results. '
                     'Same frozen export, outer folds, model settings and protected SVM calibration. '
                     'Formula is fixed for every model/fold; no feature selection. Earlier '
                     'predictions and labels are unchanged. Exploratory, not independent validation.',
        })
    return summaries


def validate_predictions(rows, summaries, design, strategies):
    expected = {design['rows'][i]['full_key']: (part['fold'], design['rows'][i])
                for part in design['partitions'] for i in part['test']}
    conditions = {(strategy, name) for strategy in strategies for name in MODEL_NAMES}
    declared = {(r['strategy'], r['model']) for r in summaries}
    if len(declared) != len(summaries) or declared != conditions:
        raise ValueError('Model metrics do not cover every comparison condition exactly once')
    if {(r['strategy'], r['model']) for r in rows} != conditions:
        raise ValueError('Prediction conditions differ from the declared model conditions')
    for strategy, name in conditions:
        subset = [r for r in rows if r['strategy'] == strategy and r['model'] == name]
        if len(subset) != len(expected) or {r['full_key'] for r in subset} != set(expected):
            raise ValueError('Comparison must retain the same unique frozen evaluation keys')
        parsed = []
        for row in subset:
            fold, original = expected[row['full_key']]
            p = float(row['probability'])
            if (int(row['fold']) != fold or int(row['actual']) != original['model_1_target'] or
                    row['global_group'] != original['global_group'] or not np.isfinite(p) or
                    not 0 <= p <= 1):
                raise ValueError('Prediction identity, target, group, fold or probability mismatch')
            parsed.append({'actual': int(row['actual']), 'probability': p})
        saved = next(r for r in summaries if r['strategy'] == strategy and r['model'] == name)
        for metric, value in metrics(parsed).items():
            if value is None:
                if saved.get(metric) not in (None, ''):
                    raise ValueError('Reported metric disagrees with saved predictions')
            elif not np.isclose(float(saved[metric]), value, atol=1e-12, rtol=0):
                raise ValueError('Reported metric disagrees with saved predictions')


def chart(export, previous, formula, output):
    design, _, _ = load_export(export)
    export_hash = digest(Path(export) / 'manifest.json')
    for source in (previous, formula):
        manifest = verify(source)
        if manifest['inputs'].get(str((Path(export) / 'manifest.json').resolve())) != export_hash:
            raise ValueError('Comparison source used a different frozen feature export')
    previous, formula = Path(previous), Path(formula)
    old_metrics, new_metrics = read(previous / 'metrics.csv'), read(formula / 'metrics.csv')
    old_predictions = read(previous / 'predictions.csv')
    new_predictions = read(formula / 'predictions.csv')
    validate_predictions(old_predictions, old_metrics, design, ['nested_selected', 'current_combined'])
    validate_predictions(new_predictions, new_metrics, design, ['fixed_formula'])
    combined = old_metrics + new_metrics
    lookup = {(r['strategy'], r['model']): float(r['macro_f1']) for r in combined}
    # Preserve the preceding chart's model order so only the extra series changes.
    order = sorted(MODEL_NAMES, key=lambda name: max(lookup[s, name] for s in
                   ('nested_selected', 'current_combined')), reverse=True)
    names = {'logistic': 'Logistic regression', 'random_forest': 'Random forest',
             'extra_trees': 'Extra trees', 'xgboost': 'XGBoost', 'lightgbm': 'LightGBM',
             'svm_rbf': 'RBF SVM', 'svm_linear': 'Linear SVM', 'knn': 'Nearest neighbors',
             'naive_bayes': 'Gaussian naive Bayes', 'dummy': 'Dummy baseline'}
    inputs = [*input_files(export), Path(__file__), *[p / filename for p in (previous, formula)
              for filename in ('manifest.json', 'metrics.csv', 'predictions.csv')]]
    with release(output, inputs) as dest:
        plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
        fig, ax = plt.subplots(figsize=(11, 8.2))
        positions = np.arange(len(order))
        for strategy, offset, color, label in [
                ('nested_selected', -.25, '#0072B2', 'Features selected within training folds'),
                ('current_combined', 0, '#E69F00', 'Current combined features'),
                ('fixed_formula', .25, '#009E73', f'Formula only ({len(design["feature_sets"]["formula"])} features)')]:
            values = [lookup[strategy, name] for name in order]
            ax.barh(positions + offset, values, height=.22, color=color, label=label)
            for i, value in enumerate(values):
                ax.text(value + .005, i + offset, f'{value:.3f}', va='center', fontsize=8)
        ax.set_yticks(positions, labels=[names[name] for name in order])
        ax.invert_yaxis()
        ax.set_xlim(0, 1.06)
        ax.set_xlabel('Protected out-of-fold macro F1')
        ax.set_title('PyCaret model comparison: adding formula-only features')
        ax.grid(axis='x', alpha=.2)
        handles, labels = ax.get_legend_handles_labels()
        fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.57, .045),
                   ncol=1, frameon=False, fontsize=9)
        count = sum(len(p['test']) for p in design['partitions'])
        fig.text(.02, .015, f'{count} scored original cases; identical protected folds and model settings. '
                 'Threshold 0.5; exploratory development.', fontsize=8)
        fig.subplots_adjust(left=.22, right=.96, top=.93, bottom=.21)
        fig.savefig(dest / 'model_comparison.png', dpi=170)
        fig.savefig(dest / 'model_comparison.svg')
        plt.close(fig)
        table(dest / 'metrics.csv', combined)
        dump(dest / 'comparison_design.json', {
            'conditions': len(combined), 'models': len(MODEL_NAMES), 'scored_cases': count,
            'feature_columns': design['feature_sets']['formula'], 'matplotlib': matplotlib.__version__,
            'previous_predictions_refitted': False, 'qualification': 'NOT_RUN',
            'note': 'Earlier twenty conditions are preserved; ten fixed formula-only conditions '
                    'are added on the same evaluation keys. This requested follow-up follows '
                    'inspection of prior results; no independent validation or model promotion.',
        })
    return combined


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='command', required=True)
    fit_parser = subparsers.add_parser('fit')
    for name in ('export', 'output'):
        fit_parser.add_argument(name, type=Path)
    chart_parser = subparsers.add_parser('chart')
    for name in ('export', 'previous', 'formula', 'output'):
        chart_parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = (fit(args.export, args.output) if args.command == 'fit' else
              chart(args.export, args.previous, args.formula, args.output))
    print(json.dumps(result, indent=2))
