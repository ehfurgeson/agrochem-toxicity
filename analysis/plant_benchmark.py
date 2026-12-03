"""Compare quantitative plant baselines on a frozen assay holdout."""

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data_sprint import sha256
from evidence_release import FEATURES, structure
from plant_assay_regression import cluster_mae_interval
from plant_context import CONTEXT_V2, context_sha256, select_context, signature
from plant_splits import ASSIGNMENT_SCHEMA, OUTER_FOLD, freeze_splits
from sprint_report import verify_bundle
from structure import structure_features

SEED = 20261117
PROTOCOLS = ('scaffold_connectivity', 'study_lineage', 'joint')
CONTEXT = ('plant_species', 'endpoint', 'tissue', 'control_basis', 'vehicle',
           'dose_basis', 'dose_unit', 'duration', 'duration_unit')


def _profiles(dose, descriptors, fingerprints, *, chemistry_only=False):
    def ridge():
        return make_pipeline(StandardScaler(), Ridge())

    alpha = {'ridge__alpha': [.1, 1., 10., 100.]}
    profiles = {
        'median': (dose, DummyRegressor(strategy = 'median'), {}),
        'dose_only_ridge': (dose, ridge(), alpha),
        'descriptor_dose_ridge': (np.hstack((dose, descriptors)), ridge(), alpha),
        'fingerprint_dose_ridge': (np.hstack((dose, fingerprints)), ridge(), alpha),
        'descriptor_dose_extra_trees': (
            np.hstack((dose, descriptors)), ExtraTreesRegressor(n_estimators = 100, random_state = SEED),
            {'min_samples_leaf': [2, 5]},
        ),
    }
    if chemistry_only:
        profiles['chemistry_only_ridge'] = (descriptors, ridge(), alpha)
    return profiles


def benchmark(rows, membership, protocol, *, context=None):
    if protocol not in PROTOCOLS:
        raise ValueError('Benchmark requires a declared protected protocol')
    if context is not None:
        rows = select_context(rows, context)
        if any(r.get('review_decision') != 'accept' or r.get('disposition') != 'accepted'
               for r in rows):
            raise ValueError('Version-2 benchmark requires explicitly accepted observations')
    split = {r['observation_id']: r for r in membership if r['protocol'] == protocol}
    if not split:
        return {'status': 'INFEASIBLE_SPLIT', 'predictions': []}
    panel = sorted(rows, key = lambda row: row['observation_id'])
    if set(split) != {row['observation_id'] for row in panel}:
        raise ValueError('Frozen assignment does not cover the assay cohort')
    panel = [r for r in panel if r['normalized_qualifier'] == '=']
    context_fields = CONTEXT_V2 if context is not None else CONTEXT
    contexts = {signature(row) if context is not None else tuple(row[f] for f in CONTEXT)
                for row in panel}
    if len(contexts) != 1 or not all(next(iter(contexts))):
        return {'status': 'UNRESOLVED_ASSAY_CONTEXT', 'predictions': []}

    groups = np.array([split[r['observation_id']]['holdout_group'] for r in panel])
    outer = np.array([split[r['observation_id']]['fold'] == OUTER_FOLD for r in panel])
    train_n, test_n = len(set(groups[~outer])), len(set(groups[outer]))
    if set(groups[~outer]) & set(groups[outer]):
        raise ValueError('Frozen split leaks a protected group')
    if train_n < 3 or test_n < 2:
        return {'status': 'INSUFFICIENT_GROUP_SUPPORT', 'development_groups': train_n,
                'outer_test_groups': test_n, 'predictions': []}
    identities = {r['canonical_structure'] for r in panel}
    features = {smiles: (structure(smiles), structure_features(smiles)) for smiles in identities}
    if any(fingerprint['structure_status'] != 'valid' for _, fingerprint in features.values()):
        return {'status': 'UNSUPPORTED_STRUCTURE_DOMAIN', 'predictions': []}
    y = np.array([r['normalized_inhibition_percent'] for r in panel], dtype = float)
    dose = np.log10(np.array([[float(r['dose'])] for r in panel]))
    descriptors = np.array([[features[r['canonical_structure']][0][f] for f in FEATURES] for r in panel])
    fingerprints = np.array([features[r['canonical_structure']][1]['fingerprint'] for r in panel])
    if not np.isfinite(y).all() or not np.isfinite(dose).all():
        raise ValueError('Expected finite exact response and log dose')
    profiles = _profiles(dose, descriptors, fingerprints, chemistry_only=context is not None)
    models, inner_scores, parameters = {}, {}, {}
    for name, (x, estimator, grid) in profiles.items():
        if grid:
            search = GridSearchCV(estimator, grid, scoring = 'neg_mean_absolute_error',
                                  cv = GroupKFold(n_splits = min(5, train_n)), error_score = 'raise')
            search.fit(x[~outer], y[~outer], groups = groups[~outer])
            models[name], inner_scores[name], parameters[name] = (
                search.best_estimator_, -float(search.best_score_), search.best_params_,
            )
        else:
            models[name] = estimator.fit(x[~outer], y[~outer])
    chosen = min((name for name in inner_scores if name not in {'dose_only_ridge'}),
                 key = lambda name: (inner_scores[name], name))
    tested = list(dict.fromkeys(['median', 'dose_only_ridge',
                                *(['chemistry_only_ridge'] if context is not None else []), chosen]))
    predictions = {name: models[name].predict(profiles[name][0][outer]) for name in tested}
    intervals = {name: cluster_mae_interval(y[outer], predictions[name], predictions[chosen], groups[outer])
                 for name in ('median', 'dose_only_ridge')}
    for interval in intervals.values():
        interval['holdout_clusters'] = interval.pop('chemical_clusters')
    summary = {
        'status': 'EXPLORATORY_ONLY', 'protocol': protocol,
        'context': dict(zip(context_fields, next(iter(contexts)), strict = True)),
        'selected_on_development': chosen, 'development_inner_mae': inner_scores,
        'development_parameters': parameters, 'development_groups': train_n,
        'outer_test_groups': test_n, 'development_rows': int((~outer).sum()),
        'outer_test_rows': int(outer.sum()),
        'outer_test_structures': len({r['full_key'] for r, held in zip(panel, outer, strict = True) if held}),
        'outer_test_studies': len({r['source_lineage_id'] for r, held in zip(panel, outer, strict = True) if held}),
        'outer_test_descriptive_bands': dict(Counter(r['derived_band'] for r, held in zip(panel, outer, strict = True) if held)),
        'outer_test_mae': {name: float(mean_absolute_error(y[outer], predictions[name])) for name in tested},
        'paired_difference_vs_baseline': intervals,
        'beats_both_baselines_conditionally': all(r['conditional_upper95'] < 0 for r in intervals.values()),
    }
    observed_dose = dose[~outer]
    train_bits = fingerprints[~outer].sum(axis = 1)
    test_fingerprints = fingerprints[outer]
    shared = test_fingerprints @ fingerprints[~outer].T
    union = test_fingerprints.sum(axis = 1)[:, None] + train_bits - shared
    similarity = np.divide(shared, union, out = np.zeros_like(shared, dtype = float), where = union != 0)
    summary['predictions'] = [
        {'observation_id': panel[i]['observation_id'], 'full_key': panel[i]['full_key'],
         'source_lineage_id': panel[i]['source_lineage_id'], 'holdout_group': groups[i],
         'observed': float(y[i]), 'outside_development_dose_range': bool(
             not observed_dose.min() <= dose[i, 0] <= observed_dose.max()),
         'nearest_development_tanimoto': float(similarity[position].max()),
         **{name: float(values[position]) for name, values in predictions.items()}}
        for position, i in enumerate(np.flatnonzero(outer))
    ]
    return summary


