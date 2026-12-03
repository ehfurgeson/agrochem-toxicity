"""Inventory source-adjudicated plant tasks before fitting response models."""

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import polars as pl

from data_sprint import sha256
from plant_context import CONTEXT_V2, signature
from plant_splits import freeze_splits
from sprint_report import verify_bundle

POLICY = Path(__file__).with_name('resources') / 'plant_task_taxonomy_v1.json'
RELEASE_PRODUCT = 'plant_measurements.parquet'
CONTEXT = ('medium', 'dose_basis', 'dose_unit', 'tissue', 'vehicle', 'control_basis')
SOURCE_CONTEXT = ('assay_id', 'assay_context_id')
MISSINGNESS = (*CONTEXT, 'cultivar', 'duration', 'duration_unit', 'replicate_count')
HOURS = {'min': 1 / 60, 'h': 1, 'd': 24}
MISSING = '<unknown>'


def duration_hours(row):
    factor = HOURS.get(row.get('duration_unit'))
    if not factor or not row.get('duration'):
        return None
    return float(row['duration']) * factor


def duration_band(row):
    hours = duration_hours(row)
    if hours is None:
        return MISSING
    return next((name for limit, name in ((24, '<=24h'), (72, '24–72h'), (168, '72–168h'))
                 if hours <= limit), '>168h')


def quantitative(row):
    value = row.get('normalized_inhibition_percent')
    return row.get('normalized_qualifier') == '=' and value is not None and math.isfinite(value)


def describe(rows, policy, *, strict=False):
    """Report both full reviewed tasks and source-specific comparable contexts."""
    by_task, by_context, seen = defaultdict(list), defaultdict(list), set()
    for row in rows:
        if row['disposition'] != 'accepted' or row['evidence_class'] not in {
            'measured', 'derived_from_measured',
        }:
            continue
        if strict and row.get('review_decision') != 'accept':
            continue
        obs = row['observation_id']
        if obs in seen:
            raise ValueError(f'Overlapping review releases contain the same observation: {obs}')
        seen.add(obs)
        family = policy['endpoints'].get(row['endpoint'], 'unmapped')
        key = (family, row['endpoint'], row['plant_species'], *(signature(row) if strict else ()))
        by_task[key].append(row)
        context = tuple(row.get(field) or MISSING for field in CONTEXT)
        source_context = tuple(row.get(field) or MISSING for field in SOURCE_CONTEXT)
        by_context[(*key, *source_context, *context,
                    duration_band(row), row['source_lineage_id'])].append(row)

    def summarize(members):
        exact = [row for row in members if quantitative(row)]
        values = [row['normalized_inhibition_percent'] for row in exact]
        low = policy['response_bands']['low_max']
        high = policy['response_bands']['high_min']
        counts = Counter('low' if v <= low else 'high' if v >= high else 'medium' for v in values)
        structures = len({row['full_key'] for row in members})
        doses = defaultdict(set)
        for row in exact:
            series = (row['source_lineage_id'], row['assay_context_id'], row['full_key'],
                      row['dose_unit'], duration_hours(row))
            doses[series].add(float(row['dose']))
        return {
            'rows': len(members), 'exact_numeric': len(exact), 'unique_structures': structures,
            'observations_per_structure': len(members) / structures,
            'source_lineages': len({row['source_lineage_id'] for row in members}),
            'reported_assays': len({(r['source_lineage_id'], r['assay_id']) for r in members}),
            'dose_series': len(doses), 'series_at_least_three_doses': sum(len(d) >= 3 for d in doses.values()),
            'low': counts['low'], 'medium': counts['medium'], 'high': counts['high'],
            'low_structures': len({r['full_key'] for r in exact if r['normalized_inhibition_percent'] <= low}),
            'inhibition_min': min(values, default=None), 'inhibition_max': max(values, default=None),
            **{f'missing_{key}': sum(not r.get(key) for r in members) for key in MISSINGNESS},
        }, exact

    tasks, contexts = [], []
    for task_key, members in sorted(by_task.items()):
        family, endpoint, species = task_key[:3]
        summary, exact = summarize(members)
        signatures = ({signature(r) for r in exact} if strict else
                      {(*[r.get(f) for f in CONTEXT], duration_hours(r)) for r in exact})
        split = freeze_splits(exact, folds=policy['protected_folds'])
        joint = next((r for r in split['support'] if r['protocol'] == 'joint' and r['fold'] == 0), {})
        joint_groups = Counter()
        for assignment in split['assignments']:
            if assignment['protocol'] == 'joint':
                joint_groups[assignment['role'], assignment['holdout_group']] += 1
        roles = Counter(role for role, _ in joint_groups)
        ready = (len(signatures) == 1 and all(next(iter(signatures))) and joint
                 and roles['development'] >= policy['minimum_development_groups']
                 and roles['outer_test'] >= policy['minimum_outer_groups'])
        eligible = family in policy['quantitative_families']
        status = ('ineligible' if not eligible else 'curation_only' if not exact
                  else 'benchmark_ready' if ready else 'shared_only_exploratory')
        tasks.append({
            'endpoint_family': family, 'endpoint': endpoint, 'species': species, 'status': status,
            'distinct_exact_contexts': len(signatures), **summary,
            **{f'groups_{k}': v for k, v in split['group_counts'].items()},
            'joint_split_status': split['status']['joint'],
            'joint_outer_studies': joint.get('test_study_lineages', 0),
            'joint_outer_groups': roles['outer_test'],
            **(dict(zip(CONTEXT_V2, task_key[3:], strict=True)) if strict else {}),
        })
    fields = ('endpoint_family', 'endpoint', 'species', *(CONTEXT_V2 if strict else ()),
              *SOURCE_CONTEXT, *CONTEXT,
              'duration_band', 'source_lineage_id')
    for key, members in sorted(by_context.items()):
        summary, _ = summarize(members)
        contexts.append({**dict(zip(fields, key, strict=True)), **summary})
    return tasks, contexts


