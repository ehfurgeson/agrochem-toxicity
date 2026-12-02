"""Mine existing verified holdings into an auditable policy-review queue."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from allelochemical_labels import POLICY, build
from allelochemical_release import dump, release, table, verify_products
from data_sprint import read_csv, sha256
from evidence_models import merged_groups
from structure import structure_features


def registry(targets, exposure=None):
    """Reuse transitive union for chemistry and verified original-study edges.

    ACYCLIC is a valid absence of rings, not a shared scaffold. Missing lineage
    and historical exposure remain explicit uncertainty, never independence.
    """
    exposure = exposure or {}
    edges, owners = [], []
    for row in sorted(targets, key=lambda r: r['full_key']):
        key = row['full_key']
        tokens = [('key', key)]
        if row.get('connectivity'):
            tokens.append(('connectivity', row['connectivity']))
        if row.get('scaffold') and row['scaffold'] != 'ACYCLIC':
            tokens.append(('scaffold', row['scaffold']))
        tokens.extend(('source_dependence', value) for value in row.get('protected_source_ids', []))
        tokens.extend(('lineage', value) for value in row.get('source_lineage_ids', []))
        for axis, value in tokens:
            edges.append({'connectivity': key, 'scaffold': f'{axis}:{value}'})
            owners.append(key)
    joined = merged_groups(edges) if edges else []
    by_key = dict(zip(owners, joined, strict=True))
    result = []
    for row in sorted(targets, key=lambda r: r['full_key']):
        key = row['full_key']
        result.append({**row, 'global_group': by_key[key],
                       'independence_verified': bool(row.get('source_lineage_ids')) and
                       bool(row.get('connectivity')) and bool(row.get('scaffold')),
                       'historical_exposure': exposure.get(key, 'unknown')})
    # Uncertainty or previous exposure anywhere in a component protects both tasks.
    for row in result:
        component = [r for r in result if r['global_group'] == row['global_group']]
        row['group_unused_verified'] = all(r['historical_exposure'] == 'unused_verified'
                                          and r['independence_verified'] for r in component)
    return result


def summarize(targets):
    records = registry(targets)
    tasks = {}
    neighbors = []
    features = {r['full_key']: structure_features(r.get('canonical_smiles')) for r in targets}
    for task in ('model_1', 'model_2'):
        cohort = [r for r in records if r[task + '_target'] is not None]
        groups = defaultdict(list)
        for row in cohort:
            groups[row['global_group']].append(row)
        tasks[task] = {
            'positives': sum(r[task + '_target'] == 1 for r in cohort),
            'negatives': sum(r[task + '_target'] == 0 for r in cohort),
            'connectivity_groups': len({r['connectivity'] for r in cohort if r.get('connectivity')}),
            'scaffold_groups': len({r['scaffold'] for r in cohort if r.get('scaffold')}),
            'verified_lineages': len({v for r in cohort for v in r['source_lineage_ids']}),
            'joint_groups': len(groups), 'largest_group': max(map(len, groups.values()), default=0),
            'class_bearing_groups': {str(c): sum(any(r[task + '_target'] == c for r in g)
                                                for g in groups.values()) for c in (0, 1)},
            'untouched_qualification_groups': len({r['global_group'] for r in cohort
                                                   if r['group_unused_verified']}),
            'valid_features': sum(features[r['full_key']]['structure_status'] == 'valid'
                                  for r in cohort),
            'status': 'SUPPORTED_INVENTORY' if all(any(r[task + '_target'] == c
                       for r in cohort) for c in (0, 1)) else 'INSUFFICIENT_LABEL_SUPPORT',
        }
        positives = [r for r in cohort if r[task + '_target'] == 1 and
                     features[r['full_key']]['fingerprint'] is not None]
        for row in (r for r in cohort if r[task + '_target'] == 0):
            fp = features[row['full_key']]['fingerprint']
            comparisons = []
            if fp is not None:
                a = np.array(fp, dtype=bool)
                for positive in positives:
                    b = np.array(features[positive['full_key']]['fingerprint'], dtype=bool)
                    comparisons.append((float(np.sum(a & b) / max(1, np.sum(a | b))),
                                        positive['full_key']))
            best = max(comparisons, default=(None, None))
            neighbors.append({'task': task, 'full_key': row['full_key'],
                              'max_positive_tanimoto': best[0], 'nearest_positive': best[1],
                              'role': 'inventory_diagnostic_not_applicability_threshold'})
    return tasks, records, neighbors


def mine(adoption, dietary, historical):
    """Preserve scoped native claims; never promote confirmed provider rows to P2."""
    adoption, dietary, historical = map(Path, (adoption, dietary, historical))
    inputs, evidence, holdings = [], [], []
    for directory in (adoption, dietary, historical):
        verify_products(directory)
        inputs.append(directory / 'manifest.json')
    families = read_csv(adoption / 'family_summary.csv')
    inputs.append(adoption / 'family_summary.csv')
    ledger = read_csv(adoption / 'adopted_review_ledger.csv')
    inputs.append(adoption / 'adopted_review_ledger.csv')
    reviews = {r['review_id']: r for r in ledger}
    for family in families:
        path = adoption / family['confirmed_file']
        rows = read_csv(path)
        if len(rows) != int(family['Confirmed']):
            raise ValueError('Confirmed family count mismatch')
        inputs.append(path)
        holdings.append({'family': family['family'], 'rows': len(rows),
                         'confirmed_claims': int(family['Confirmed']),
                         'held_claims': int(family['Held']), 'source_path': str(path),
                         'sha256': sha256(path),
                         'primary_statuses': dict(Counter(r.get('adopted_primary_status') for r in rows))})
        if family['family'] not in {'Selected', 'Plant compounds', 'Plant baseline', 'Plant expanded',
                                     'ECOTOX response', 'ECOTOX potency', 'Pulegone', 'Eugenol'}:
            continue
        for ordinal, row in enumerate(rows):
            review = reviews[row['adopted_review_id']]
            key = row.get('full_key') or row.get('inchikey')
            if not key:
                continue
            evidence.append({
                'evidence_id': f"adopted:{family['family']}:{ordinal}", 'full_key': key,
                'canonical_smiles': row.get('canonical_smiles') or row.get('smiles'),
                'compound_name': row.get('chemical_name') or row.get('query'),
                'evidence_tier': 'U', 'evidence_route': 'scoped_adopted_claim',
                'source_id': row.get('reference_id') or review['review_id'],
                'source_locator': row.get('source_locator') or review['claim_scope'],
                'source_sha256': sha256(path), 'primary_status': review['primary_status'],
                'identity_status': 'requires_policy_review',
                'native_value': next((row[k] for k in ('native_value', 'observed_response',
                    'potency_value', 'value') if row.get(k) not in (None, '')), None),
                'native_unit': next((row[k] for k in ('native_unit', 'response_unit',
                    'potency_unit', 'unit') if row.get(k) not in (None, '')), None),
                'native_qualifier': row.get('native_qualifier', row.get('qualifier')), 'endpoint': row.get('endpoint'),
                'plant_species': row.get('plant_species'), 'dose': row.get('dose', row.get('concentration')),
                'dose_basis': row.get('dose_unit', row.get('concentration_unit')),
                'duration': row.get('duration'), 'control_basis': row.get('control_context'),
                'original_review_disposition': review['decision'],
                'adoption_id': review['adoption_id'], 'reviewer': review['original_reviewer'],
                'review_date': review['review_date_utc'], 'claim_scope': review['claim_scope'],
                'uncertainty': review['remaining_uncertainty_json'],
                'source_record_json': row,
                'candidate_route': 'N1' if family['family'] == 'Selected' and
                    row.get('chemical_group') == 'herbicide' else 'policy_review_required',
            })
    identities = dietary / 'identity_checks.csv'
    inputs.append(identities)
    food = read_csv(identities)
    if len(food) != 200 or len({r['supplied_inchikey'] for r in food}) != 200:
        raise ValueError('Expected the accepted 200 exact dietary identities')
    for row in food:
        evidence.append({
            'evidence_id': f"dietary:{row['compound_id']}", 'full_key': row['supplied_inchikey'],
            'canonical_smiles': row['supplied_smiles'], 'compound_name': row['name'],
            'evidence_tier': 'N2', 'evidence_route': 'accepted_dietary_200_membership',
            'source_id': 'accepted-dietary-200-2026-11-05', 'source_locator': row['source_line'],
            'source_snapshot': str(identities), 'source_sha256': sha256(identities),
            'primary_status': 'accepted_cohort_membership',
            'identity_status': 'exact_form_verified' if row['key_agrees'].lower() == 'true'
                               else 'unresolved',
            'accepted_dietary_membership': True, 'original_review_disposition': 'accepted cohort',
            'reviewer': 'historical user-reported cohort; computational identity audit',
            'review_date': '2026-11-05', 'uncertainty': row['benignity_provenance'],
            'positive_search': {},
        })
    # Historical evidence is mined as a separate review queue, retaining original
    # decisions and all caveats; categorical inactivity is never inferred.
    for name in ('adoption_ledger.csv', 'origin_evidence.csv', 'activity_observations.csv',
                 'accepted_activity_features.csv', 'identity_holds.csv'):
        path = historical / name
        rows = read_csv(path)
        inputs.append(path)
        holdings.append({'family': 'historical:' + name, 'rows': len(rows),
                         'source_path': str(path), 'sha256': sha256(path)})
    historical_rows = read_csv(historical / 'adoption_ledger.csv')
    features = {r['compound_id']: r for r in read_csv(historical / 'accepted_activity_features.csv')}
    natural = {r['compound_id'] for r in historical_rows if r['axis'] == 'origin' and
               r['adoption_status'] == 'accepted' and r['adopted_decision'] == 'natural'}
    for i, row in enumerate(historical_rows):
        feature = features.get(row['compound_id'])
        if feature is None or row['axis'] != 'activity':
            continue
        tentative = row['compound_id'] in natural and row['adopted_decision'] == 'active'
        evidence.append({
            'evidence_id': f'historical:{i}', 'full_key': feature['structure_inchikey'],
            'canonical_smiles': feature['canonical_structure'], 'compound_name': row['name'],
            'evidence_tier': 'P3' if tentative else 'U',
            'evidence_route': 'historical_condition_specific_categorical_response',
            'source_id': row['adopted_policy'], 'source_locator': row['source_locator'],
            'primary_status': 'experimental_support_uncertain',
            'identity_status': 'exact_form_verified' if
                row['identity_status'] == 'source_structure_checked_matches' else 'unresolved',
            'natural_occurrence_supported': row['compound_id'] in natural,
            'reported_inhibition': row['adopted_decision'] == 'active',
            'original_review_disposition': row['adopted_decision'],
            'adoption_id': row['approval_basis'], 'reviewer': row['reviewer'],
            'review_date': row['review_date'], 'uncertainty': row['rationale'],
            'source_record_json': row,
        })
    return evidence, holdings, inputs


def run(adoption, dietary, historical, output, additions=None):
    evidence, holdings, inputs = mine(adoption, dietary, historical)
    if additions is not None:
        additions = Path(additions)
        evidence.extend(json.loads(additions.read_text()))
        inputs.append(additions)
    ledger, targets = build(evidence)
    tasks, groups, neighbors = summarize(targets)
    availability_path = Path(adoption) / 'source_availability.csv'
    availability = read_csv(availability_path)
    with release(output, [*inputs, POLICY, availability_path]) as dest:
        dump(dest / 'candidate_evidence.json', evidence)
        table(dest / 'holdings.csv', holdings)
        table(dest / 'source_availability.csv', availability)
        table(dest / 'global_group_registry.csv', groups)
        table(dest / 'hard_negative_neighbors.csv', neighbors,
              ['task', 'full_key', 'max_positive_tanimoto', 'nearest_positive', 'role'])
        table(dest / 'review_queue.csv', [
            {'evidence_id': r['evidence_id'], 'full_key': r['full_key'],
             'candidate_route': r.get('candidate_route', r['evidence_tier']),
             'reason': r['disposition_reason'], 'uncertainty': r.get('uncertainty')}
            for r in ledger if r['policy_disposition'] != 'supported' or
            r['evidence_tier'].startswith('N')])
        summary = {'tasks': tasks, 'evidence_rows_before_deduplication': len(evidence),
                   'exact_structures': len(targets),
                   'supported_tiers': dict(Counter(r['evidence_tier'] for r in ledger
                                                   if r['policy_disposition'] == 'supported')),
                   'source_availability_counts': dict(Counter(r['availability'] for r in availability)),
                   'scoped_confirmed_plant_structures': verify_products(adoption).get(
                       'confirmed_plant_evidence_structures'),
                   'limitations': ['Provider and inventory confirmations are not primary evidence',
                                   'Negative positive-evidence ascertainment remains incomplete',
                                   'Historical exposure is unverified; no untouched qualification groups',
                                   'Chemical-family/domain diagnostics require eligible classes'],
                   'status': 'INSUFFICIENT_LABEL_SUPPORT'}
        dump(dest / 'inventory.json', summary)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('adoption', 'dietary', 'historical', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--additions', type=Path, help='Separately reviewed additional evidence JSON')
    args = parser.parse_args()
    print(json.dumps(run(args.adoption, args.dietary, args.historical, args.output, args.additions), indent=2))
