"""Accept source-supported Model 1 memberships into a non-overwriting release."""

import copy
import json
import pickle
from collections import Counter
from datetime import date
from pathlib import Path

from rdkit import Chem

from allelochemical_labels import LEDGER_FIELDS, TARGET_FIELDS, build
from allelochemical_models import _fit_predict, profiles
from allelochemical_release import dump, release, table, verify_products
from data_sprint import sha256
from structure import structure_features

POLICY = Path(__file__).with_name('resources') / 'allelochemical_classification_policy_v4.json'


def prepare(prior, records, policy, reviewed_at, corpus):
    """Preserve prior evidence and ascertain only newly appended comparators."""
    if len({r['evidence_id'] for r in records}) != len(records):
        raise ValueError('Duplicate imported evidence IDs')
    existing = {r['evidence_id']: r for r in prior}
    additions = []
    for original in records:
        record = copy.deepcopy(original)
        smiles, key = record.get('canonical_smiles'), record.get('full_key')
        if bool(smiles) != bool(key):
            raise ValueError('Provide both structure and key, or neither')
        if smiles:
            molecule = Chem.MolFromSmiles(smiles)
            if molecule is None or Chem.MolToInchiKey(molecule) != key:
                raise ValueError('Source representation and full key disagree')
        old = existing.get(record['evidence_id'])
        if old is not None:
            if any(old.get(k) != v for k, v in record.items() if k != 'positive_search'):
                raise ValueError('Imported record changed; use the preceding base release')
        else:
            additions.append(record)
    _, targets = build(prior + additions, policy)
    positives = {r['full_key'] for r in targets if r['model_1_target'] == 1}
    for row in additions:
        key = row.get('full_key')
        if row['evidence_tier'] != 'C1' or not key:
            continue
        exact = [r for r in prior + additions if r.get('full_key') == key]
        row['positive_search'] = {
            'terms': sorted({r.get('compound_name') or key for r in exact}),
            'identifiers': [key], 'databases': ['complete accepted repository evidence including S1'],
            'date': reviewed_at, 'scope': 'repository_only_development',
            'corpus_sha256': {str(Path(p).resolve()): sha256(p) for p in corpus},
            'candidate_evidence_ids': sorted(r['evidence_id'] for r in exact if
                                           r['evidence_tier'] in {'P1', 'P2', 'P3', 'S1'}),
            'related_form_full_keys': sorted({r['full_key'] for r in prior + additions
                if r.get('full_key') and r['full_key'] != key and r['full_key'][:14] == key[:14]}),
            'review_outcome': 'qualifying_positive_found' if key in positives else
                              'no_qualifying_positive_found',
            'uncertainty': 'Repository-only ascertainment; not an exhaustive external search, '
                           'proof of inactivity or independence certification.',
        }
    return list(prior) + additions


