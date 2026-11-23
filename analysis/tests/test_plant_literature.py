import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from literature_cache import EUROPE, EUTILS, PMC, LiteratureCache, ncbi_credentials
from literature_jats import extract, tabular_supplement
from literature_sources import article_xml, fulltext, reconcile
from plant_literature import DEFAULT_QUERIES, run

JATS = b"""<article xmlns:xlink="http://www.w3.org/1999/xlink"><front><article-meta>
<article-id pub-id-type="pmcid">PMC7</article-id><article-id pub-id-type="pmid">9</article-id>
<article-id pub-id-type="doi">10.1234/study</article-id>
<permissions><license xlink:href="https://creativecommons.org/licenses/by/4.0/"/></permissions>
</article-meta></front><body>
<sec id="m1" sec-type="methods"><title>Solvent and assay</title><p>Radish root length after 120 h.</p></sec>
<table-wrap id="t1"><label>Table 1</label><caption><p>Radicle length and control</p></caption>
<table><thead><tr><th colspan="2">Root length</th></tr></thead><tbody>
<tr><td>80</td><td>100</td><td>&lt;80</td><td>NEF</td><td>1-10</td></tr>
</tbody></table><table-wrap-foot><p>Letters denote variance groups.</p></table-wrap-foot></table-wrap>
<fig id="f1"><caption><p>Root elongation</p></caption></fig>
</body></article>"""


class Reply:
    def __init__(self, status, payload, headers = None):
        self.status_code, self.payload, self.headers = status, payload, headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def iter_content(self, _):
        yield self.payload if isinstance(self.payload, bytes) else json.dumps(self.payload).encode()


class MockSession:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.calls = []

    def get(self, url, *, params, timeout, stream, allow_redirects):
        assert stream and not allow_redirects
        assert all(timeout)
        self.calls.append((url, params))
        return next(self.replies)


def test_cache_honors_retry_after_and_never_records_credentials(tmp_path):
    ticks = [0.]

    def sleep(seconds):
        ticks[0] += seconds

    session = MockSession([Reply(429, {}, {'Retry-After': '3'}), Reply(200, {'result': 1})])
    cache = LiteratureCache(tmp_path, session = session, credentials = {'api_key': 'dummy-key-private'},
                            clock = lambda: ticks[0], sleep = sleep)
    endpoint = EUTILS + 'esearch.fcgi'
    data, info = cache.get(endpoint, {'term': 'radish'})
    assert json.loads(data) == {'result': 1}
    assert ticks == [3.]
    assert info['attempts'] == [429, 200]
    assert session.calls[0][1]['api_key'] == 'dummy-key-private'
    assert all(b'dummy-key-private' not in p.read_bytes() for p in tmp_path.rglob('*') if p.is_file())
    replay = LiteratureCache(tmp_path, session = MockSession([]), offline = True)
    assert replay.get(endpoint, {'term': 'radish'})[1]['cache'] == 'hit'
    (tmp_path / info['path']).write_bytes(b'corrupt')
    assert LiteratureCache(tmp_path, offline = True).get(endpoint, {'term': 'radish'})[0] is None


def test_cache_discards_provider_echo_and_loads_only_named_env_keys(tmp_path, monkeypatch):
    dotenv = tmp_path / '.env'
    dotenv.write_text('export NCBI_EMAIL="local@example.test"\nOTHER=unrelated\n', encoding = 'utf-8')
    monkeypatch.delenv('NCBI_API_KEY', raising = False)
    monkeypatch.delenv('NCBI_EMAIL', raising = False)
    credentials = ncbi_credentials(dotenv)
    assert credentials == {'email': 'local@example.test'}
    session = MockSession([Reply(200, b'local%40example.test')])
    data, info = LiteratureCache(tmp_path, session = session, credentials = credentials).get(
        EUTILS + 'esummary.fcgi',
    )
    assert data is None and info['status'] == 'credential_echo'
    assert not (tmp_path / 'blobs').exists()


def test_identifier_conflict_quarantines_transitive_component():
    rows = [
        {'provider': 'pubmed', 'native_id': '09', 'pmid': '09', 'doi': 'https://doi.org/10.1234/Study'},
        {'provider': 'europe_pmc', 'native_id': 'MED:9', 'pmid': '9', 'pmcid': 'pmc7'},
        {'provider': 'europe_pmc', 'native_id': 'PMC:7', 'pmcid': 'PMC7', 'doi': '10.1234/correction'},
    ]
    result, = reconcile(rows)
    assert result['pmid'] == '9' and result['pmcid'] == 'PMC7'
    assert result['conflicts'] == {'doi': ['10.1234/correction', '10.1234/study']}
    assert fulltext(None, result)[1]['status'] == 'unresolved_identifiers'


