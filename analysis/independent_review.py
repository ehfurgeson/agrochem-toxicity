"""Adopt user-attested review decisions as fresh, scoped evidence views."""

import argparse
import json
import re
import shutil
import tempfile
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from accepted_plant import ecotox_context_support
from data_sprint import read_csv, sha256, write_csv

CHECKS = ('identity', 'value', 'context', 'lineage')
DECISIONS = {'Confirmed', 'Held', 'Excluded', 'Correction'}
CHECK_STATES = {'Pass', 'Fail', 'Unclear', 'Not applicable'}
LEDGER = ('review_id', 'family', 'native_record_id', 'full_key', 'decision', 'claim_scope',
          'source_status', 'primary_status', 'checks_json', 'original_reviewer',
          'review_date_utc', 'adoption_id', 'adoption_basis', 'remaining_uncertainty_json',
          'next_action', 'notes', 'original_record_json')


def jsonl(path):
    with Path(path).open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def packet_records(packet):
    """Bind IDs to the exact original source row, never to current sort order."""
    headers, records = packet['headers'], {}
    for dataset in packet['datasets']:
        for values in dataset['rows']:
            row = dict(zip(headers, values, strict=True))
            rid = row['Review ID']
            if rid in records or not rid.startswith(dataset['name'] + ':'):
                raise ValueError('Duplicate or inconsistent packet review ID')
            records[rid] = {'family': dataset['name'], 'source_file': row['Source file'],
                            'source_row': row['Source row'], 'native_id': row['Native record ID'],
                            'original': json.loads(row['Original record JSON'])}
    return records


def validate_reviews(reviews, records, coverage):
    indexed = {}
    for review in reviews:
        rid = review['review_id']
        if rid in indexed or rid not in records:
            raise ValueError('Duplicate or orphan review ID')
        if review['decision'] not in DECISIONS:
            raise ValueError('Unknown review decision')
        for name in CHECKS:
            check = review.get('checks', {}).get(name, {})
            if check.get('status') not in CHECK_STATES or not check.get('reason', '').strip():
                raise ValueError('Each review needs four explicit, reasoned checks')
        if not review.get('reviewer', '').strip() or not review.get('claim_scope', '').strip():
            raise ValueError('Review attribution and claim scope required')
        datetime.fromisoformat(review['review_date_utc'])
        if review['decision'] in {'Held', 'Correction'} and not review.get('next_action', '').strip():
            raise ValueError('Held/correction decisions need a next action')
        if review['field_diffs'] and review['decision'] not in {'Held', 'Correction'}:
            raise ValueError('Unresolved field changes cannot silently enter confirmed views')
        expected_row = int(rid.rsplit(':', 1)[1]) + 6
        if review['workbook_row'] != expected_row:
            raise ValueError('Review workbook row/ID disagreement')
        original = records[rid]['original']
        transcription = review.get('independent_transcription', {})
        for key in ('full_key', 'source_record_id', 'observation_id', 'dtxsid'):
            if transcription.get(key) and original.get(key) and transcription[key] != original[key]:
                raise ValueError('Review identity disagrees with frozen packet')
        indexed[rid] = review
    if set(indexed) != set(records):
        raise ValueError('Review must cover every frozen packet ID exactly once')
    counts = dict(Counter(r['decision'] for r in reviews))
    if (coverage['expected_total'] != len(records) or coverage['reviewed_total'] != len(reviews)
            or coverage['decisions'] != counts):
        raise ValueError('Coverage summary disagrees with record-level decisions')
    families = Counter(r['family'] for r in records.values())
    if set(coverage['by_sheet']) != set(families):
        raise ValueError('Coverage family set disagrees with packet')
    for family, count in families.items():
        if coverage['by_sheet'][family] != {'expected': count, 'reviewed': count}:
            raise ValueError('Family coverage count disagreement')
        if 'by_sheet_decision' in coverage and coverage['by_sheet_decision'][family] != dict(
                Counter(r['decision'] for rid, r in indexed.items()
                        if records[rid]['family'] == family)):
            raise ValueError('Family decision summary disagrees with record-level review')
    return indexed


