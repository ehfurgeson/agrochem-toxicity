"""Bounded discovery, identifier reconciliation, and open-access JATS retrieval."""

import hashlib
import json
import re
from collections import defaultdict
from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

from literature_cache import EUROPE, EUTILS, PMC

ID_FIELDS = ('doi', 'pmid', 'pmcid')
OA_LICENSE = re.compile(r'https?://creativecommons\.org/(?:licenses|publicdomain)/', re.IGNORECASE)


def identifier(field, value):
    raw = str(value or '').strip()
    if field == 'doi':
        raw = unquote(raw).lower()
        raw = re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', raw)
        return raw if re.fullmatch(r'10\.\d{4,9}/\S+', raw) else ''
    if field == 'pmid':
        return str(int(raw)) if re.fullmatch(r'\d{1,10}', raw) and int(raw) else ''
    raw = raw.upper()
    return raw if re.fullmatch(r'PMC[1-9]\d{0,9}', raw) else ''


def _json(cache, url, params = None):
    data, record = cache.get(url, params)
    if data is None:
        raise ValueError(record['status'])
    return json.loads(data), record['sha256']


def pubmed_search(cache, term, limit):
    payload, _ = _json(cache, EUTILS + 'esearch.fcgi', {
        'db': 'pubmed', 'term': term, 'retmax': limit, 'retmode': 'json', 'tool': 'agrotox-literature',
    })
    search = payload['esearchresult']
    pmids = [identifier('pmid', i) for i in search['idlist']]
    if '' in pmids or len(set(pmids)) != len(pmids):
        raise ValueError('Invalid PubMed search identifier list')
    rows = []
    for offset in range(0, len(pmids), 100):
        batch = pmids[offset:offset + 100]
        try:
            result, snapshot = _json(cache, EUTILS + 'esummary.fcgi', {
                'db': 'pubmed', 'id': ','.join(batch), 'retmode': 'json', 'tool': 'agrotox-literature',
            })
            summaries = result['result']
        except (KeyError, TypeError, ValueError):
            summaries, snapshot = {}, None
        for pmid in batch:
            item = summaries.get(pmid, {})
            ids = defaultdict(list)
            for assertion in item.get('articleids', []):
                ids[assertion['idtype']].append(assertion['value'])
            rows.append({'provider': 'pubmed', 'native_id': pmid, 'pmid': pmid,
                         'pmcid': next(iter(ids['pmc']), None), 'doi': next(iter(ids['doi']), None),
                         'additional_ids': {'pmcid': ids['pmc'], 'doi': ids['doi']},
                         'title': item.get('title'),
                         'pubtypes': item.get('pubtype', []), 'snapshot_sha256': snapshot,
                         'metadata_status': 'available' if item.get('title') else 'missing'})
    status = 'metadata_incomplete' if any(r['metadata_status'] == 'missing' for r in rows) else None
    return int(search['count']), rows, status


def europe_search(cache, term, limit):
    cursor, rows, seen, found = '*', [], set(), None
    while len(rows) < limit:
        try:
            page, snapshot = _json(cache, EUROPE + 'search', {
                'query': term, 'format': 'json', 'resultType': 'core',
                'pageSize': min(100, limit - len(rows)), 'cursorMark': cursor,
            })
            count = int(page['hitCount'])
        except (KeyError, TypeError, ValueError):
            return found, rows, 'provider_search_incomplete'
        if found is not None and count != found:
            return found, rows, 'provider_count_changed'
        found = count
        for item in page.get('resultList', {}).get('result', []):
            native = f"{item['source']}:{item['id']}"
            if native in seen:
                return found, rows, 'provider_duplicate_search_record'
            seen.add(native)
            rows.append({
                'provider': 'europe_pmc', 'native_id': native,
                'pmid': item.get('pmid') or (item['id'] if item['source'] == 'MED' else ''),
                'pmcid': item.get('pmcid') or (item['id'] if item['source'] == 'PMC' else ''),
                'doi': item.get('doi'), 'title': item.get('title'),
                'abstract': item.get('abstractText'), 'open_access': item.get('isOpenAccess') == 'Y',
                'license': item.get('license'),
                'pubtypes': item.get('pubTypeList', {}).get('pubType', []),
                'snapshot_sha256': snapshot,
            })
        if len(rows) >= min(found, limit):
            break
        following = page.get('nextCursorMark')
        if not following or following == cursor:
            return found, rows, 'provider_search_incomplete'
        cursor = following
    return found or 0, rows, None