def run(release, splits, output, protocol):
    release, splits, output = (Path(p).resolve() for p in (release, splits, output))
    if output.exists():
        raise FileExistsError(output)
    manifest = verify_bundle(release)
    freeze = json.loads((splits / 'manifest.json').read_text(encoding = 'utf-8'))
    membership = splits / 'split_manifest.csv'
    analysis_dir = Path(__file__).resolve().parent
    paths = [release / 'manifest.json', splits / 'manifest.json', membership, Path(__file__),
             analysis_dir / 'plant_splits.py', analysis_dir / 'plant_assay_regression.py',
             analysis_dir / 'evidence_release.py', analysis_dir / 'structure.py', analysis_dir / 'uv.lock',
             analysis_dir.parent / 'pipeline/uv.lock']
    if freeze.get('context_version') == 2:
        paths.append(analysis_dir / 'plant_context.py')
    inputs = {str(path): sha256(path) for path in paths}
    if (freeze['release_sha256'] != sha256(release / 'manifest.json')
            or freeze['products'][membership.name] != sha256(membership)):
        raise ValueError('Frozen split or its linked plant release failed verification')
    product = release / 'plant_measurements.parquet'
    rows = pl.read_parquet(product).filter(
        (pl.col('plant_species') == freeze['species']) & (pl.col('endpoint') == freeze['endpoint']),
    ).to_dicts()
    context = freeze.get('context') if freeze.get('context_version') == 2 else None
    if context is not None:
        if context_sha256(context) != freeze['context_sha256']:
            raise ValueError('Frozen context failed verification')
        rows = select_context(rows, context)
    assignments = pl.read_csv(membership, schema_overrides = ASSIGNMENT_SCHEMA).to_dicts()
    rebuilt = freeze_splits(rows, folds = freeze['folds'])
    if freeze['split_sha256'] != rebuilt['split_sha256'] or assignments != rebuilt['assignments']:
        raise ValueError('Frozen membership differs from the declared split policy')
    if manifest['products'][product.name] != sha256(product):
        raise ValueError('Plant product changed during benchmark setup')
    result = benchmark(rows, assignments, protocol, context=context)
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('An input changed during benchmark evaluation')
    output.mkdir(parents = True, exist_ok = False)
    predictions = result.pop('predictions')
    if predictions:
        pl.DataFrame(predictions).write_csv(output / 'outer_predictions.csv')
    result.update(protocol = protocol, seed = SEED, split_sha256 = freeze['split_sha256'],
                  inputs = inputs,
                  products = {p.name: sha256(p) for p in output.iterdir()})
    (output / 'manifest.json').write_text(json.dumps(result, indent = 2) + '\n', encoding = 'utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('release', 'splits', 'output'):
        parser.add_argument(name, type = Path)
    parser.add_argument('--protocol', choices = PROTOCOLS, required = True)
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.splits, args.output, args.protocol), indent = 2))