def validate_native(native, audit):
    expected = {r['source_record_id']: r for r in audit if r['status'] == 'outside_frame'}
    indexed = {}
    for row in native:
        rid = row['source_record_id']
        if rid in indexed or rid not in expected:
            raise ValueError('Duplicate/orphan outside-frame review')
        if row['endpoint'] != expected[rid]['endpoint'] or row['status'] != 'outside_frame':
            raise ValueError('Native review disagrees with original disposition')
        indexed[rid] = row
    if set(indexed) != set(expected):
        raise ValueError('Outside-frame review coverage incomplete')


def source_availability(registry, source_map, inputs):
    result = []
    for index, source in enumerate(registry, 1):
        declared = source.get('raw_artifact_path') or ''
        mapped = source_map.get(declared)
        expected = source.get('sha256') or ''
        path = Path(mapped) if mapped else None
        digest = sha256(path) if path and path.is_file() else ''
        if digest and expected and digest != expected:
            raise ValueError('Mapped review source hash mismatch')
        if digest:
            inputs[str(path)] = digest
        status = ('local_hash_verified' if digest and expected else
                  'local_available_no_review_hash' if digest else
                  'bibliographic_only' if source.get('retrieval_level') == 'bibliographic_only' else
                  'not_supplied_in_handoff')
        result.append({'source_index': index, 'declared_path': declared,
                       'resolved_path': str(path) if path else '', 'declared_sha256': expected,
                       'observed_sha256': digest, 'availability': status,
                       'source_kind': source.get('source_kind', ''),
                       'retrieval_level': source.get('retrieval_level', '')})
    return result


def write_records(path, records):
    fields = list(dict.fromkeys(k for r in records for k in r))
    write_csv(path, records, fields or ['adopted_review_id'])


def stable_key(row):
    for field in ('observation_id', 'raw_record_id', 'source_record_id', 'compound_id',
                  'dtxsid', 'interaction_id', 'full_key'):
        if row.get(field):
            return field, row[field]
    for field in ('residue_literal', 'entity_id'):
        if row.get('pdb_id') and row.get(field):
            return 'pdb_id/' + field, row['pdb_id'], row[field]
    raise ValueError('Original source record needs a stable scientific identifier')


def inventory_counts(records, reviews):
    """Membership confirmation stays distinct from quantitative evidence review."""
    plant_families = {'Plant baseline', 'Plant expanded', 'ECOTOX response',
                      'ECOTOX potency', 'Pulegone', 'Eugenol'}
    present = {r['family'] for r in records.values()}
    if not plant_families | {'Plant compounds', 'Selected', 'Oral compounds'} <= present:
        return {}
    groups = {family: set() for family in present}
    confirmed_plant = set()
    for rid, item in records.items():
        row = item['original']
        key = row.get('full_key') or row.get('inchikey')
        if key:
            groups[item['family']].add(key)
            if item['family'] in plant_families and reviews[rid]['decision'] == 'Confirmed':
                confirmed_plant.add(key)
    plant = set.union(*(groups[family] for family in plant_families))
    if plant != groups['Plant compounds']:
        raise ValueError('Plant inventory does not equal the source-view union')
    for item in records.values():
        if item['family'] != 'Plant compounds':
            continue
        row = item['original']
        expected = {family for family in plant_families if row['full_key'] in groups[family]}
        if set(row['memberships'].split('; ')) != expected:
            raise ValueError('Plant inventory membership disagrees with original source views')
    return {'original_core_structures': len(plant | groups['Selected'] | groups['Oral compounds']),
            'original_plant_structures': len(plant),
            'confirmed_plant_evidence_structures': len(confirmed_plant),
            'recomputed_inventory_membership_disagreements': 0}


