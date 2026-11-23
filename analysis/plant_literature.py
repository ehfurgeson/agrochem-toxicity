"""Discover plant assay papers and publish an unverified, source-linked review queue."""

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import requests
from agrotox.storage import write_json

from data_sprint import sha256
from literature_cache import LiteratureCache, ncbi_credentials
from literature_jats import CONTROL, RESPONSE, extract, tabular_supplement
from literature_sources import europe_search, fulltext, pubmed_search, reconcile, supplement
from plant_evidence_release import POLICY, curate
from plant_primary_tables import DOI, IDENTITY, PAPER, monoterpene_review

DEFAULT_QUERIES = Path(__file__).with_name('resources') / 'plant_literature_queries_v1.json'


def _jsonl(path, rows):
    with path.open('x', encoding = 'utf-8') as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii = False) + '\n')


def _priority(publication):
    text = ' '.join(str(r.get(k) or '') for r in publication['assertions'] for k in ('title', 'abstract'))
    # Ranking selects review effort only. It never creates endpoint or control claims.
    return (
        publication.get('doi') == DOI,
        bool(RESPONSE.search(text)),
        bool(CONTROL.search(text)),
        any(r.get('open_access') for r in publication['assertions']),
    )


def _similar_titles(publications):
    groups = defaultdict(set)
    for row in publications:
        title = next((r['title'] for r in row['assertions'] if r.get('title')), '')
        normalized = ' '.join(re.findall(r'\w+', html.unescape(re.sub(r'<[^>]*>', '', title)).casefold()))
        if normalized:
            groups[normalized].add(row['publication_id'])
    return {pid: sorted(group - {pid}) for group in groups.values() if len(group) > 1 for pid in group}


def _draft(cache, extracted, registry, reference, reviewed_at):
    record = next((p for p in extracted if p.get('doi') == DOI
                   and p.get('release') == PAPER and p.get('snapshot', {}).get('path')), None)
    if not record or reference is None:
        return None
    reference = Path(reference).resolve()
    if not reference.is_relative_to(cache.root.resolve()):
        raise ValueError('Reference identity snapshot must be inside the cache directory')
    snapshot = record['snapshot']
    snapshot_id = snapshot['sha256']
    primary = {**registry[snapshot_id], 'snapshot_id': PAPER}
    identity = {'snapshot_id': IDENTITY, 'source_database': 'PubChem',
                'release': 'cached named identity response', 'retrieved_at': 'not_recorded_in_input',
                'status': 'retrieved', 'access_status': 'public identity metadata',
                'path': reference.relative_to(cache.root.resolve()).as_posix(), 'sha256': sha256(reference)}
    data = (cache.root / snapshot['path']).read_bytes()
    candidates = monoterpene_review(data, json.loads(reference.read_bytes()), reviewed_at = reviewed_at)
    sources = {row['snapshot_id']: row for row in (primary, identity)}
    draft = {'sources': list(sources.values()), 'candidates': candidates}
    preview = curate(candidates, sources, **json.loads(POLICY.read_bytes())['descriptive_bands'])
    return draft, preview


def _snapshot(snapshot, outcome):
    digest = snapshot['sha256']
    return {'snapshot_id': digest, 'source_database': outcome['provider'],
            'release': outcome['release'], 'retrieved_at': snapshot['retrieved_at'],
            'status': 'retrieved', 'access_status': outcome['license'],
            'path': snapshot['path'], 'sha256': digest, 'url': snapshot['url']}


def _supplements(cache, extracted, outcome, registry):
    hrefs = sorted({href for item in extracted['supplements_for_review'] for href in item['hrefs']})
    results = []
    for i, href in enumerate(hrefs):
        status = 'unsupported_or_no_archive_asset'
        if outcome.get('media') and i < 10 and href.lower().endswith(('.csv', '.tsv', '.txt')):
            payload, record = supplement(cache, outcome['release'], href, outcome['media'])
            status = record['status']
            if payload is not None:
                digest = record['sha256']
                registry[digest] = _snapshot(record, outcome)
                try:
                    table = tabular_supplement(payload, href, digest)
                    if table['rows']:
                        extracted['tables'].append(table)
                    status = table['status']
                except (UnicodeError, csv.Error):
                    status = 'unreadable_delimited_table'
        results.append({'href': href, 'status': status})
    extracted['supplement_results'] = results