def reviewed_rows(releases):
    rows, inputs = [], {}
    for release in sorted(map(Path, releases)):
        manifest = verify_bundle(release)
        path = release / RELEASE_PRODUCT
        if manifest.get('schema_version') != 1 or RELEASE_PRODUCT not in manifest['products']:
            raise ValueError('A versioned reviewed plant release is required')
        rows.extend(pl.read_parquet(path).to_dicts())
        inputs[str(path.resolve())] = manifest['products'][RELEASE_PRODUCT]
        inputs[str((release / 'manifest.json').resolve())] = sha256(release / 'manifest.json')
    return rows, inputs


def run(releases, output, policy_path=POLICY, *, strict=False):
    policy_path = Path(policy_path).resolve()
    policy = json.loads(policy_path.read_text(encoding='utf-8'))
    rows, inputs = reviewed_rows(releases)
    for p in (policy_path, Path(__file__), Path(__file__).with_name('plant_splits.py'),
              Path(__file__).with_name('evidence_models.py'), Path(__file__).with_name('uv.lock')):
        inputs[str(p.resolve())] = sha256(p)
    if strict:
        p = Path(__file__).with_name('plant_context.py')
        inputs[str(p.resolve())] = sha256(p)
    tasks, contexts = describe(rows, policy, strict=strict)
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Input changed during task inventory')
    if not tasks and not strict:
        raise ValueError('No accepted measured observations in the supplied releases')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    products = {}
    for name, records in (('task_inventory.csv', tasks), ('assay_contexts.csv', contexts)):
        (pl.DataFrame(records) if records else pl.DataFrame(schema={'status': pl.String})).write_csv(output / name)
        products[name] = sha256(output / name)
    summary = {'policy': policy['version'], 'tasks': len(tasks), 'assay_contexts': len(contexts),
               'context_version': 2 if strict else 1,
               'status': 'NO_EXPLICITLY_ACCEPTED_ROWS' if not tasks else 'inventoried',
               'statuses': dict(Counter(t['status'] for t in tasks)), 'inputs': inputs, 'products': products}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', type=Path, action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--policy', type=Path, default=POLICY)
    parser.add_argument('--strict', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.output, args.policy, strict=args.strict), indent=2))
