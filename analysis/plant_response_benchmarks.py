"""Compare fixed quantitative models on matched plant-response holdouts."""

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data_sprint import sha256
from evidence_release import FEATURES, structure
from plant_assay_regression import cluster_mae_interval
from plant_splits import freeze_splits
from plant_task_inventory import POLICY, duration_hours, quantitative, reviewed_rows

MODELS = ('median', 'dose_only', 'context_only', 'pooled_chemistry', 'specialist', 'shared_context')
PROTOCOLS = ('scaffold_connectivity', 'study_lineage', 'joint', 'leave_species_out')
DOSE_AXES = {
    'molar': ('uM', {'M': 1_000_000, 'mM': 1000, 'uM': 1, 'nM': 0.001}),
    'mass_per_volume': ('mg/L', {'g/L': 1000, 'mg/L': 1, 'ug/L': 0.001,
                                 'ug/mL': 1, 'mg/mL': 1000}),
    'volume_per_volume': ('uL/mL', {'uL/mL': 1}),
    'mass_per_disc': ('ug/disc', {'ug/disc': 1}),
}
CONTEXT = ('plant_species', 'cultivar', 'endpoint', 'medium', 'tissue')
VEHICLE_TERMS = ('water', 'acetone', 'methanol', 'ethanol', 'tween-80')
ALPHA = 10.0
SPECIES_POLICY = Path(__file__).with_name('resources') / 'plant_species_holdout_v1.json'


def panel(rows, policy, medium, family, dose_axis='molar'):
    _, factors = DOSE_AXES[dose_axis]
    selected = []
    for row in rows:
        if (row['disposition'] != 'accepted' or row['evidence_class'] not in {
            'measured', 'derived_from_measured',
        } or policy['endpoints'].get(row['endpoint']) != family or not quantitative(row)):
            continue
        factor = factors.get(row.get('dose_unit'))
        if row.get('medium') != medium or row.get('dose_basis') != dose_axis or factor is None:
            continue
        dose, hours = float(row['dose']) * factor, duration_hours(row)
        if hours is None or not (math.isfinite(hours) and hours > 0 and math.isfinite(dose) and dose > 0):
            continue
        selected.append({**row, 'axis_dose': dose, 'hours': hours})
    return sorted(selected, key=lambda row: row['observation_id'])


def task(row):
    return row['plant_species'], row['endpoint']


def membership(rows, folds, species_policy):
    rows = sorted(rows, key=lambda row: row['observation_id'])
    protected = freeze_splits(rows, folds=folds)
    names = {r['observation_id']: task(r) for r in rows}
    assignments = [{**m, 'plant_species': species, 'endpoint': endpoint, 'role': 'heldout_diagnostic'}
                   for m in protected['assignments'] if m['protocol'] in PROTOCOLS
                   for species, endpoint in [names[m['observation_id']]]]
    aliases = {}
    for rule in species_policy['rules']:
        for name in rule['names']:
            if name in aliases:
                raise ValueError(f'Duplicate species holdout alias: {name}')
            aliases[name] = rule['holdout_taxon']
    holdout_taxa = {r['plant_species']: aliases.get(r['plant_species'], r['plant_species']) for r in rows}
    species = sorted(set(holdout_taxa.values()))
    statuses = {p: protected['status'][p] for p in PROTOCOLS[:-1]}
    statuses['leave_species_out'] = 'assigned' if len(species) >= 2 else 'INFEASIBLE_SPLIT'
    if statuses['leave_species_out'] == 'assigned':
        fold_by_species = {name: i for i, name in enumerate(species)}
        for row in rows:
            name = holdout_taxa[row['plant_species']]
            assignments.append({
                **{k: row[k] for k in ('observation_id', 'full_key', 'connectivity', 'scaffold',
                                       'source_lineage_id', 'plant_species', 'endpoint')},
                'protocol': 'leave_species_out', 'holdout_group': name,
                'fold': fold_by_species[name], 'chemical_group': '', 'role': 'heldout_diagnostic',
            })
    return assignments, statuses, {**protected['group_counts'], 'leave_species_out': len(species)}


