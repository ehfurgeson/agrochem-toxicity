"""Freeze protected plant evaluation memberships before choosing a model."""

import argparse
import hashlib
import json
from collections import Counter
from io import BytesIO
from pathlib import Path

import polars as pl
import sklearn
from sklearn.model_selection import GroupKFold

from data_sprint import sha256
from evidence_models import merged_groups
from plant_context import context_sha256, select_context
from sprint_report import verify_bundle

FIELDS = ('observation_id', 'full_key', 'connectivity', 'scaffold', 'source_lineage_id')
ASSIGNMENT_SCHEMA = {
    **dict.fromkeys(FIELDS, pl.String), 'chemical_group': pl.String,
    'protocol': pl.String, 'holdout_group': pl.String, 'fold': pl.Int64, 'role': pl.String,
}
OUTER_FOLD = 0


def freeze_splits(rows, *, folds = 5):
    """Return deterministic folds, protected-axis audits, and a membership digest."""
    if type(folds) is not int or folds < 2:
        raise ValueError('At least two folds are required')
    rows = list(rows)
    groups_by_key, ids = {}, set()
    for row in rows:
        for key in FIELDS:
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f'Missing split field: {key}')
        if row['observation_id'] in ids:
            raise ValueError('Duplicate observation in split cohort')
        ids.add(row['observation_id'])
        group = (row['connectivity'], row['scaffold'])
        if groups_by_key.setdefault(row['full_key'], group) != group:
            raise ValueError('Inconsistent structure grouping for a full key')

    rows = sorted(rows, key = lambda row: row['observation_id'])
    records = [{**row, 'chemical_group': str(group)}
               for row, group in zip(rows, merged_groups(rows), strict = True)]
    # The same bipartite union used for scaffold/connectivity closes all
    # paths between a chemical group and any studies that measured it.
    joint = merged_groups([{'connectivity': row['chemical_group'],
                            'scaffold': row['source_lineage_id']} for row in records])
    protocols = {
        'exact_structure': ([r['full_key'] for r in records], ('full_keys',)),
        'scaffold_connectivity': ([r['chemical_group'] for r in records], ('full_keys', 'chemical_groups')),
        'study_lineage': ([r['source_lineage_id'] for r in records], ('study_lineages',)),
        'joint': (joint.tolist(), ('full_keys', 'chemical_groups', 'study_lineages')),
    }
    assignments, support, status, group_counts = [], [], {}, {}
    axes = {'full_keys': 'full_key', 'chemical_groups': 'chemical_group',
            'study_lineages': 'source_lineage_id'}
    for protocol, (groups, protected) in protocols.items():
        group_counts[protocol] = len(set(groups))
        if group_counts[protocol] < folds:
            status[protocol] = 'INFEASIBLE_SPLIT'
            continue
        status[protocol] = 'assigned'
        splitter = GroupKFold(n_splits = folds)
        for fold, (train, test) in enumerate(splitter.split(records, groups = groups)):
            overlap = {axis: len({records[i][field] for i in train} & {records[i][field] for i in test})
                       for axis, field in axes.items()}
            if any(overlap[axis] for axis in protected):
                raise AssertionError(f'Protected holdout leakage in {protocol}, fold {fold}')
            record = {'protocol': protocol, 'fold': fold,
                      **{f'overlap_{axis}': n for axis, n in overlap.items()}}
            for name, indices in [('train', train), ('test', test)]:
                subset = [records[i] for i in indices]
                bands = Counter(row.get('derived_band') for row in subset)
                record.update({f'{name}_rows': len(subset),
                               f'{name}_exact_responses': sum(r.get('normalized_qualifier') == '=' for r in subset),
                               f'{name}_high': bands['high'], f'{name}_low': bands['low'],
                               **{f'{name}_{axis}': len({r[field] for r in subset})
                                  for axis, field in axes.items()}})
            record['binary_status'] = (
                'supported' if all(record[f'{part}_{band}'] for part in ('train', 'test')
                                   for band in ('high', 'low')) else 'missing_class_support'
            )
            support.append(record)
            assignments.extend({
                **{k: records[i][k] for k in (*FIELDS, 'chemical_group')},
                'protocol': protocol, 'holdout_group': groups[i], 'fold': fold,
                'role': 'outer_test' if fold == OUTER_FOLD else 'development',
            } for i in test)
    assignments.sort(key = lambda row: (row['protocol'], row['observation_id']))
    membership = {'protocol_version': 1, 'folds': folds, 'outer_fold': OUTER_FOLD,
                  'status': status, 'assignments': assignments}
    digest = hashlib.sha256(json.dumps(membership, sort_keys = True).encode()).hexdigest()
    return {**membership, 'group_counts': group_counts, 'cohort_rows': len(records),
            'split_sha256': digest, 'support': support}


def run(release, output, *, species, endpoint, folds = 5, context=None):
    release, output = (Path(p).resolve() for p in (release, output))
    if not species.strip() or not endpoint.strip():
        raise ValueError('Specify one species and one endpoint')
    manifest_path = release / 'manifest.json'
    release_digest = sha256(manifest_path)
    manifest = verify_bundle(release)
    if manifest.get('schema_version') != 1 or 'plant_measurements.parquet' not in manifest['products']:
        raise ValueError('A versioned reviewed plant evidence release is required')
    product = (release / 'plant_measurements.parquet').read_bytes()
    if hashlib.sha256(product).hexdigest() != manifest['products']['plant_measurements.parquet']:
        raise ValueError('Plant measurements changed during split construction')
    rows = pl.read_parquet(BytesIO(product)).filter(
        (pl.col('plant_species') == species) & (pl.col('endpoint') == endpoint),
    ).to_dicts()
    if context is not None:
        if context['plant_species'] != species or context['endpoint'] != endpoint:
            raise ValueError('Context must match the declared species and endpoint')
        rows = select_context(rows, context)
        if any(r.get('review_decision') != 'accept' or r.get('disposition') != 'accepted'
               for r in rows):
            raise ValueError('Version-2 splits require explicitly accepted observations')
    if sha256(manifest_path) != release_digest:
        raise ValueError('Plant release manifest changed during split construction')
    result = freeze_splits(rows, folds = folds)
    if context is not None:
        result.update(context_version=2, context=context, context_sha256=context_sha256(context))
        result['context_code_sha256'] = sha256(Path(__file__).with_name('plant_context.py'))
    output.mkdir(parents = True, exist_ok = False)
    membership = output / 'split_manifest.csv'
    pl.DataFrame(result.pop('assignments'), schema = ASSIGNMENT_SCHEMA).write_csv(membership)
    result.update(species = species, endpoint = endpoint, sklearn = sklearn.__version__,
                  release_manifest = str(manifest_path), release_sha256 = release_digest,
                  code_sha256 = sha256(__file__),
                  products = {membership.name: sha256(membership)})
    (output / 'manifest.json').write_text(json.dumps(result, indent = 2) + '\n', encoding = 'utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument('release', type = Path)
    parser.add_argument('output', type = Path)
    parser.add_argument('--species', required = True)
    parser.add_argument('--endpoint', required = True)
    parser.add_argument('--folds', type = int, default = 5)
    parser.add_argument('--context', type=Path, help='Version-2 full context JSON')
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.output, species = args.species,
                         endpoint = args.endpoint, folds = args.folds,
                         context=json.loads(args.context.read_text()) if args.context else None), indent = 2))
