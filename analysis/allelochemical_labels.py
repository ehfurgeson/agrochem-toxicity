"""Construct separate versioned membership targets without editing historical labels."""

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from allelochemical_release import dump, release, table
from data_sprint import sha256
from structure import structure_features

POLICY = Path(__file__).with_name('resources') / 'allelochemical_classification_policy_v1.json'
LEDGER_FIELDS = ['evidence_id', 'full_key', 'canonical_smiles', 'connectivity', 'scaffold', 'compound_name', 'evidence_tier', 'evidence_route', 'source_id', 'source_lineage_id', 'source_locator', 'source_sha256', 'primary_status', 'identity_status', 'native_value', 'native_unit', 'native_qualifier', 'endpoint', 'plant_species', 'dose', 'dose_basis', 'duration', 'control_basis', 'uncertainty', 'original_review_disposition', 'adoption_id', 'reviewer', 'review_date', 'policy_disposition', 'disposition_reason']
TARGET_FIELDS = ['full_key', 'canonical_smiles', 'connectivity', 'scaffold', 'supported_evidence_tiers', 'supported_evidence_routes', 'source_lineage_ids', 'model_1_target', 'model_2_target', 'model_1_permissive_target', 'model_2_permissive_target', 'positive_precedence_applied', 'contradiction_status', 'label_policy_id', 'evidence_ids']


def ascertained(row):
    search = row.get('positive_search', {})
    return (isinstance(search, dict) and all(search.get(k) for k in
            ('terms', 'databases', 'date', 'identifiers', 'review_outcome', 'uncertainty'))
            and search['review_outcome'] == 'no_qualifying_positive_found')


def assess(row):
    """Require explicit reviewed scientific support, not a guessed tier or a keyword."""
    if row.get('original_review_disposition') in {'Held', 'Excluded'}:
        return 'held', 'historical_hold_or_exclusion'
    if row.get('material_contradiction') is True:
        return 'held', 'material_contradiction'
    if row.get('identity_status') != 'exact_form_verified':
        return 'held', 'unresolved_source_identity'
    if not all(row.get(k) for k in ('source_id', 'source_locator', 'reviewer', 'review_date')):
        return 'held', 'missing_traceable_review'
    if row.get('source_snapshot'):
        path = Path(row['source_snapshot'])
        if not path.is_file():
            return 'held', 'missing_source_snapshot'
        if not row.get('source_sha256') or sha256(path) != row['source_sha256']:
            raise ValueError(f"Source hash mismatch: {row['evidence_id']}")
    tier = row.get('evidence_tier')
    primary = row.get('primary_status') == 'reviewed_primary'
    natural = row.get('natural_occurrence_supported') is True
    supported = row.get('experimental_inhibition_supported') is True
    routes = {
        'P1': row.get('explicit_allelochemical_designation') is True and
              row.get('primary_status') in {'reviewed_primary', 'reviewed_traceable_secondary'},
        'P2': natural and primary and supported and bool(row.get('support_rationale')),
        'P3': natural and row.get('reported_inhibition') is True,
        'N1': row.get('commercial_status_supported') is True,
        'N2': row.get('accepted_dietary_membership') is True,
        'N3': natural and primary and row.get('tested_low_reviewed') is True and
              row.get('response_quantity') == 'percent_inhibition' and
              type(row.get('normalized_inhibition')) in (int, float) and
              math.isfinite(row['normalized_inhibition']) and row['normalized_inhibition'] <= 20 and
              all(row.get(k) is not None and row.get(k) != '' for k in
                  ('endpoint', 'plant_species', 'dose', 'dose_basis', 'duration', 'control_basis')),
    }
    if not routes.get(tier, False):
        return 'held', 'insufficient_policy_support'
    return 'supported', 'reviewed_route_supported'