def run(deliverables, packet_path, approval_path, output):
    deliverables, packet_path, approval_path, output = map(
        Path, (deliverables, packet_path, approval_path, output))
    approval = json.loads(approval_path.read_bytes())
    if (approval.get('scope') != 'adopt_record_level_independent_review_decisions'
            or not all(approval.get(k) for k in ('approval_id', 'reviewer', 'statement'))):
        raise ValueError('Explicit human adoption assertion required')
    date.fromisoformat(approval['review_date'])
    paths = [approval_path, packet_path, *[deliverables / n for n in (
        'review_results.jsonl', 'native_review_results.jsonl', 'coverage.json',
        'corrections.csv', 'held_queue.csv', 'source_registry.jsonl', 'review_report.md',
        'inventory_coverage.json')]]
    before = {str(p): sha256(p) for p in paths}
    for path in paths[1:]:
        if approval['input_hashes'].get(str(path)) != before[str(path)]:
            raise ValueError('Adoption input differs from user-attested handoff')
    packet = json.loads(packet_path.read_bytes())
    if packet['counts']['git_checkpoint'] != approval['frozen_git_checkpoint']:
        raise ValueError('Frozen packet Git checkpoint mismatch')
    for source in packet['counts']['sources']:
        if sha256(source['path']) != source['sha256']:
            raise ValueError('Frozen packet source changed')
        before[source['path']] = source['sha256']
    records = packet_records(packet)
    reviews = jsonl(deliverables / 'review_results.jsonl')
    indexed = validate_reviews(reviews, records, json.loads((deliverables / 'coverage.json').read_bytes()))
    inventories = inventory_counts(records, indexed)
    # Recheck originals by stable source IDs rather than assuming packet order is current.
    cached = {}
    for item in records.values():
        path = Path(item['source_file'])
        if path.suffix == '.csv':
            if path not in cached:
                source_rows = read_csv(path)
                cached[path] = {stable_key(r): r for r in source_rows}
                if len(cached[path]) != len(source_rows):
                    raise ValueError('Duplicate stable identifiers in original source')
            row = cached[path].get(stable_key(item['original']))
            if row != item['original']:
                raise ValueError('Packet source row no longer matches frozen original')
    audit_path = Path(approval['potency_audit'])
    before[str(audit_path)] = sha256(audit_path)
    validate_native(jsonl(deliverables / 'native_review_results.jsonl'), read_csv(audit_path))
    declared_diffs = [dict(r) for r in read_csv(deliverables / 'corrections.csv')]
    actual_diffs = [{'review_id': r['review_id'], 'field': diff['field'],
                     'frozen_value': diff['frozen'], 'proposed_value': diff['proposed'],
                     'source_locator': diff['source_locator'], 'explanation': diff['explanation']}
                    for r in reviews for diff in r['field_diffs']]
    if declared_diffs != actual_diffs:
        raise ValueError('Correction ledger disagrees with reviewed field differences')
    held = read_csv(deliverables / 'held_queue.csv')
    if Counter(r['review_id'] for r in held) != Counter(
            r['review_id'] for r in reviews if r['decision'] == 'Held'):
        raise ValueError('Held queue must cover the exact held ID set')
    registry = jsonl(deliverables / 'source_registry.jsonl')
    availability = source_availability(registry, approval.get('source_map', {}), before)
    ledger, by_family = [], {}
    for rid, item in records.items():
        review, original = indexed[rid], item['original']
        key = original.get('full_key', original.get('inchikey', original.get('parent_inchikey', '')))
        ledger.append({
            'review_id': rid, 'family': item['family'], 'native_record_id': item['native_id'],
            'full_key': key, 'decision': review['decision'], 'claim_scope': review['claim_scope'],
            'source_status': review['source_status'], 'primary_status': review['primary_status'],
            'checks_json': json.dumps(review['checks'], sort_keys=True),
            'original_reviewer': review['reviewer'], 'review_date_utc': review['review_date_utc'],
            'adoption_id': approval['approval_id'], 'adoption_basis': 'user_attested_manual_review',
            'remaining_uncertainty_json': json.dumps(review['remaining_uncertainty']),
            'next_action': review['next_action'], 'notes': review['notes'],
            'original_record_json': json.dumps(original, sort_keys=True)})
        by_family.setdefault(item['family'], []).append((original, review))
    if output.exists():
        raise FileExistsError('Use a fresh review-adoption directory')
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=output.name + '.staging-', dir=output.parent))
    try:
        (stage / 'confirmed').mkdir()
        write_csv(stage / 'adopted_review_ledger.csv', ledger, LEDGER)
        write_csv(stage / 'held_reviews.csv', [r for r in ledger if r['decision'] == 'Held'], LEDGER)
        write_csv(stage / 'excluded_reviews.csv', [r for r in ledger if r['decision'] == 'Excluded'], LEDGER)
        write_records(stage / 'source_availability.csv', availability)
        for name in ('review_results.jsonl', 'native_review_results.jsonl', 'corrections.csv',
                     'held_queue.csv', 'source_registry.jsonl', 'review_report.md'):
            shutil.copyfile(deliverables / name, stage / name)
        shutil.copyfile(approval_path, stage / 'human_adoption.json')
        summary = []
        for family, members in by_family.items():
            confirmed = [row | {
                'adopted_review_id': review['review_id'], 'adopted_approval_id': approval['approval_id'],
                'adopted_claim_scope': review['claim_scope'],
                'adopted_primary_status': review['primary_status'],
                'adopted_remaining_uncertainty': json.dumps(review['remaining_uncertainty'])}
                for row, review in members if review['decision'] == 'Confirmed']
            name = re.sub('[^a-z0-9]+', '_', family.lower()).strip('_')
            write_records(stage / 'confirmed' / (name + '.csv'), confirmed)
            summary.append({'family': family, 'reviewed': len(members),
                            **{decision: sum(r['decision'] == decision for _, r in members)
                               for decision in sorted(DECISIONS)},
                            'confirmed_file': f'confirmed/{name}.csv'})
        write_records(stage / 'family_summary.csv', summary)
        confirmed_response = [r for r, review in by_family.get('ECOTOX response', [])
                              if review['decision'] == 'Confirmed']
        support = ecotox_context_support(confirmed_response)
        write_records(stage / 'confirmed_response_context_support.csv', support)
        before_held = json.loads((deliverables / 'inventory_coverage.json').read_bytes()).get('memb_bad')
        manifest = {
            'schema_version': 1, 'approval_id': approval['approval_id'], 'inputs': before,
            **inventories,
            'reviewed_claims': len(reviews), 'decisions': dict(Counter(r['decision'] for r in reviews)),
            'families': summary, 'outside_frame_native_reviews': sum(
                1 for _ in (deliverables / 'native_review_results.jsonl').open()),
            'field_differences': len(actual_diffs),
            'source_availability': dict(Counter(r['availability'] for r in availability)),
            'confirmed_response_contexts': len(support),
            'contexts_with_five_proxy_joint_groups': sum(r['proxy_joint_groups'] >= 5 for r in support),
            'inventory_summary_reported_memb_bad': before_held,
            'summary_limit': 'Retained auxiliary memb_bad as supplied; row decisions and exact packet '
                             'bindings govern adoption, not an intermediate inventory summary.',
            'strict_primary_admissions_inferred': 0, 'models_fitted': 0,
            'model_status': 'Historical fits remain attached to their original cohorts; no current '
                            'performance or candidate nomination inferred for reviewed subsets.',
            'limits': 'Confirmed applies only to the reviewed claim scope. Preserve original '
                      'assumptions, native quantities, unknowns and primary-source gaps. Held and '
                      'excluded rows never enter confirmed views. This release records the user '
                      'assertion of manual review, including rechecking automation edits; original '
                      'reviewer labels are unchanged. Missing source artifacts are not fabricated.',
            'code_hashes': {str(Path(__file__)): sha256(Path(__file__)),
                            str(Path(__file__).with_name('accepted_plant.py')):
                                sha256(Path(__file__).with_name('accepted_plant.py'))},
            'lock_hashes': {str(Path(__file__).with_name('uv.lock')):
                                sha256(Path(__file__).with_name('uv.lock'))},
            'products': {str(p.relative_to(stage)): sha256(p) for p in stage.rglob('*') if p.is_file()},
        }
        if before != {name: sha256(name) for name in before}:
            raise ValueError('Review inputs changed during adoption')
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        stage.rename(output)
    except BaseException:
        shutil.rmtree(stage)
        raise
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('deliverables', 'packet', 'approval', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    result = run(args.deliverables, args.packet, args.approval, args.output)
    print(json.dumps({k: v for k, v in result.items() if k not in {
        'inputs', 'products', 'code_hashes', 'lock_hashes', 'families'}}, indent=2))