def publish(base, records, audit, output, reviewed_at, inputs, source_summary, policy_path=None):
    """Include every usable accepted member in a fixed-profile research refit."""
    date.fromisoformat(reviewed_at)
    base, output = Path(base).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    verify_products(base)
    prior = json.loads((base / 'candidate_evidence.json').read_text())
    base_policy_path = base / 'label_policy.json'
    base_version = (json.loads(base_policy_path.read_text())['schema_version']
                    if base_policy_path.exists() else 1)
    if policy_path is None:
        default_version = json.loads(POLICY.read_text())['schema_version']
        policy_path = base_policy_path if base_version > default_version else POLICY
    policy_path = Path(policy_path)
    policy = json.loads(policy_path.read_text())
    if policy['schema_version'] < base_version:
        raise ValueError('Cannot downgrade the cumulative source-membership policy')
    _, previous = build(prior, policy)
    old = {r['full_key']: r for r in previous}
    inputs = [base / 'manifest.json', base / 'candidate_evidence.json', policy_path, *inputs]
    evidence = prepare(prior, records, policy, reviewed_at, inputs)
    ledger, targets = build(evidence, policy)
    by_id = {r['evidence_id']: r for r in ledger}
    by_key = {r['full_key']: r for r in targets}
    if any(by_key[k]['model_2_target'] != r['model_2_target'] for k, r in old.items()) or any(
            r['model_2_target'] is not None for k, r in by_key.items() if k not in old):
        raise ValueError('Source import unexpectedly changed Model 2')
    audit = copy.deepcopy(audit)
    for row in audit:
        record = by_id[row['evidence_id']]
        if record['policy_disposition'] not in {'supported', 'retained_membership'}:
            raise ValueError(f"Membership failed admission: {row['evidence_id']}")
        key = record.get('full_key')
        row.update(membership_accepted=True, full_key=key,
                   policy_disposition=record['policy_disposition'],
                   model_1_target=by_key.get(key, {}).get('model_1_target'),
                   feature_status=record['feature_status'])
        if key and row['model_1_target'] is None:
            raise ValueError(f"Resolved member lacks a target: {row['evidence_id']}")
    cohort = [r for r in targets if r['model_1_target'] is not None]
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in cohort}
    valid = [r for r in cohort if features[r['full_key']]['structure_status'] == 'valid']
    profile = next(p for p in profiles() if p['id'] == 'lr-combined-balanced')
    model, _ = _fit_predict(cohort, [], features, 'model_1_target', profile)
    unresolved = [r for r in audit if not r['full_key']]
    keys = sorted(r['full_key'] for r in valid)
    summary = {
        **source_summary, 'source_membership_rows': len(records),
        'accepted_membership_rows': len(audit), 'unresolved_membership_rows': len(unresolved),
        'new_evidence_records': len(evidence) - len(prior),
        'new_model_1_identities': sum(k not in old or old[k]['model_1_target'] is None
                                      for k, r in by_key.items() if r['model_1_target'] is not None),
        'model_1_classes': dict(Counter(str(r['model_1_target']) for r in cohort)),
        'training_structures': len(valid), 'feature_abstentions': len(cohort) - len(valid),
        'model_2_changed': False, 'model_scores_used_to_filter_data': False,
        'qualification_status': 'NOT_RUN', 'policy_id': policy['policy_id'],
    }
    with release(output, inputs) as dest:
        dump(dest / 'candidate_evidence.json', evidence)
        dump(dest / 'label_policy.json', policy)
        table(dest / 'membership_audit.csv', audit)
        table(dest / 'unresolved_memberships.csv', unresolved, list(audit[0]) if audit else [])
        table(dest / 'evidence_ledger.csv', ledger,
              list(dict.fromkeys([*LEDGER_FIELDS, *(k for r in ledger for k in r)])))
        table(dest / 'compound_labels.csv', targets,
              list(dict.fromkeys([*TARGET_FIELDS, *(k for r in targets for k in r)])))
        table(dest / 'negative_ascertainment.csv', [
            {'evidence_id': r['evidence_id'], **r['positive_search']} for r in evidence
            if r['evidence_id'] in {v['evidence_id'] for v in records} and r.get('positive_search')])
        dump(dest / 'summary.json', summary)
        with (dest / 'model_1_raw_development_candidate.pkl').open('wb') as stream:
            pickle.dump({'model': model, 'profile': profile, 'training_keys': keys}, stream)
        dump(dest / 'model_1_raw_development_candidate.json', {
            'profile': profile, 'training_keys': keys,
            'feature_abstention_keys': sorted(r['full_key'] for r in cohort
                                             if r['full_key'] not in keys),
            'accepted_unresolved_membership_ids': sorted(r['evidence_id'] for r in unresolved),
            'policy_id': policy['policy_id'], 'calibration': 'raw',
            'artifact_sha256': sha256(dest / 'model_1_raw_development_candidate.pkl'),
            'operating_rule_frozen': False, 'qualification_status': 'NOT_RUN',
            'warning': 'Trusted local pickle only. Fixed-profile research refit; '
                       'membership acceptance is independent of model scores.',
        })
    return summary