def reconcile(rows):
    """Join shared normalized IDs transitively, keeping contradictory components on hold."""
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i

    index, normalized = {}, []
    for i, row in enumerate(rows):
        ids = {(k, ident) for k in ID_FIELDS
               for raw in [row.get(k), *row.get('additional_ids', {}).get(k, [])]
               if (ident := identifier(k, raw))}
        normalized.append(ids)
        for pair in ids:
            previous = index.setdefault(pair, i)
            a, b = find(previous), find(i)
            parent[max(a, b)] = min(a, b)
    components = defaultdict(list)
    for i, ids in enumerate(normalized):
        components[find(i)].append((rows[i], ids))
    publications = []
    for members in components.values():
        values = {k: sorted({value for _, ids in members for field, value in ids if field == k})
                  for k in ID_FIELDS}
        conflicts = {k: v for k, v in values.items() if len(v) > 1}
        canonical = {k: v[0] for k, v in values.items() if len(v) == 1}
        native = sorted({(r['provider'], r['native_id']) for r, _ in members})
        key = canonical.get('doi') or canonical.get('pmid') or canonical.get('pmcid')
        if conflicts or not key:
            key = hashlib.sha256(json.dumps(native).encode()).hexdigest()[:20]
        publications.append({'publication_id': key, **canonical, 'conflicts': conflicts,
                             'assertions': [row for row, _ in members]})
    return sorted(publications, key = lambda r: r['publication_id'])


def article_xml(payload):
    root = ET.fromstring(payload)
    article = root if root.tag == 'article' else root.find('./article')
    if article is None or article.find('body') is None:
        raise ValueError('Expected full-text JATS with an article body')
    return article


def _verified_article(payload, publication):
    article = article_xml(payload)
    ids = {}
    for node in article.findall('./front/article-meta/article-id'):
        kind = {'pmc': 'pmcid', 'pmcid': 'pmcid', 'pmid': 'pmid', 'doi': 'doi'}.get(node.get('pub-id-type'))
        if kind:
            raw = (node.text or '').strip()
            if kind == 'pmcid' and raw.isdecimal():
                raw = 'PMC' + raw
            if val := identifier(kind, raw):
                ids.setdefault(kind, set()).add(val)
    if ids.get('pmcid') != {publication['pmcid']} or any(
        len(v) != 1 or (kind in publication and publication[kind] not in v) for kind, v in ids.items()
    ):
        raise ValueError('Full text identifier disagreement')
    if ('retract' in article.get('article-type', '').lower()
            or any('retract' in node.get('related-article-type', '').lower()
                   for node in article.findall('./front/article-meta/related-article'))):
        raise ValueError('Full text retraction hold')
    return article