def run(query_file, cache, output, *, limit = 30, fulltext_limit = 12,
        reference = None, reviewed_at = None):
    if not 1 <= limit <= 500 or not 0 <= fulltext_limit <= 500:
        raise ValueError('Bounds must be 1 to 500 search records and 0 to 500 full texts')
    if reference is not None:
        if reviewed_at is None:
            raise ValueError('Reference-based review requires an explicit review date')
        date.fromisoformat(reviewed_at)
    output = Path(output).resolve()
    query_file = Path(query_file)
    queries = json.loads(query_file.read_bytes())
    if not queries or len({query['id'] for query in queries}) != len(queries):
        raise ValueError('Expected unique literature search profiles')
    output.mkdir(parents = True, exist_ok = False)
    searches, hits = [], []
    providers = {'pubmed': pubmed_search, 'europe_pmc': europe_search}
    for query in queries:
        for provider, discover in providers.items():
            term = query.get(provider)
            if not term:
                continue
            row = {'profile': query['id'], 'provider': provider, 'term': term,
                   'cap': limit, 'total_hits': None, 'retrieved_hits': 0}
            try:
                total, found, issue = discover(cache, term, limit)
                hits.extend({**r, 'profile': query['id']} for r in found)
                row.update(status = issue or ('complete' if len(found) == total else 'bounded'),
                           total_hits = total, retrieved_hits = len(found))
            except (KeyError, ValueError, TypeError):
                row['status'] = 'provider_search_incomplete'
            searches.append(row)

    publications = sorted(reconcile(hits), key = _priority, reverse = True)
    potential_duplicates = _similar_titles(publications)
    publications_ledger, evidence, registry = [], [], {}
    attempts = 0
    for publication in publications:
        item = {**publication, 'possible_shared_lineage': potential_duplicates.get(publication['publication_id'], [])}
        if (attempts >= fulltext_limit and publication.get('pmcid') and not publication['conflicts']):
            item['status'] = 'deferred_by_budget'
            publications_ledger.append(item)
            continue
        if publication.get('pmcid') and not publication['conflicts']:
            attempts += 1
        article, outcome = fulltext(cache, publication)
        item.update(outcome)
        if article is not None:
            snapshot = outcome['snapshot']
            source_id = snapshot['sha256']
            registry[source_id] = _snapshot(snapshot, outcome)
            extracted = extract(article, publication['publication_id'], source_id)
            extracted['possible_shared_lineage'] = item['possible_shared_lineage']
            _supplements(cache, extracted, outcome, registry)
            item['review_status'] = extracted['status']
            evidence.append(extracted)
        publications_ledger.append(item)

    preview = []
    if result := _draft(cache, publications_ledger, registry, reference, reviewed_at):
        review, preview = result
        write_json(output / 'review_draft.json', review)
        _jsonl(output / 'draft_dispositions.jsonl', preview)
    documents = {
        'searches.jsonl': searches, 'requests.jsonl': cache.records,
        'publications.jsonl': publications_ledger, 'extracted_evidence.jsonl': evidence,
        'source_registry.jsonl': registry.values(),
    }
    for name, rows in documents.items():
        _jsonl(output / name, rows)
    eligible = [row for row in preview if row['disposition'] == 'accepted']
    manifest = {
        'schema_version': 1, 'status': 'review_only', 'python': sys.version.split()[0],
        'cache_root': str(cache.root.resolve()), 'requests': len(cache.records),
        'network_requests': sum(r.get('cache') == 'miss' for r in cache.records),
        'search_limits': {'per_profile_provider': limit, 'fulltext': fulltext_limit},
        'provider_metadata_records': len(hits), 'publications_screened': len(publications),
        'fulltexts_retrieved': len(evidence), 'fulltext_attempted': attempts,
        'publications_unresolved': sum(r.get('review_status') != 'outside_plant_scope'
                                       and not (preview and r.get('doi') == DOI) for r in publications_ledger),
        'publication_statuses': dict(Counter(r['status'] for r in publications_ledger)),
        'extraction_statuses': dict(Counter(r['status'] for r in evidence)),
        'publications_with_possible_shared_lineage': len(potential_duplicates),
        'candidate_response_tables': sum(r['candidate_table_count'] for r in evidence),
        'extracted_delimited_supplements': sum(s['status'] == 'native_grid_preserved'
                                             for r in evidence for s in r['supplement_results']),
        'draft_candidate_rows': len(preview), 'usable_draft_observations': len(eligible),
        'unique_draft_structures': len({r['full_key'] for r in eligible}),
        'unresolved_draft_rows': sum(r['disposition'] == 'quarantined' for r in preview),
        'accepted_training_observations_added': 0, 'accepted_training_structures_added': 0,
        'inputs': {str(p.resolve()): sha256(p) for p in [query_file, POLICY, Path(__file__),
                   *(Path(__file__).with_name(name) for name in (
                       'literature_cache.py', 'literature_sources.py', 'literature_jats.py',
                       'plant_primary_tables.py', 'plant_evidence_release.py', 'uv.lock')),
                   *([Path(reference)] if reference is not None else [])]},
        'products': {p.name: sha256(p) for p in sorted(output.iterdir())},
    }
    write_json(output / 'manifest.json', manifest)
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument('--cache', type = Path, required = True)
    parser.add_argument('--output', type = Path, required = True)
    parser.add_argument('--queries', type = Path, default = DEFAULT_QUERIES)
    parser.add_argument('--dotenv', type = Path, default = Path(__file__).resolve().parents[1] / '.env')
    parser.add_argument('--limit', type = int, default = 30)
    parser.add_argument('--fulltext-limit', type = int, default = 12)
    parser.add_argument('--reference-identities', type = Path)
    parser.add_argument('--reviewed-at')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--offline', action = 'store_true')
    mode.add_argument('--refresh', action = 'store_true')
    args = parser.parse_args()
    with requests.Session() as session:
        cache = LiteratureCache(args.cache, session = session, credentials = ncbi_credentials(args.dotenv),
                                offline = args.offline, refresh = args.refresh)
        print(json.dumps(run(args.queries, cache, args.output, limit = args.limit,
                             fulltext_limit = args.fulltext_limit, reference = args.reference_identities,
                             reviewed_at = args.reviewed_at), indent = 2))