def build(rows, policy=None):
    policy = policy or json.loads(POLICY.read_text())
    rows = sorted(rows, key=lambda r: r['evidence_id'])
    if len({r['evidence_id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate evidence_id')
    ledger, groups = [], defaultdict(list)
    for original in rows:
        row = {**dict.fromkeys(LEDGER_FIELDS), **original}
        features = structure_features(row.get('canonical_smiles'))
        status, reason = assess(row)
        if (features['structure_status'] != 'valid' or
                features['structure_inchikey'] != row.get('full_key')):
            status, reason = 'held', 'structure_identity_mismatch_or_unavailable'
        if features['structure_status'] == 'valid':
            row['connectivity'] = features['structure_inchikey'].split('-')[0]
            row['scaffold'] = features['scaffold']
        row.update(policy_disposition=status, disposition_reason=reason)
        ledger.append(row)
        if row.get('full_key'):
            groups[row['full_key']].append(row)
    targets = []
    for key, evidence in sorted(groups.items()):
        supported = [r for r in evidence if r['policy_disposition'] == 'supported']
        tiers = sorted({r['evidence_tier'] for r in supported})
        conflict = any(r.get('material_contradiction') is True for r in evidence)
        structures = {r['canonical_smiles'] for r in supported}
        # Equivalent SMILES are permitted, but competing exact forms are not.
        valid = next(iter(supported), next((r for r in evidence if
                     r.get('canonical_smiles') and structure_features(
                         r['canonical_smiles'])['structure_inchikey'] == key), evidence[0]))
        target = {k: valid.get(k) for k in ('canonical_smiles', 'connectivity', 'scaffold')}
        positive = bool(set(tiers) & set(policy['main_positive_tiers']))
        permissive = bool(set(tiers) & set(policy['permissive_positive_tiers']))
        for task in ('model_1', 'model_2'):
            negative = any(r['evidence_tier'] in policy['negative_tiers'][task] and
                           ascertained(r) for r in supported)
            target[task + '_target'] = None if conflict else 1 if positive else 0 if negative else None
            target[task + '_permissive_target'] = (None if conflict else 1 if permissive
                                                  else 0 if negative else None)
        targets.append({**target, 'full_key': key, 'supported_evidence_tiers': tiers,
                        'supported_evidence_routes': sorted({r['evidence_route'] for r in supported}),
                        'source_lineage_ids': sorted({r['source_lineage_id'] for r in evidence
                                                     if r.get('lineage_verified') is True and
                                                     r.get('source_lineage_id')}),
                        'positive_precedence_applied': positive and any(t.startswith('N') for t in tiers),
                        'contradiction_status': 'held' if conflict else 'none',
                        'label_policy_id': policy['policy_id'],
                        'evidence_ids': [r['evidence_id'] for r in evidence],
                        'protected_source_ids': sorted({v for r in evidence for v in
                            r.get('protected_source_ids', [])}),
                        'negative_ascertainment_complete': any(ascertained(r) for r in supported),
                        'equivalent_representations': len(structures)})
    return ledger, targets


def run(evidence, output, policy_path=POLICY):
    evidence, policy_path = Path(evidence), Path(policy_path)
    rows = json.loads(evidence.read_text())
    policy = json.loads(policy_path.read_text())
    snapshots = [r['source_snapshot'] for r in rows if r.get('source_snapshot') and
                 Path(r['source_snapshot']).is_file()]
    with release(output, [evidence, policy_path, *snapshots]) as dest:
        ledger, targets = build(rows, policy)
        table(dest / 'evidence_ledger.csv', ledger, list(dict.fromkeys(
            [*LEDGER_FIELDS, *(k for r in ledger for k in r)])))
        table(dest / 'compound_labels.csv', targets, [*TARGET_FIELDS,
              'protected_source_ids', 'negative_ascertainment_complete', 'equivalent_representations'])
        table(dest / 'label_overlap_audit.csv', [r for r in targets if
              len(r['supported_evidence_tiers']) > 1], [*TARGET_FIELDS,
              'protected_source_ids', 'negative_ascertainment_complete', 'equivalent_representations'])
        table(dest / 'label_conflicts.csv', [r for r in ledger if
              r.get('material_contradiction')], list(dict.fromkeys([*LEDGER_FIELDS, *(k for r in ledger for k in r)])))
        for filename, subset in [('held_labels.csv', [r for r in ledger if
                                  r['policy_disposition'] == 'held']),
                                 ('excluded_labels.csv', [r for r in ledger if
                                  r.get('original_review_disposition') == 'Excluded'])]:
            table(dest / filename, subset, list(dict.fromkeys(
                [*LEDGER_FIELDS, *(k for r in ledger for k in r)])))
        summary = {'policy_id': policy['policy_id'], 'evidence_rows': len(ledger),
                   'exact_structures': len(targets),
                   'tiers': dict(Counter(r['evidence_tier'] for r in ledger
                                         if r['policy_disposition'] == 'supported')),
                   'held_reasons': dict(Counter(r['disposition_reason'] for r in ledger
                                               if r['policy_disposition'] == 'held')),
                   'tasks': {task: {str(value): sum(r[task + '_target'] == value for r in targets)
                                   for value in (0, 1, None)} for task in ('model_1', 'model_2')}}
        dump(dest / 'label_summary.json', summary)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence', type=Path, help='Reviewed long-form JSON evidence records')
    parser.add_argument('output', type=Path)
    parser.add_argument('--policy', type=Path, default=POLICY)
    args = parser.parse_args()
    print(json.dumps(run(args.evidence, args.output, args.policy), indent=2))
