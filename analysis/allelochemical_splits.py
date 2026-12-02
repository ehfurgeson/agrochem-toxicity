"""Freeze global, cross-task memberships before development or qualification."""

import argparse
import hashlib
import json
from pathlib import Path

from sklearn.model_selection import GroupKFold

from allelochemical_inventory import registry
from allelochemical_release import dump, release, table, verify_products
from data_sprint import read_csv

ROLES = {'development', 'threshold_selection', 'qualification'}


def read_targets(path):
    rows = read_csv(path)
    for row in rows:
        for field in ('source_lineage_ids', 'supported_evidence_tiers', 'evidence_ids',
                      'supported_evidence_routes', 'protected_source_ids'):
            row[field] = json.loads(row[field]) if row.get(field) else []
        for task in ('model_1', 'model_2'):
            for suffix in ('_target', '_permissive_target'):
                row[task + suffix] = int(row[task + suffix]) if row.get(task + suffix) else None
    return rows


def freeze(targets, plan, exposure):
    records = registry(targets, exposure)
    groups = {r['global_group'] for r in records}
    roles = plan.get('group_roles', {})
    if set(roles) - groups or set(roles.values()) - ROLES:
        raise ValueError('Unknown global group or partition role')
    for row in records:
        row['partition'] = roles.get(row['global_group'], 'development')
        if row['partition'] == 'qualification' and not row['group_unused_verified']:
            raise ValueError('Qualification group has unverified independence or historical exposure')
    qualification = [r for r in records if r['partition'] == 'qualification']
    by_group = {r['global_group'] for r in qualification}
    if len(by_group) != plan.get('qualification_group_count', 0):
        raise ValueError('Prespecified qualification sample size mismatch')
    if qualification and not all(plan.get(k) for k in
                                 ('population', 'sampling_design', 'evidence_cutoff', 'selection_seed')):
        raise ValueError('Qualification population and sampling protocol required')
    # Hash sampling is label-blind and fixed before outcomes. Representative
    # selection includes all members, even ones with unresolved reference labels.
    seed = str(plan.get('selection_seed', '0'))
    frame = []
    for group in sorted(by_group):
        members = [r for r in qualification if r['global_group'] == group]
        representative = min(members, key=lambda r: hashlib.sha256(
            (seed + ':' + r['full_key']).encode()).hexdigest())
        frame.append({'global_group': group, 'full_key': representative['full_key'],
                      'selection_rule': 'minimum SHA256(seed:full_key), independent of labels',
                      'estimand': 'group-representative weighted; not compound-weighted FOR'})
    development = [r for r in records if r['partition'] == 'development' and
                   any(r[t + '_target'] is not None for t in ('model_1', 'model_2'))]
    folds, support = [], {}
    group_count = len({r['global_group'] for r in development})
    assigned = {}
    if group_count >= 5:
        for fold, (_, test) in enumerate(GroupKFold(5).split(
                development, groups=[r['global_group'] for r in development])):
            for i in test:
                assigned[development[i]['global_group']] = fold
                folds.append({'full_key': development[i]['full_key'],
                              'global_group': development[i]['global_group'], 'fold': fold})
    for task in ('model_1', 'model_2'):
        cohort = [r for r in development if r[task + '_target'] is not None]
        counts = {str(c): len({r['global_group'] for r in cohort if r[task + '_target'] == c})
                  for c in (0, 1)}
        fold_checks = []
        for fold in range(5):
            train = [r for r in cohort if assigned.get(r['global_group']) != fold]
            test = [r for r in cohort if assigned.get(r['global_group']) == fold]
            fold_checks.append({'fold': fold, 'train_rows': len(train), 'validation_rows': len(test),
                                'both_classes': all({r[task + '_target'] for r in part} == {0, 1}
                                                    for part in (train, test))})
        valid = all(r['both_classes'] for r in fold_checks) and min(counts.values()) >= 5
        support[task] = {'status': 'SUPPORTED' if valid else 'INSUFFICIENT_GROUP_SUPPORT',
                         'class_bearing_groups': counts,
                         'class_group_deficits': {k: max(0, 5 - n) for k, n in counts.items()},
                         'fold_support': fold_checks}
    return records, folds, frame, support


def run(labels, plan_path, exposure_path, output):
    labels, plan_path, exposure_path = map(Path, (labels, plan_path, exposure_path))
    verify_products(labels)
    records, folds, frame, support = freeze(read_targets(labels / 'compound_labels.csv'),
                                           json.loads(plan_path.read_text()),
                                           json.loads(exposure_path.read_text()))
    with release(output, [labels / 'manifest.json', labels / 'compound_labels.csv',
                          plan_path, exposure_path]) as dest:
        table(dest / 'global_group_registry.csv', records)
        table(dest / 'partition_membership.csv', [
            {k: r[k] for k in ('full_key', 'global_group', 'partition')} for r in records])
        table(dest / 'development_fold_membership.csv', folds,
              ['full_key', 'global_group', 'fold'])
        table(dest / 'qualification_sampling_frame.csv', frame,
              ['global_group', 'full_key', 'selection_rule', 'estimand'])
        table(dest / 'historical_exposure_audit.csv', [
            {k: r[k] for k in ('full_key', 'global_group', 'historical_exposure',
                              'independence_verified', 'group_unused_verified')} for r in records])
        dump(dest / 'split_support.json', support)
        dump(dest / 'partition_protocol.json', json.loads(plan_path.read_text()))
    return support


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('labels', 'plan', 'exposure', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.labels, args.plan, args.exposure, args.output), indent=2))
