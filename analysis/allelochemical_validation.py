"""Separate chemistry, original experiments and secondary ascertainment for development."""

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from allelochemical_inventory import registry
from allelochemical_release import dump, release, table, verify_products
from allelochemical_splits import read_targets
from data_sprint import read_csv

SEED = 20261202
PROTOCOLS = ('chemistry', 'primary_joint', 'all_sources')


def source_audit(ledger):
    """Only positively identified secondary documentation may change edge class.

    Unknown source dependence remains protected. Source mirrors retain their
    original-study ID. Shared cohort transport is not an experimental lineage.
    """
    sources = {}
    for row in ledger:
        for source in json.loads(row.get('protected_source_ids') or '[]'):
            sources.setdefault(source, []).append(row)
    audit = []
    for source, rows in sorted(sources.items()):
        secondary = all(r.get('primary_status') == 'reviewed_traceable_secondary' for r in rows)
        audit.append({'source_id': source, 'edge_type': 'secondary_documentation' if secondary
                      else 'unresolved_source_dependence',
                      'records': len(rows), 'structures': len({r['full_key'] for r in rows}),
                      'evidence_ids': sorted({r['evidence_id'] for r in rows}),
                      'reason': 'Traceable secondary designation, not an original experiment' if secondary
                      else 'Retain protection; source type not established',
                      'primary_joint_protection': not secondary,
                      'ascertainment_sensitivity_protection': True})
    return audit


def grouped_targets(targets, audit, protocol):
    if protocol not in PROTOCOLS:
        raise ValueError('Unknown validation protocol')
    secondary = {r['source_id'] for r in audit if r['edge_type'] == 'secondary_documentation'}
    rows = []
    for target in targets:
        row = dict(target)
        if protocol != 'all_sources':
            row['protected_source_ids'] = [s for s in row.get('protected_source_ids', []) if s not in secondary]
        if protocol == 'chemistry':
            row['source_lineage_ids'] = []
            row['protected_source_ids'] = []
        rows.append(row)
    return registry(rows)


def assign_folds(records, folds=5):
    """One shared global assignment for both tasks, before any model is trained."""
    cohort = sorted([r for r in records if any(r[t + '_target'] is not None
                    for t in ('model_1', 'model_2'))], key=lambda r: r['full_key'])
    groups = np.array([r['global_group'] for r in cohort])
    labels = np.array([int(any(r[t + '_target'] == 1 for t in ('model_1', 'model_2'))) for r in cohort])
    support = {}
    for task in ('model_1', 'model_2'):
        support[task] = {'class_groups': {str(c): len({r['global_group'] for r in cohort
                         if r[task + '_target'] == c}) for c in (0, 1)}}
    if len(set(groups)) < folds or any(min(s['class_groups'].values()) < folds for s in support.values()):
        return [], {t: {**s, 'status': 'INSUFFICIENT_GROUP_SUPPORT'} for t, s in support.items()}
    assigned = []
    splitter = StratifiedGroupKFold(folds, shuffle=True, random_state=SEED)
    for fold, (train, test) in enumerate(splitter.split(cohort, labels, groups)):
        assert not set(groups[train]) & set(groups[test])
        assigned.extend({'full_key': cohort[i]['full_key'], 'global_group': str(groups[i]), 'fold': fold}
                        for i in test)
    mapping = {r['full_key']: r['fold'] for r in assigned}
    for task, values in support.items():
        values['folds'] = []
        for fold in range(folds):
            parts = {role: [r for r in cohort if r[task + '_target'] is not None and
                            (mapping[r['full_key']] == fold) == (role == 'validation')]
                     for role in ('train', 'validation')}
            values['folds'].append({'fold': fold, **{role: dict(Counter(r[task + '_target'] for r in rows))
                                                    for role, rows in parts.items()}})
        values['status'] = 'SUPPORTED_DEVELOPMENT' if all(
            set(f[role]) == {0, 1} for f in values['folds'] for role in ('train', 'validation')) else 'MISSING_FOLD_CLASS'
    return assigned, support


def run(labels, output):
    labels = Path(labels)
    verify_products(labels)
    targets = read_targets(labels / 'compound_labels.csv')
    audit = source_audit(read_csv(labels / 'evidence_ledger.csv'))
    summaries = {}
    with release(output, [labels / 'manifest.json', labels / 'compound_labels.csv',
                          labels / 'evidence_ledger.csv']) as dest:
        table(dest / 'source_edge_audit.csv', audit)
        for protocol in PROTOCOLS:
            records = grouped_targets(targets, audit, protocol)
            assigned, support = assign_folds(records)
            table(dest / f'{protocol}_groups.csv', [{k: r[k] for k in
                  ('full_key', 'global_group', 'source_lineage_ids', 'protected_source_ids',
                   'independence_verified', 'historical_exposure')} for r in records])
            table(dest / f'{protocol}_folds.csv', assigned, ['full_key', 'global_group', 'fold'])
            summaries[protocol] = support
        dump(dest / 'validation_design.json', {
            'seed': SEED, 'folds': 5, 'protocols': summaries,
            'main_development_protocol': 'primary_joint',
            'qualification_status': 'NOT_RUN', 'qualification_independence_established': False,
            'rationale': 'Protect original-study and chemistry links in primary_joint; explicitly '
                         'secondary documentation has a separate ascertainment sensitivity. Unknown '
                         'original lineages are not certified independent. All data are development.',
            'estimand': 'Curated-cohort, compound-weighted grouped development performance; no prospective guarantee',
        })
    return summaries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('labels', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.labels, args.output), indent=2))