def _cloud_text(cache, publication):
    pmcid = publication['pmcid']
    data, _ = cache.get(PMC, {'list-type': '2', 'prefix': pmcid + '.', 'max-keys': 500})
    if data is None:
        raise ValueError('PMC Cloud listing unavailable')
    listing = ET.fromstring(data)
    if listing.findtext('{*}IsTruncated') == 'true':
        raise ValueError('PMC Cloud version listing truncated')
    prefix = re.compile(rf'{pmcid}\.(\d+)/{pmcid}\.\1\.json')
    versions = [(int(match[1]), key) for node in listing.findall('{*}Contents')
                if (key := node.findtext('{*}Key')) and (match := prefix.fullmatch(key))]
    if not versions:
        raise ValueError('PMC Cloud metadata unavailable')
    version, name = max(versions)
    metadata, _ = _json(cache, PMC + name)
    if (metadata.get('pmcid') != pmcid or metadata.get('version') != version
            or metadata.get('is_pmc_openaccess') is not True or metadata.get('is_retracted') is not False
            or not str(metadata.get('license_code', '')).startswith(('CC ', 'CC0'))):
        raise ValueError('PMC Cloud access terms or identity unsupported')
    path = name.removesuffix('.json') + '.xml'
    source = urlsplit(metadata['xml_url'])
    if source.scheme != 's3' or source.netloc != 'pmc-oa-opendata' or source.path != '/' + path:
        raise ValueError('Unexpected PMC Cloud XML locator')
    data, snapshot = cache.get(PMC + path)
    if data is None or not re.fullmatch(r'md5=[0-9a-f]{32}', source.query):
        raise ValueError('PMC Cloud XML or checksum unavailable')
    if hashlib.md5(data, usedforsecurity = False).hexdigest() != source.query[4:]:
        raise ValueError('PMC Cloud archive checksum mismatch')
    return data, snapshot, str(metadata['license_code']), f'{pmcid}.{version}', metadata.get('media_urls', [])


def fulltext(cache, publication):
    """Retrieve only verified open text for a consistent, non-retracted publication."""
    if publication['conflicts'] or not publication.get('pmcid'):
        return None, {'status': 'unresolved_identifiers' if publication['conflicts'] else 'no_pmcid'}
    if any('retract' in p.lower() for r in publication['assertions'] for p in r['pubtypes']):
        return None, {'status': 'retraction_hold'}
    reasons = []
    try:
        payload, snapshot, license_code, version, media = _cloud_text(cache, publication)
        article = _verified_article(payload, publication)
        return article, {'status': 'retrieved', 'provider': 'pmc_cloud', 'license': license_code,
                         'release': version, 'snapshot': snapshot, 'media': media}
    except (ValueError, KeyError, TypeError, ET.ParseError) as exc:
        reasons.append(str(exc) if type(exc) is ValueError else type(exc).__name__)
    if any(r.get('open_access') for r in publication['assertions']):
        payload, snapshot = cache.get(EUROPE + publication['pmcid'] + '/fullTextXML')
        if payload is not None:
            try:
                article = _verified_article(payload, publication)
                # Permissions in the article, never in nested cited or related articles.
                licenses = article.findall('./front/article-meta/permissions//license')
                for node in licenses:
                    href = node.get('{http://www.w3.org/1999/xlink}href', '')
                    if OA_LICENSE.match(href):
                        return article, {'status': 'retrieved', 'provider': 'europe_pmc', 'license': href,
                                         'release': publication['pmcid'], 'snapshot': snapshot}
                reasons.append('No explicit eligible Europe PMC license')
            except (ValueError, ET.ParseError):
                reasons.append('Europe PMC JATS or identity invalid')
        else:
            reasons.append(snapshot['status'])
    return None, {'status': 'open_text_unavailable', 'reasons': reasons}


def supplement(cache, release, href, media):
    """Fetch a cited supplementary asset only from the pinned open archive version."""
    if PurePosixPath(href).name != href or not re.fullmatch(r'[A-Za-z0-9_.-]+', href):
        return None, {'status': 'unsupported_supplement_locator'}
    expected = f'/{release}/{href}'
    for item in media:
        uri = urlsplit(item)
        if uri.scheme != 's3' or uri.netloc != 'pmc-oa-opendata' or uri.path != expected:
            continue
        if not re.fullmatch(r'md5=[0-9a-f]{32}', uri.query):
            return None, {'status': 'supplement_checksum_unavailable'}
        payload, record = cache.get(PMC + expected[1:])
        if payload is None:
            return None, record
        if hashlib.md5(payload, usedforsecurity = False).hexdigest() != uri.query[4:]:
            return None, {**record, 'status': 'supplement_checksum_mismatch'}
        return payload, record
    return None, {'status': 'supplement_not_in_open_archive'}
