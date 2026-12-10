"""Import user-verified Markdown compound tables into a fresh Model 1 release.

Identity review is an explicit input; membership is already verified by the user.
The inventory command prepares that review without network access. Import keeps
every table row, deduplicates training by full InChIKey, and refits the existing
fixed Model 1 profile. No model score filters membership.
"""

import argparse
import hashlib
import json
import pickle
import re
import shutil
from collections import Counter
from datetime import date
from pathlib import Path

from rdkit import Chem

from allelochemical_labels import LEDGER_FIELDS, TARGET_FIELDS, build
from allelochemical_models import _fit_predict, profiles
from allelochemical_reconcile import normalize
from allelochemical_release import dump, release, table, verify_products
from data_sprint import sha256
from structure import structure_features

POLICY = Path(__file__).with_name('resources') / 'allelochemical_classification_policy_v3.json'
BOOK = 'doi:10.1007/978-3-030-40807-7'


def parse_review(path):
    """Read every Compound table, including reference-title evidence, with line locators."""
    section, headers, rows = '', None, []
    for line_number, line in enumerate(Path(path).read_text().splitlines(), 1):
        if line.lstrip().startswith('#'):
            section = line.lstrip('# ').replace('**', '')
        if not line.strip().startswith('|'):
            headers = None
            continue
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]
        if all(re.fullmatch(r':?-+:?', c.replace(' ', '')) for c in cells):
            continue
        if cells[0].casefold() == 'compound':
            headers = cells
            continue
        if headers is None:
            raise ValueError(f'Unrecognized table at line {line_number}')
        if len(cells) != len(headers) or not cells[0]:
            raise ValueError(f'Malformed compound row at line {line_number}')
        name = cells[0]
        row_id = 'book-review:' + hashlib.sha256(
            (section + '\n' + name).encode()).hexdigest()[:24]
        rows.append({'row_id': row_id, 'compound_name': name, 'section': section,
                     'line_number': line_number, 'source_quote': line,
                     'source_cells': dict(zip(headers, cells, strict=True)),
                     'source_locator': f'{section}; line {line_number}'})
    if not rows or len({r['row_id'] for r in rows}) != len(rows):
        raise ValueError('Empty review or duplicate compound rows within a section')
    return rows


def inventory(review, base, output):
    """Suggest exact-name candidates; a suggestion never adopts an identity."""
    review, base = Path(review).resolve(), Path(base).resolve()
    verify_products(base)
    prior = json.loads((base / 'candidate_evidence.json').read_text())
    index = {}
    for record in prior:
        if record.get('compound_name') and record.get('full_key'):
            index.setdefault(normalize(record['compound_name']), {})[record['full_key']] = record
    rows = parse_review(review)
    identities = {}
    for row in rows:
        name = row['compound_name']
        candidates = list(index.get(normalize(name), {}).values())
        identities[row['row_id']] = {
            'compound_name': name, 'canonical_smiles': None, 'full_key': None,
            'rationale': '', 'candidates': [{k: r.get(k) for k in
                ('compound_name', 'canonical_smiles', 'full_key', 'evidence_id')}
                for r in candidates]}
    with release(output, [review, base / 'manifest.json']) as dest:
        table(dest / 'table_inventory.csv', rows)
        dump(dest / 'identity_review_template.json', {
            'review_sha256': sha256(review), 'snapshots': {}, 'identities': identities})
    return {'table_rows': len(rows), 'identity_review_required': True}


def validate_identities(rows, review, identities):
    if identities.get('review_sha256') != sha256(review):
        raise ValueError('Identity review was prepared for a different source hash')
    mappings = identities['identities']
    if set(mappings) != {r['row_id'] for r in rows}:
        raise ValueError('Identity review must account for every table row exactly once')
    for path, digest in identities.get('snapshots', {}).items():
        if sha256(path) != digest:
            raise ValueError(f'Identity snapshot hash mismatch: {path}')
    for row in rows:
        mapping = mappings[row['row_id']]
        if mapping['compound_name'] != row['compound_name'] or not mapping.get('rationale'):
            raise ValueError('Missing identity rationale or changed source name')
        smiles, key = mapping.get('canonical_smiles'), mapping.get('full_key')
        if mapping.get('skip') is True and (smiles or key or not mapping.get('skip_reason')):
            raise ValueError('A user-skipped row requires a reason and no assigned structure')
        if bool(smiles) != bool(key):
            raise ValueError('Identity requires both SMILES and full InChIKey, or neither')
        if smiles:
            molecule = Chem.MolFromSmiles(smiles)
            if molecule is None or Chem.MolToInchiKey(molecule) != key:
                raise ValueError(f"Identity mismatch: {row['compound_name']}")