def features(row, descriptors):
    dose = {'log_dose': math.log10(row['axis_dose'])}
    chemistry = descriptors[row['canonical_structure']]
    context = {k: row.get(k) or '<unknown>' for k in CONTEXT}
    vehicle = (row.get('vehicle') or '').lower().replace('tween80', 'tween-80')
    context['vehicle_components'] = '+'.join(
        term for term in VEHICLE_TERMS if re.search(rf'\b{term}\b', vehicle)
    ) or '<unknown>'
    context = {**dose, **context, 'log_hours': math.log10(row['hours'])}
    return {
        'dose_only': dose,
        'context_only': context,
        'pooled_chemistry': chemistry,
        'specialist': {**chemistry, **dose, 'log_hours': math.log10(row['hours'])},
        'shared_context': {**chemistry, **context},
    }


def evaluate(rows, assignments):
    """Make out-of-fold diagnostics using fixed models and training-only encodings."""
    by_id = {r['observation_id']: r for r in rows}
    desc = {smiles: structure(smiles) for smiles in {r['canonical_structure'] for r in rows}}
    if any(d['identity_status'] != 'valid' for d in desc.values()):
        raise ValueError('Unsupported structure in the reviewed panel')
    for row in rows:
        if desc[row['canonical_structure']]['full_key'] != row['full_key']:
            raise ValueError('Full key does not match the reviewed structure')
    desc = {smiles: {k: d[k] for k in FEATURES} for smiles, d in desc.items()}
    x = {i: features(r, desc) for i, r in by_id.items()}
    y = {i: r['normalized_inhibition_percent'] for i, r in by_id.items()}
    protocols = defaultdict(list)
    for assignment in assignments:
        protocols[assignment['protocol']].append(assignment)
    predictions = []
    for protocol, members in sorted(protocols.items()):
        for fold in sorted({m['fold'] for m in members}):
            train = [m['observation_id'] for m in members if m['fold'] != fold]
            test = [m for m in members if m['fold'] == fold]
            specialists = defaultdict(list)
            for i in train:
                specialists[task(by_id[i])].append(i)
            pooled = {}
            for model in ('dose_only', 'context_only', 'pooled_chemistry', 'shared_context'):
                fitter = make_pipeline(DictVectorizer(sparse=False), StandardScaler(), Ridge(alpha=ALPHA))
                pooled[model] = fitter.fit([x[i][model] for i in train], [y[i] for i in train])
            by_task = defaultdict(list)
            for m in test:
                by_task[task(by_id[m['observation_id']])].append(m)
            for key, subset in sorted(by_task.items()):
                test_ids = [m['observation_id'] for m in subset]
                local = specialists[key]
                fitted = dict(pooled)
                if len({by_id[i]['full_key'] for i in local}) >= 2:
                    fitter = make_pipeline(DictVectorizer(sparse=False), StandardScaler(), Ridge(alpha=ALPHA))
                    fitted['specialist'] = fitter.fit([x[i]['specialist'] for i in local], [y[i] for i in local])
                estimates = {name: model.predict([x[i][name] for i in test_ids])
                             for name, model in fitted.items()}
                estimates['median'] = np.full(len(subset), np.median([y[i] for i in train]))
                for j, (i, m) in enumerate(zip(test_ids, subset, strict=True)):
                    predictions.append({
                        'protocol': protocol, 'fold': fold, 'holdout_group': str(m['holdout_group']),
                        'observation_id': i, 'species': key[0], 'endpoint': key[1],
                        'full_key': by_id[i]['full_key'], 'study': by_id[i]['source_lineage_id'],
                        'observed': y[i], 'same_task_training_structures': len({by_id[k]['full_key'] for k in local}),
                        **{name: float(estimates[name][j]) if name in estimates else None for name in MODELS},
                    })
    return predictions


