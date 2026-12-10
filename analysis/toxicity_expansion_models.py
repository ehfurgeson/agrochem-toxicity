"""Evaluate expanded regression cohorts on unchanged historical chemical folds."""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score

from data_sprint import read_csv, sha256, write_csv
from evidence_models import merged_groups, regression_metrics
from evidence_release import FEATURES
from toxicity_expansion import DAPHNIA, ORAL, UNITS

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / 'experiments/data_acquisition/2026-11-17-accepted-experiments'
OTHER = ROOT / 'experiments/import-expansion/other-toxicity-endpoints-v2'
IDENTITIES = ROOT / 'experiments/import-expansion/public-cohorts-v2/chemical_identity.csv'
AQUATIC = ROOT / 'experiments/allelopathy-model-evidence-2026-11-25/daphnia-transfer-v2'


def baseline(other=OTHER, accepted=ACCEPTED, identities=IDENTITIES, extra_identities=()):
    """Load saved exact targets and memberships; do not reconstruct or reshuffle folds."""
    paths = [other / 'targets.csv', other / 'held_out_predictions.csv', identities,
             accepted / 'toxicity-v2/frozen_A_compounds.csv',
             accepted / 'toxicity-models-v2/split_membership.csv']
    identity_map = {r['full_key']: r for r in read_csv(identities)
                    if r['identity_status'] == 'valid'}
    identity_map.update({r['full_key']: r for r in extra_identities})
    frozen = []
    for r in read_csv(paths[0]):
        if r['endpoint'] not in UNITS:
            continue
        chem = identity_map.get(r['full_key'])
        if chem is None:
            raise ValueError('Historical target missing structure: ' + r['full_key'])
        frozen.append({**chem, **r, 'basis': '', 'sources': 'historical_frozen',
                       'observations': r['records']})
    fold_map = {(r['endpoint'], r['full_key']): int(r['fold'])
                for r in read_csv(paths[1])}
    oral_folds = {r['full_key']: int(r['fold']) for r in read_csv(paths[4])}
    for r in read_csv(paths[3]):
        frozen.append({**r, 'endpoint': ORAL, 'target': r['target_log10_mg_kg'],
                       'basis': '', 'unit': 'mg/kg', 'sources': 'historical_frozen',
                       'observations': r['deduplicated_values']})
        fold_map[ORAL, r['full_key']] = oral_folds[r['full_key']]
    return frozen, fold_map, paths


def expand(frozen, additions):
    """Frozen target labels take precedence; additional measurements remain in evidence."""
    combined = {(r['endpoint'], r['full_key'], r.get('basis', '')): dict(r) for r in frozen}
    for row in additions:
        token = row['endpoint'], row['full_key'], row.get('basis', '')
        if token in combined:
            combined[token]['sources'] += ';' + row['sources']
        else:
            combined[token] = dict(row)
    return list(combined.values())


def protected_training(frozen, expanded, held_keys):
    """Protect transitive scaffold/connectivity groups, including new chemical bridges."""
    groups = merged_groups([*frozen, *expanded])
    reserved = {g for r, g in zip(frozen, groups[:len(frozen)], strict=True)
                if r['full_key'] in held_keys}
    indices = [i for i, group in enumerate(groups[len(frozen):]) if group not in reserved]
    if set(groups[len(frozen):][indices]) & reserved:
        raise AssertionError('Protected evaluation chemistry in training')
    return indices