def prepare(rows, mappings, prior, policy, source, reviewed_at):
    """Append stable source evidence IDs; preserve all prior evidence verbatim."""
    _, old_targets = build(prior, policy)
    old = {r['full_key']: r for r in old_targets}
    existing = {r['evidence_id']: r for r in prior}
    evidence, audit = list(prior), []
    for row in rows:
        mapping = mappings[row['row_id']]
        key, smiles = mapping.get('full_key'), mapping.get('canonical_smiles')
        if mapping.get('skip') is True:
            if row['row_id'] in existing:
                raise ValueError('Skipped row already exists in base; use the preceding base release')
            audit.append({**row, 'full_key': None, 'canonical_smiles': None,
                          'identity_rationale': mapping['rationale'],
                          'action': 'skipped_by_user', 'membership_accepted': False,
                          'representation_status': 'skipped', 'skip_reason': mapping['skip_reason']})
            continue
        record = {
            'evidence_id': row['row_id'],
            'compound_name': mapping.get('resolved_name', row['compound_name']),
            'source_compound_name': row['compound_name'],
            'full_key': key, 'canonical_smiles': smiles, 'evidence_tier': 'S1' if key else 'U',
            'evidence_route': 'user_verified_book_review_membership',
            'source_id': BOOK, 'source_locator': row['source_locator'],
            'source_quote': row['source_quote'], 'source_cells': row['source_cells'],
            'source_snapshot': str(source), 'source_sha256': sha256(source),
            'primary_status': 'reviewed_traceable_secondary',
            'identity_status': 'exact_form_verified' if key else 'unresolved',
            'identity_resolution_rationale': mapping['rationale'],
            'membership_verified': True, 'membership_group': 'allelochemical',
            'membership_assertion': 'explicit',
            'membership_rationale': 'User reviewed all chapters, tables and bibliographies '
                                    'and verified these table entries as allelopathic compounds.',
            'scope_admission': 'classification_route' if key else 'accepted_scoped_claim',
            'original_review_disposition': 'user_verified_membership',
            'reviewer': 'User membership verification; Codex source-name mapping',
            'review_date': reviewed_at,
            'source_dependency_status': 'reviewed_traceable_secondary',
            'lineage_verified': False,
            'uncertainty': 'Source-level membership; no new primary assay, exact tested-lot, '
                           'universal efficacy or safety assertion. ' + mapping['rationale'],
        }
        if row['row_id'] in existing:
            previous = existing[row['row_id']]
            # A repeated import is a no-op; a revised mapping requires a new review/version.
            if any(previous.get(k) != record.get(k) for k in (
                    'full_key', 'canonical_smiles', 'source_sha256', 'source_quote',
                    'identity_resolution_rationale')):
                raise ValueError('Existing imported evidence changed; use the preceding base release')
            action = 'already_imported'
        else:
            evidence.append(record)
            target = old.get(key, {}).get('model_1_target')
            action = ('representation_unresolved' if not key else 'already_positive' if target == 1
                      else 'comparator_to_positive' if target == 0
                      else 'existing_identity_new_positive' if key in old else 'new_identity')
        audit.append({**row, 'full_key': key, 'canonical_smiles': smiles,
                      'resolved_compound_name': record['compound_name'],
                      'identity_rationale': mapping['rationale'], 'action': action,
                      'membership_accepted': True,
                      'representation_status': 'resolved' if key else 'unresolved'})
    return evidence, audit, old


