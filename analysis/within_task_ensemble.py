"""Compare a prespecified equal mean with single-model saved development predictions.

This retrospective diagnostic cannot select/promote a frozen predictor or supply
independent performance. Calibrated classifier inputs must already have been
calibrated inside the original development folds. No blend weights are fitted.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss, f1_score

from bundle_access import sha256
from ensemble_review import read_csv
from plant_assay_regression import cluster_mae_interval
from release_registry import write_csv


def compare(left, right, *, classification=False):
    def index(rows):
        indexed = {r['case_id']: r for r in rows}
        if len(indexed) != len(rows):
            raise ValueError('Duplicate ensemble case')
        return indexed
    a, b = index(left), index(right)
    if not a or a.keys() != b.keys():
        raise ValueError('Ensemble comparison requires identical eligible case membership')
    output = []
    for key in sorted(a):
        if any(a[key][f] != b[key][f] for f in ('fold', 'group', 'actual', 'task', 'unit')):
            raise ValueError('Ensemble targets, folds, groups, tasks and units must agree')
        estimates = [float(r['estimate']) if r['estimate'] not in {None, ''} else None for r in (a[key], b[key])]
        if any(v is not None and (not np.isfinite(v) or classification and not 0 <= v <= 1) for v in estimates):
            raise ValueError('Invalid saved estimate')
        output.append({**a[key], 'left': estimates[0], 'right': estimates[1],
                       'mean': sum(estimates) / 2 if None not in estimates else None})
    if len({(r['task'], r['unit']) for r in output}) != 1:
        raise ValueError('Compare one task and unit at a time')
    # A saved OOF group must belong to exactly one test fold across all profiles.
    group_folds = {}
    for row in output:
        if group_folds.setdefault(row['group'], row['fold']) != row['fold']:
            raise ValueError('Protected group crosses saved OOF folds')
    common = [r for r in output if r['mean'] is not None]
    if not common:
        return {'status': 'NO_COMMON_SCORES', 'eligible': len(output), 'cases': output, 'metrics': []}
    y = np.array([float(r['actual']) for r in common])
    if not np.isfinite(y).all() or classification and not set(y).issubset({0, 1}):
        raise ValueError('Invalid observed targets')
    values = {name: np.array([r[name] for r in common]) for name in ('left', 'right', 'mean')}
    metrics = []
    for name, estimates in values.items():
        metric = {'model': name, 'eligible': len(output), 'common_scored': len(common),
                  'coverage': len(common) / len(output), 'MAE': float(abs(estimates - y).mean()),
                  'bias': float((estimates - y).mean())}
        if classification:
            negatives = estimates < .5
            metric.update(macro_f1=float(f1_score(y, estimates >= .5, average='macro', zero_division=0)),
                          pr_auc=float(average_precision_score(y, estimates)),
                          brier=float(brier_score_loss(y, estimates)),
                          positive_recall_all_eligible=float(((estimates >= .5) & (y == 1)).sum()
                                                             / sum(float(r['actual']) == 1 for r in output))
                          if any(float(r['actual']) == 1 for r in output) else None,
                          screen_negatives=int(negatives.sum()),
                          false_omissions=int((negatives & (y == 1)).sum()))
        metrics.append(metric)
    residuals = [values[name] - y for name in ('left', 'right')]
    correlation = (float(np.corrcoef(residuals)[0, 1])
                   if all(np.std(r) > 0 for r in residuals) and len(common) > 1 else None)
    groups = np.array([r['group'] for r in common])
    intervals = {name: cluster_mae_interval(y, values[name], values['mean'], groups)
                 for name in ('left', 'right')} if len(set(groups)) >= 2 else None
    if intervals:
        for interval in intervals.values():
            interval['resampled_groups'] = interval.pop('chemical_clusters')
    return {'status': 'RETROSPECTIVE_DEVELOPMENT_NOT_PROMOTED', 'eligible': len(output),
            'common_scored': len(common), 'residual_pearson': correlation,
            'mean_minus_single_MAE': intervals,
            'cases': output, 'metrics': metrics,
            'limits': 'Common scored cases; missing inputs abstain. Fixed 0.5 classifier diagnostic. '
                      'Conditional group intervals do not include refitting or model-selection uncertainty. '
                      'No independent qualification or fitted blend weights.'}


def run(config, root, output):
    root, output, config = Path(root), Path(output), Path(config)
    settings = json.loads(config.read_text())
    summaries, all_cases, all_metrics, inputs = {}, [], [], {str(config.resolve()): sha256(config)}
    for path in (Path(__file__), Path(__file__).with_name('plant_assay_regression.py'),
                 Path(__file__).with_name('release_registry.py'),
                 Path(__file__).with_name('uv.lock'), Path(__file__).resolve().parents[1] / 'pipeline/uv.lock'):
        inputs[str(path.resolve())] = sha256(path)
    for task in settings:
        path = root / task['table']
        manifest_path = path.parent / 'manifest.json'
        # Classifier per-task tables are products of their parent bundle manifest.
        if not manifest_path.exists():
            manifest_path = path.parent.parent / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        product_name = path.relative_to(manifest_path.parent).as_posix()
        if manifest['products'][product_name] != sha256(path):
            raise ValueError('Saved prediction product hash mismatch')
        inputs[str(path.resolve())] = sha256(path)
        inputs[str(manifest_path.resolve())] = sha256(manifest_path)
        rows = read_csv(path)
        sides = []
        for profile in task['profiles']:
            selected = [r for r in rows if all(r[k] == v for k, v in task.get('filter', {}).items())
                        and r['profile'] == profile]
            sides.append([{**{out: r[source] for out, source in task['fields'].items()},
                           'task': task['id'], 'unit': task['unit']} for r in selected])
        result = compare(*sides, classification=task['classification'])
        all_cases.extend(dict(r, comparison=task['id']) for r in result.pop('cases'))
        all_metrics.extend(dict(r, comparison=task['id']) for r in result.pop('metrics'))
        summaries[task['id']] = {**result, 'profiles': task['profiles']}
    if any(sha256(p) != d for p, d in inputs.items()):
        raise ValueError('Input changed during ensemble comparison')
    output.mkdir(parents=True, exist_ok=False)
    for name, rows in [('paired_cases.csv', all_cases), ('metrics.csv', all_metrics)]:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        write_csv(output / name, rows, fields)
    (output / 'comparison.json').write_text(json.dumps(summaries, indent=2, allow_nan=False) + '\n')
    manifest = {'schema_version': 1, 'inputs': inputs,
                'products': {p.name: sha256(p) for p in output.iterdir()},
                'status': 'RETROSPECTIVE_DEVELOPMENT_NOT_PROMOTED'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return summaries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--data-root', type=Path, default=Path.cwd())
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.data_root, args.output), indent=2, allow_nan=False))