def test_europe_fulltext_fallback_requires_verified_license_and_exact_article(tmp_path):
    publication = {'pmcid': 'PMC7', 'doi': '10.1234/study', 'conflicts': {},
                   'assertions': [{'open_access': True, 'pubtypes': []}]}
    for name, raw, expected in [
        ('open', JATS, 'retrieved'),
        ('restricted', JATS.replace(b'https://creativecommons.org/licenses/by/4.0/', b'unknown'), 'open_text_unavailable'),
        ('wrong', JATS.replace(b'10.1234/study', b'10.1234/other'), 'open_text_unavailable'),
    ]:
        session = MockSession([Reply(404, {}), Reply(200, raw)])
        article, result = fulltext(LiteratureCache(tmp_path / name, session = session), publication)
        assert result['status'] == expected
        assert (article is not None) == (expected == 'retrieved')
        assert session.calls[-1][0] == EUROPE + 'PMC7/fullTextXML'


def test_tables_inside_floats_group_and_alternatives_are_not_dropped():
    raw = JATS.replace(b'<table-wrap id="t1">', b'</body><floats-group><table-wrap id="t1">')
    raw = raw.replace(b'</body></article>', b'</floats-group></article>')
    raw = raw.replace(b'<table>', b'<alternatives><graphic/><table>').replace(
        b'</table>', b'</table></alternatives>',
    )
    article = extract(article_xml(raw), '10.1234/study', 'digest')
    assert article['tables'][0]['locator'] == 't1'
    assert article['status'] == 'needs_scientific_review'


def test_supplement_preserves_reported_blanks_and_ignores_unstructured_text():
    grid = tabular_supplement(b'dose\tresponse\r\n1\t\r\n2\t0\r\n', 'assay.txt', 'digest')
    assert grid['status'] == 'native_grid_preserved'
    assert [row['cells'][1]['text'] for row in grid['rows']] == ['response', '', '0']
    assert tabular_supplement(b'Methods\nNo tables appear here.\n', 'methods.txt', 'digest')['status'] == (
        'plain_text_needs_review'
    )


def test_mock_acquisition_reconciles_both_providers_and_exports_complete_native_grid(tmp_path):
    policy = tmp_path / 'queries.json'
    policy.write_text('[{"id":"fixture","pubmed":"radish","europe_pmc":"radish"}]', encoding = 'utf-8')
    metadata = {'pmcid': 'PMC7', 'version': 1, 'license_code': 'CC BY', 'is_pmc_openaccess': True,
                'is_retracted': False, 'xml_url': 's3://pmc-oa-opendata/PMC7.1/PMC7.1.xml?md5=' +
                hashlib.md5(JATS, usedforsecurity = False).hexdigest()}
    replies = [
        Reply(200, {'esearchresult': {'count': '1', 'idlist': ['9']}}),
        Reply(200, {'result': {'9': {'title': 'Radish experiment',
                                    'articleids': [{'idtype': 'doi', 'value': '10.1234/study'}]}}}),
        Reply(200, {'hitCount': 1, 'resultList': {'result': [
            {'source': 'MED', 'id': '9', 'pmcid': 'PMC7', 'isOpenAccess': 'Y'},
        ]}}),
        Reply(200, b'<ListBucketResult><Contents><Key>PMC7.1/PMC7.1.json</Key></Contents></ListBucketResult>'),
        Reply(200, metadata), Reply(200, JATS),
    ]
    session = MockSession(replies)
    cache = LiteratureCache(tmp_path / 'cache', session = session, sleep = lambda _: None)
    summary = run(policy, cache, tmp_path / 'run')
    assert json.loads(DEFAULT_QUERIES.read_bytes())
    assert [url for url, _ in session.calls] == [
        EUTILS + 'esearch.fcgi', EUTILS + 'esummary.fcgi', EUROPE + 'search',
        PMC, PMC + 'PMC7.1/PMC7.1.json', PMC + 'PMC7.1/PMC7.1.xml',
    ]
    assert summary['provider_metadata_records'] == 2 and summary['publications_screened'] == 1
    assert summary['fulltexts_retrieved'] == 1 and summary['accepted_training_observations_added'] == 0
    article = json.loads((tmp_path / 'run/extracted_evidence.jsonl').read_text(encoding = 'utf-8'))
    assert article['methods'][0]['locator'] == 'm1'
    table, = article['tables']
    assert table['rows'][0]['cells'][0]['colspan'] == '2'
    assert [cell['text'] for cell in table['rows'][1]['cells']] == ['80', '100', '<80', 'NEF', '1-10']
    assert table['footnotes'] == 'Letters denote variance groups.'
    assert len(article['figures_for_review']) == 1
    offline = LiteratureCache(tmp_path / 'cache', session = MockSession([]), offline = True)
    same = run(policy, offline, tmp_path / 'replayed')
    assert same['network_requests'] == 0
    assert same['products']['extracted_evidence.jsonl'] == summary['products']['extracted_evidence.jsonl']