def run(review, base, identity_review, output, reviewed_at, profile_id='lr-combined-balanced'):
    date.fromisoformat(reviewed_at)
    review, base, identity_review, output = (
        Path(p).resolve() for p in (review, base, identity_review, output))
    if output.exists():
        raise FileExistsError(output)
    verify_products(base)
    identities = json.loads(identity_review.read_text())
    rows = parse_review(review)
    validate_identities(rows, review, identities)
    # Keep a content-addressed immutable copy outside the atomic output directory,
    # so build() can validate it and evidence paths survive publication/notes edits.
    snapshots = output.parent / 'source-snapshots'
    snapshots.mkdir(parents=True, exist_ok=True)
    source = snapshots / (sha256(review) + '.md')
    if source.exists() and sha256(source) != sha256(review):
        raise ValueError('Frozen source snapshot changed')
    if not source.exists():
        shutil.copyfile(review, source)
    policy_path = POLICY
    base_policy = base / 'label_policy.json'
    if base_policy.exists() and json.loads(base_policy.read_text())['schema_version'] > 3:
        policy_path = base_policy
    policy = json.loads(policy_path.read_text())
    prior = json.loads((base / 'candidate_evidence.json').read_text())
    evidence, audit, old = prepare(rows, identities['identities'], prior, policy, source, reviewed_at)
    ledger, targets = build(evidence, policy)
    by_id = {r['evidence_id']: r for r in ledger}
    by_key = {r['full_key']: r for r in targets}
    for row in audit:
        if not row['membership_accepted']:
            row['policy_disposition'] = 'skipped_by_user'
            row['model_1_target'] = None
            continue
        row['policy_disposition'] = by_id[row['row_id']]['policy_disposition']
        row['model_1_target'] = by_key.get(row['full_key'], {}).get('model_1_target')
        if row['full_key'] and row['model_1_target'] != 1:
            raise ValueError(f"Resolved verified member failed positive admission: {row['compound_name']}")
    if any(by_key[k]['model_2_target'] != r['model_2_target'] for k, r in old.items()):
        raise ValueError('Book import unexpectedly changed Model 2')
    cohort = [r for r in targets if r['model_1_target'] is not None]
    features = {r['full_key']: structure_features(r['canonical_smiles']) for r in cohort}
    valid = [r for r in cohort if features[r['full_key']]['structure_status'] == 'valid']
    profile = next(p for p in profiles() if p['id'] == profile_id)
    model, _ = _fit_predict(cohort, [], features, 'model_1_target', profile)
    covered = {r['full_key'] for r in audit if r['full_key']}
    unresolved = [r for r in audit if r['membership_accepted'] and not r['full_key']]
    new_positives = covered - {k for k, r in old.items() if r['model_1_target'] == 1}
    summary = {
        'table_rows': len(rows),
        'accepted_membership_rows': sum(r['membership_accepted'] for r in audit),
        'user_skipped_rows': sum(not r['membership_accepted'] for r in audit),
        'resolved_rows': sum(bool(r['full_key']) for r in audit),
        'unresolved_rows': len(unresolved),
        'review_unique_full_keys': len(covered), 'new_model_1_positives': len(new_positives),
        'actions': dict(Counter(r['action'] for r in audit)),
        'model_1_classes': dict(Counter(str(r['model_1_target']) for r in cohort)),
        'training_structures': len(valid), 'cohort_feature_abstentions': len(cohort) - len(valid),
        'model_2_changed': False, 'model_scores_used_to_filter_data': False,
        'qualification_status': 'NOT_RUN', 'policy_id': policy['policy_id'],
    }
    inputs = [review, source, identity_review, base / 'manifest.json',
              base / 'candidate_evidence.json', policy_path, *identities.get('snapshots', {})]
    with release(output, inputs) as dest:
        shutil.copyfile(review, dest / 'source_review.md')
        dump(dest / 'identity_review.json', identities)
        dump(dest / 'label_policy.json', policy)
        dump(dest / 'candidate_evidence.json', evidence)
        table(dest / 'membership_audit.csv', audit)
        table(dest / 'unresolved_memberships.csv', unresolved,
              list(dict.fromkeys(k for r in audit for k in r)))
        table(dest / 'evidence_ledger.csv', ledger,
              list(dict.fromkeys([*LEDGER_FIELDS, *(k for r in ledger for k in r)])))
        table(dest / 'compound_labels.csv', targets,
              list(dict.fromkeys([*TARGET_FIELDS, *(k for r in targets for k in r)])))
        dump(dest / 'summary.json', summary)
        training_keys = sorted(r['full_key'] for r in valid)
        with (dest / 'model_1_raw_development_candidate.pkl').open('wb') as stream:
            pickle.dump({'model': model, 'profile': profile, 'training_keys': training_keys}, stream)
        dump(dest / 'model_1_raw_development_candidate.json', {
            'profile': profile, 'training_keys': training_keys,
            'feature_abstention_keys': sorted(r['full_key'] for r in cohort
                                            if r['full_key'] not in training_keys),
            'accepted_unresolved_membership_ids': sorted(r['row_id'] for r in unresolved),
            'user_skipped_membership_ids': sorted(r['row_id'] for r in audit
                                                  if not r['membership_accepted']),
            'artifact_sha256': sha256(dest / 'model_1_raw_development_candidate.pkl'),
            'policy_id': policy['policy_id'], 'source_review_sha256': sha256(review),
            'calibration': 'raw', 'operating_rule_frozen': False,
            'qualification_status': 'NOT_RUN',
            'warning': 'Trusted local pickle only. Fixed-profile research refit; '
                       'unresolved memberships remain accepted with representation abstention.',
        })
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    inspect = commands.add_parser('inventory', help='Prepare an offline identity review template')
    for name in ('review', 'base', 'output'):
        inspect.add_argument(name, type=Path)
    adopt = commands.add_parser('import', help='Accept every row and refit Model 1')
    for name in ('review', 'base', 'identity_review', 'output'):
        adopt.add_argument(name, type=Path)
    adopt.add_argument('--reviewed-at', required=True, help='ISO date of user membership verification')
    adopt.add_argument('--profile', default='lr-combined-balanced')
    args = parser.parse_args()
    if args.command == 'inventory':
        result = inventory(args.review, args.base, args.output)
    else:
        result = run(args.review, args.base, args.identity_review, args.output,
                     args.reviewed_at, args.profile)
    print(json.dumps(result, indent=2))
