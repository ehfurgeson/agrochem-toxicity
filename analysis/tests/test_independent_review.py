"""Synthetic adoption contracts; no fixture is biological evidence."""

import csv
import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_sprint import read_csv, sha256
from independent_review import (
    packet_records,
    run,
    source_availability,
    validate_native,
    validate_reviews,
)


def save_csv(path, records, fields):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


@pytest.fixture
def review_case(tmp_path):
    source = tmp_path / 'source.csv'
    originals = [{'source_record_id': str(i), 'full_key': 'K' + str(i), 'value': str(i)}
                 for i in range(3)]
    save_csv(source, originals, list(originals[0]))
    headers = ['Review ID', 'Source file', 'Source row', 'Native record ID', 'Original record JSON']
    packet = {'headers': headers, 'datasets': [{'name': 'Evidence', 'rows': [
        [f'Evidence:{i+1:05d}', str(source), i + 2, str(i), json.dumps(row)]
        for i, row in enumerate(originals)]}],
        'counts': {'git_checkpoint': 'frozen', 'sources': [
            {'path': str(source), 'sha256': sha256(source)}]}}
    reviews = [{'review_id': f'Evidence:{i+1:05d}', 'workbook_row': i + 7,
                'claim_scope': 'Provider transcription only', 'decision': decision,
                'checks': {k: {'status': 'Unclear' if k == 'context' else 'Pass',
                              'reason': 'Native assertion; original methods unresolved'}
                           for k in ['identity', 'value', 'context', 'lineage']},
                'reviewer': 'original_automation_label', 'review_date_utc': '2026-12-02T01:00:00Z',
                'field_diffs': [], 'remaining_uncertainty': ['Primary methods unresolved'],
                'source_status': 'native', 'primary_status': 'unresolved',
                'next_action': 'Recover original methods' if decision == 'Held' else '',
                'notes': 'Reviewed as scoped', 'independent_transcription': {'full_key': 'K' + str(i)}}
               for i, decision in enumerate(['Confirmed', 'Held', 'Excluded'])]
    coverage = {'expected_total': 3, 'reviewed_total': 3,
                'decisions': {'Confirmed': 1, 'Held': 1, 'Excluded': 1},
                'by_sheet': {'Evidence': {'expected': 3, 'reviewed': 3}}}
    return source, packet, reviews, coverage


@pytest.mark.parametrize('change', ['duplicate', 'missing', 'check', 'identity', 'field_diff'])
def test_incomplete_duplicate_stale_and_unreviewed_changes_fail(review_case, change):
    _, packet, reviews, coverage = review_case
    records = packet_records(packet)
    reviews = deepcopy(reviews)
    if change == 'duplicate':
        reviews.append(reviews[0])
    elif change == 'missing':
        reviews.pop()
    elif change == 'check':
        reviews[0]['checks']['context']['reason'] = ''
    elif change == 'identity':
        reviews[0]['independent_transcription']['full_key'] = 'wrong'
    else:
        reviews[0]['field_diffs'] = [{'field': 'value', 'proposed': 'invented'}]
    with pytest.raises(ValueError):
        validate_reviews(reviews, records, coverage)


def test_coverage_and_native_dispositions_are_recomputed(review_case):
    _, packet, reviews, coverage = review_case
    coverage['decisions'] = {'Confirmed': 3}
    with pytest.raises(ValueError, match='Coverage'):
        validate_reviews(reviews, packet_records(packet), coverage)
    audit = [{'source_record_id': 'one', 'status': 'outside_frame', 'endpoint': 'NOEC'}]
    validate_native(audit, audit)
    with pytest.raises(ValueError, match='incomplete'):
        validate_native([], audit)
    with pytest.raises(ValueError, match='disagrees'):
        validate_native([audit[0] | {'endpoint': 'EC50'}], audit)


def test_missing_review_sources_remain_asserted_not_verified(tmp_path):
    source = {'raw_artifact_path': 'not-delivered.pdf', 'sha256': 'a' * 64,
              'retrieval_level': 'full_text_pdf'}
    assert source_availability([source], {}, {})[0]['availability'] == 'not_supplied_in_handoff'
    p = tmp_path / 'present.pdf'
    p.write_bytes(b'synthetic')
    with pytest.raises(ValueError, match='hash mismatch'):
        source_availability([source], {'not-delivered.pdf': str(p)}, {})


def test_fresh_adoption_preserves_held_raw_values_and_original_attribution(review_case, tmp_path):
    source, packet, reviews, coverage = review_case
    deliverables = tmp_path / 'deliverables'
    deliverables.mkdir()
    for name, contents in [('review_results.jsonl', reviews), ('native_review_results.jsonl', []),
                           ('source_registry.jsonl', [])]:
        (deliverables / name).write_text(''.join(json.dumps(r) + '\n' for r in contents))
    (deliverables / 'coverage.json').write_text(json.dumps(coverage))
    (deliverables / 'inventory_coverage.json').write_text(json.dumps({'memb_bad': 0}))
    (deliverables / 'review_report.md').write_text('Synthetic source assertion')
    save_csv(deliverables / 'corrections.csv', [], ['review_id'])
    save_csv(deliverables / 'held_queue.csv', [{'review_id': 'Evidence:00002'}], ['review_id'])
    audit = tmp_path / 'audit.csv'
    save_csv(audit, [], ['source_record_id', 'status', 'endpoint'])
    packet_path = tmp_path / 'packet.json'
    packet_path.write_text(json.dumps(packet))
    approval_path = tmp_path / 'approval.json'
    paths = [packet_path, *deliverables.iterdir()]
    approval = {'scope': 'adopt_record_level_independent_review_decisions',
                'approval_id': 'USER-SYNTHETIC', 'reviewer': 'user declaration',
                'review_date': '2026-12-02', 'statement': 'Manual review asserted by user',
                'frozen_git_checkpoint': 'frozen', 'potency_audit': str(audit),
                'input_hashes': {str(p): sha256(p) for p in paths}}
    approval_path.write_text(json.dumps(approval))
    before = source.read_bytes()
    output = tmp_path / 'adopted'
    result = run(deliverables, packet_path, approval_path, output)
    assert result['decisions'] == coverage['decisions']
    assert result['strict_primary_admissions_inferred'] == result['models_fitted'] == 0
    [confirmed] = read_csv(output / 'confirmed/evidence.csv')
    assert confirmed['source_record_id'] == '0'
    assert confirmed['adopted_primary_status'] == 'unresolved'
    [held] = read_csv(output / 'held_reviews.csv')
    assert json.loads(held['original_record_json'])['value'] == '1'
    assert held['original_reviewer'] == 'original_automation_label'
    assert held['adoption_basis'] == 'user_attested_manual_review'
    assert source.read_bytes() == before
    with pytest.raises(FileExistsError):
        run(deliverables, packet_path, approval_path, output)
    (deliverables / 'review_results.jsonl').write_text('tampered')
    with pytest.raises(ValueError, match='user-attested'):
        run(deliverables, packet_path, approval_path, tmp_path / 'bad')
    assert not (tmp_path / 'bad').exists()