def evaluate(frozen, expanded, fold_map):
    metrics, predictions, support = [], [], []
    for endpoint in sorted({r['endpoint'] for r in frozen}):
        base = [r for r in frozen if r['endpoint'] == endpoint]
        wider = [r for r in expanded if r['endpoint'] == endpoint]
        y = np.array([float(r['target']) for r in base])
        folds = np.array([fold_map[endpoint, r['full_key']] for r in base])
        old_groups = merged_groups(base)
        if any(len(set(folds[old_groups == g])) > 1 for g in set(old_groups)):
            raise ValueError('Historical fold group leakage')
        for scenario, cohort in [('baseline_reproduced', base), ('expanded', wider)]:
            held_predictions = {p: np.full(len(base), np.nan) for p in ['median', 'forest']}
            x = np.array([[float(r[f]) for f in FEATURES] for r in cohort])
            targets = np.array([float(r['target']) for r in cohort])
            test_x = np.array([[float(r[f]) for f in FEATURES] for r in base])
            if not np.isfinite(x).all() or not np.isfinite(targets).all():
                raise ValueError('Nonfinite features or targets')
            for fold in sorted(set(folds)):
                te = np.flatnonzero(folds == fold)
                train = protected_training(base, cohort, {base[i]['full_key'] for i in te})
                support.append({'endpoint': endpoint, 'scenario': scenario, 'fold': int(fold),
                                'train_n': len(train), 'test_n': len(te),
                                'protected_overlap': 0})
                if not train:
                    raise ValueError('No training chemistry after protection')
                profiles = {'median': DummyRegressor(strategy='median'),
                            'forest': RandomForestRegressor(n_estimators=200, min_samples_leaf=5,
                                                            random_state=20261117 if endpoint == ORAL else 20261112,
                                                            n_jobs=2)}
                for name, model in profiles.items():
                    model.fit(x[train], targets[train])
                    held_predictions[name][te] = model.predict(test_x[te])
            for name, pred in held_predictions.items():
                if not np.isfinite(pred).all():
                    raise AssertionError('Missing held-out predictions')
                metrics.append({'endpoint': endpoint, 'scenario': scenario, 'profile': name,
                                'n': len(base), **regression_metrics(y, pred),
                                'r2': float(r2_score(y, pred))})
                predictions.extend({'endpoint': endpoint, 'scenario': scenario, 'profile': name,
                                    'full_key': r['full_key'], 'fold': int(folds[i]),
                                    'observed': y[i], 'predicted': pred[i]}
                                   for i, r in enumerate(base))
        print(endpoint, len(base), '->', len(wider), flush=True)
    return metrics, predictions, support


def run(cohorts, output, *, train=False):
    frozen, folds, inputs = baseline(extra_identities=read_csv(cohorts))
    inputs.append(Path(cohorts))
    before = {str(p): sha256(p) for p in inputs}
    additions = [r for r in read_csv(cohorts) if r['endpoint'] != DAPHNIA]
    expanded = expand(frozen, additions)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    fields = ['endpoint', 'full_key', 'smiles', 'connectivity', 'scaffold', *FEATURES,
              'basis', 'unit', 'target', 'sources', 'observations']
    write_csv(output / 'expanded_cohorts.csv', [{k: r[k] for k in fields} for r in expanded], fields)
    inventory = []
    for endpoint in sorted({r['endpoint'] for r in frozen}):
        base = [r for r in frozen if r['endpoint'] == endpoint]
        wider = [r for r in expanded if r['endpoint'] == endpoint]
        inventory.append({'endpoint': endpoint, 'original_compounds': len(base),
                          'expanded_compounds': len(wider), 'new_compounds': len(wider)-len(base),
                          'connectivity_groups': len({r['connectivity'] for r in wider}),
                          'target_min': min(float(r['target']) for r in wider),
                          'target_max': max(float(r['target']) for r in wider),
                          'training': 'evaluated' if train else 'not_run'})
    write_csv(output / 'inventory.csv', inventory, list(inventory[0]))
    write_csv(output / 'frozen_memberships.csv', [
        {'endpoint': e, 'full_key': key, 'fold': fold} for (e, key), fold in folds.items()
        if e in UNITS], ['endpoint', 'full_key', 'fold'])
    if train:
        for name, rows in zip(['metrics', 'predictions', 'support'],
                              evaluate(frozen, expanded, folds), strict=True):
            write_csv(output / (name + '.csv'), rows, list(rows[0]))
    if before != {str(p): sha256(p) for p in inputs}:
        raise ValueError('Frozen input changed during expansion')
    manifest = {'inputs': before, 'models': inventory,
                'policy': 'Frozen targets and folds unchanged. Expanded training excludes complete '
                          'transitive scaffold/connectivity groups touching each held-out fold. '
                          'Historical chemistry validation, not independent study validation. '
                          'Data retained regardless of metrics; no model promotion.',
                'products': {p.name: sha256(p) for p in output.iterdir()}}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return inventory


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cohorts', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--train', action='store_true')
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
