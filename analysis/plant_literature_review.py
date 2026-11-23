"""Translate explicit source-cell decisions into the reviewed plant release contract."""

import argparse
import json
import re
from datetime import date
from decimal import Decimal
from functools import cache
from pathlib import Path

from data_sprint import sha256
from plant_evidence_release import POLICY, RECORD_FIELDS, curate, verify_sources

NUMBER = r'[+\-−]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+\-]?\d+)?'
MEASUREMENT = re.compile(rf'^\s*(?P<qual><=|>=|[<>≤≥=])?\s*(?P<value>{NUMBER})'
                         rf'\s*(?P<percent>%)?\s*(?:±\s*(?P<spread>{NUMBER})\s*%?)?\s*\**\s*$')

SOURCE_FIELDS = {
    'raw_record_id', 'snapshot_id', 'source_locator', 'primary_snapshot_id',
    'primary_citation', 'primary_locator', 'native_value', 'native_qualifier', 'native_result_text',
    'native_control_value', 'native_control_qualifier', 'native_control_text', 'control_locator',
    'reported_variance', 'review_decision', 'review_decision_reason', 'reviewer', 'reviewed_at',
}


def _rows(path):
    return [json.loads(line) for line in path.read_text(encoding = 'utf-8').splitlines()]


def _native(text, unit):
    parsed = MEASUREMENT.fullmatch(text)
    if not parsed or (parsed['percent'] and unit != '%'):
        return '', '', ''
    qualifier = {'≤': '<=', '≥': '>='}.get(parsed['qual'], parsed['qual'] or '=')
    return parsed['value'].replace('−', '-'), qualifier, (parsed['spread'] or '').replace('−', '-')


def prepare(extracted, decisions, *, reviewer, reviewed_at):
    """Require a primary result cell and a located methods section for admission."""
    if not reviewer.strip():
        raise ValueError('A reviewer is required')
    date.fromisoformat(reviewed_at)
    articles = {r['publication_id']: r for r in extracted}

    @cache
    def table_cells(publication, locator):
        table = next((r for r in articles[publication]['tables'] if r['locator'] == locator), None)
        if table is None:
            raise ValueError('Review cites an unavailable source table')
        cells = {c['locator']: c['text'] for r in table['rows'] if r['group'] in {'tbody', 'table'}
                 for c in r['cells'] if c['kind'] == 'td'}
        return table, cells

    candidates = []
    for review in decisions:
        article = articles.get(review['publication_id'])
        if article is None:
            raise ValueError('Review cites an unavailable publication')
        if review['decision'] not in {'accept', 'reject', 'quarantine'} or not review['reason'].strip():
            raise ValueError('Review needs an explicit decision and reason')
        fields = review['fields']
        if fields.keys() - (set(RECORD_FIELDS) - SOURCE_FIELDS):
            raise ValueError('Review cannot override source-derived fields')
        table, cells = table_cells(review['publication_id'], review['table'])
        locator = review['response_cell']
        controls = review.get('control_cells', [])
        if (not isinstance(controls, list) or (controls and review.get('control_cell'))
                or any(not isinstance(control, str) for control in controls)):
            raise ValueError('Specify one control cell or an array of distinct control cells')
        if review.get('control_cell'):
            controls = [review['control_cell']]
        if (locator not in cells or len(controls) != len(set(controls))
                or any(control not in cells or control == locator for control in controls)):
            raise ValueError('Result and control must cite different native body cells')
        methods = review.get('methods_locator')
        if review['decision'] == 'accept' and not any(m['locator'] == methods for m in article['methods']):
            raise ValueError('Acceptance requires an extracted methods locator')
        lineage = review.get('lineage_basis', '')
        if review['decision'] == 'accept' and article.get('possible_shared_lineage') and not lineage.strip():
            raise ValueError('Acceptance requires resolution of the shared-lineage alert')
        unit = fields.get('native_unit', '')
        value, qualifier, spread = _native(cells[locator], unit)
        parsed = [_native(cells[control], fields.get('native_control_unit', '')) for control in controls]
        control_value, control_qual = '', ''
        if len(parsed) == 1:
            control_value, control_qual, _ = parsed[0]
        elif parsed and all(q == '=' and v and Decimal(v) >= 0 for v, q, _ in parsed):
            control_value = str(sum(Decimal(v) for v, _, _ in parsed) / len(parsed))
            control_qual = '='
        primary = article['snapshot_sha256']
        source = table.get('snapshot_sha256', primary)
        candidates.append({
            **fields, 'raw_record_id': f'{source}:{locator}', 'snapshot_id': source,
            'source_locator': locator, 'primary_snapshot_id': primary,
            'primary_citation': article['publication_id'],
            'primary_locator': ' | '.join(part for part in (
                locator, f'methods {methods}' if methods else '', f'lineage review {lineage}' if lineage else '',
            ) if part),
            'native_value': value, 'native_qualifier': qualifier, 'native_result_text': cells[locator],
            'native_control_value': control_value, 'native_control_qualifier': control_qual,
            'native_control_text': json.dumps([cells[control] for control in controls], ensure_ascii = False),
            'control_locator': ' | '.join(controls),
            'reported_variance': spread, 'review_decision': review['decision'],
            'review_decision_reason': review['reason'], 'reviewer': reviewer, 'reviewed_at': reviewed_at,
        })
    return candidates


def load_acquisition(acquisition):
    acquisition = Path(acquisition)
    manifest = json.loads((acquisition / 'manifest.json').read_bytes())
    if manifest['status'] != 'review_only':
        raise ValueError('Expected literature review bundle')
    for name in ('source_registry.jsonl', 'extracted_evidence.jsonl'):
        if sha256(acquisition / name) != manifest['products'][name]:
            raise ValueError(f'Literature product hash mismatch: {name}')
    return manifest, _rows(acquisition / 'source_registry.jsonl'), _rows(acquisition / 'extracted_evidence.jsonl')


def run(acquisition, decisions, output):
    acquisition, decisions, output = map(Path, (acquisition, decisions, output))
    manifest, sources, extracted = load_acquisition(acquisition)
    review = json.loads(decisions.read_bytes())
    sources.extend(review.get('additional_sources', []))
    source_map, _ = verify_sources(sources, Path(manifest['cache_root']).resolve())
    candidates = prepare(extracted, review['observations'],
                         reviewer = review['reviewer'], reviewed_at = review['reviewed_at'])
    # Exercise the same gates as the release publisher. This step only writes a review input.
    outcomes = curate(candidates, source_map, **json.loads(POLICY.read_bytes())['descriptive_bands'])
    with output.open('x', encoding = 'utf-8') as stream:
        json.dump({'sources': sources, 'candidates': candidates}, stream, ensure_ascii = False, indent = 2)
        stream.write('\n')
    return {'submitted': len(outcomes), 'eligible': sum(r['disposition'] == 'accepted' for r in outcomes),
            'quarantined': sum(r['disposition'] == 'quarantined' for r in outcomes),
            'rejected': sum(r['disposition'] == 'rejected' for r in outcomes)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('acquisition', 'decisions', 'output'):
        parser.add_argument(name, type = Path)
    args = parser.parse_args()
    print(json.dumps(run(args.acquisition, args.decisions, args.output), indent = 2))