def metrics(predictions):
    groups = defaultdict(list)
    for row in predictions:
        groups[row['protocol'], row['species'], row['endpoint']].append(row)
    scores, deltas = [], []
    for (protocol, species, endpoint), subset in sorted(groups.items()):
        context = {'protocol': protocol, 'species': species, 'endpoint': endpoint}
        for model in MODELS:
            usable = [r for r in subset if r[model] is not None]
            error = np.array([r[model] - r['observed'] for r in usable])
            scores.append({
                **context, 'model': model, 'rows': len(usable),
                'structures': len({r['full_key'] for r in usable}),
                'studies': len({r['study'] for r in usable}),
                'mae_pp': float(np.abs(error).mean()) if len(error) else None,
                'median_ae_pp': float(np.median(np.abs(error))) if len(error) else None,
                'rmse_pp': float(np.sqrt(np.mean(error ** 2))) if len(error) else None,
            })
        pairs = [r for r in subset if r['specialist'] is not None]
        diffs = [abs(r['shared_context'] - r['observed']) - abs(r['specialist'] - r['observed'])
                 for r in pairs]
        clusters = np.array([r['holdout_group'] for r in pairs])
        group_count = len(set(clusters))
        interval = {}
        if group_count >= 5:
            interval = cluster_mae_interval(
                *[np.array([r[k] for r in pairs]) for k in ('observed', 'specialist', 'shared_context')],
                clusters,
            )
        deltas.append({
            **context, 'shared_minus_specialist_mae_pp': float(np.mean(diffs)) if diffs else None,
            'matched_rows': len(pairs), 'groups': group_count,
            'conditional_lower95': interval.get('conditional_lower95'),
            'conditional_upper95': interval.get('conditional_upper95'),
            'inference': ('conditional_fixed_predictions' if interval else 'exploratory_point_estimate'
                          if diffs else 'specialist_unsupported'),
        })
    return scores, deltas


def run(releases, output, *, medium, family, dose_axis='molar', folds=5):
    rows, inputs = reviewed_rows(releases)
    policy = json.loads(POLICY.read_text(encoding='utf-8'))
    species_policy = json.loads(SPECIES_POLICY.read_text(encoding='utf-8'))
    if family not in policy['quantitative_families']:
        raise ValueError('Select a reviewed quantitative endpoint family')
    for path in (POLICY, SPECIES_POLICY, *[Path(__file__).with_name(n) for n in
                         ('plant_response_benchmarks.py', 'plant_task_inventory.py', 'plant_splits.py',
                          'plant_assay_regression.py', 'evidence_models.py', 'evidence_release.py', 'uv.lock')]):
        inputs[str(path.resolve())] = sha256(path)
    rows = panel(rows, policy, medium, family, dose_axis)
    if not rows:
        raise ValueError('No comparable exact responses in the requested medium and endpoint family')
    assignments, statuses, counts = membership(rows, folds, species_policy)
    predictions = evaluate(rows, assignments)
    scores, deltas = metrics(predictions)
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Input changed during quantitative model comparison')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    products = {}
    for name, data in (('split_manifest.csv', assignments), ('heldout_predictions.parquet', predictions),
                       ('per_task_metrics.csv', scores), ('negative_transfer.csv', deltas)):
        if not data:
            continue
        path = output / name
        frame = pl.DataFrame(data, infer_schema_length=None)
        if path.suffix == '.parquet':
            frame.write_parquet(path)
        else:
            frame.write_csv(path)
        products[name] = sha256(path)
    config = {'medium': medium, 'family': family, 'dose_axis': dose_axis,
              'normalized_dose_unit': DOSE_AXES[dose_axis][0], 'fixed_ridge_alpha': ALPHA,
              'folds': folds, 'species_holdout_policy': species_policy['version'], 'models': MODELS}
    config_path = output / 'run_config.json'
    config_path.write_text(json.dumps(config, indent=2) + '\n', encoding='utf8')
    products[config_path.name] = sha256(config_path)
    manifest = {
        'status': 'exploratory_only', 'promotion': 'insufficient_validation',
        **config, 'panel_rows': len(rows), 'protocol_status': statuses, 'group_counts': counts,
        'predictions': len(predictions),
        'limits': 'Fixed all-fold diagnostics; no untouched test, uncertainty calibration, or promotion.',
        'inputs': inputs, 'products': products,
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', type=Path, action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--medium', required=True)
    parser.add_argument('--family', required=True)
    parser.add_argument('--dose-axis', choices=DOSE_AXES, default='molar')
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.output, medium=args.medium, family=args.family,
                         dose_axis=args.dose_axis), indent=2))
