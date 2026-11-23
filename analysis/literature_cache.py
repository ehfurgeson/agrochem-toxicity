"""Rate-limited, digest-checked acquisition of public literature snapshots."""

import hashlib
import json
import os
import tempfile
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote, quote_plus, urlsplit

import requests
from agrotox.storage import write_json

EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
EUROPE = 'https://www.ebi.ac.uk/europepmc/webservices/rest/'
PMC = 'https://pmc-oa-opendata.s3.amazonaws.com/'
MAX_BYTES = 20 * 1024 * 1024
TRANSIENT = {429, 500, 502, 503, 504}


def ncbi_credentials(dotenv):
    """Read only these two keys from a local assignment file, with env precedence."""
    names = {'NCBI_API_KEY': 'api_key', 'NCBI_EMAIL': 'email'}
    local = {}
    if dotenv is not None and Path(dotenv).is_file():
        for line in Path(dotenv).read_text(encoding = 'utf-8-sig').splitlines():
            key, sep, value = line.strip().removeprefix('export ').partition('=')
            if sep and key.strip() in names:
                local[key.strip()] = value.strip().strip("'\"")
    return {alias: value for name, alias in names.items()
            if (value := os.environ.get(name, local.get(name, '')).strip())}


def _atomic_blob(path, payload):
    path.parent.mkdir(parents = True, exist_ok = True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir = path.parent, delete = False) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok = True)


class LiteratureCache:
    def __init__(self, root, *, credentials = None, session = None, offline = False,
                 refresh = False, clock = time.monotonic, wall = time.time, sleep = time.sleep):
        if offline and refresh:
            raise ValueError('Offline replay and refresh are mutually exclusive')
        self.root = Path(root)
        self.credentials = credentials or {}
        self.session = session if session is not None else requests.Session()
        self.offline, self.refresh = offline, refresh
        self.clock, self.wall, self.sleep = clock, wall, sleep
        self.next_request, self.records, self.memo = {}, [], {}

    def _retry_after(self, response):
        try:
            raw = response.headers.get('Retry-After', '').strip()
            if raw.isascii() and raw.isdecimal():
                return int(raw)
            when = parsedate_to_datetime(raw)
            return max(0, when.timestamp() - self.wall()) if when.tzinfo else 0
        except (ValueError, TypeError, OverflowError, OSError):
            return 0

    def _cached(self, index):
        try:
            saved = json.loads(index.read_bytes())
            digest = saved['sha256']
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
                return None
            path = f'blobs/{digest}.bin'
            payload = (self.root / path).read_bytes()
            if hashlib.sha256(payload).hexdigest() == digest and len(payload) == saved['bytes']:
                return payload, {**saved, 'path': path, 'cache': 'hit'}
        except (FileNotFoundError, ValueError, KeyError, TypeError):
            pass
        return None

    def get(self, url, params = None):
        """Return response bytes plus a safe record. Failed attempts stay in the run ledger."""
        if not url.startswith((EUTILS, EUROPE, PMC)) or '?' in url or '#' in url:
            raise ValueError('Expected a supported literature endpoint')
        params = dict(params or {})
        if {'api_key', 'email'} & params.keys():
            raise ValueError('Credentials belong in the transport configuration')
        request = {'url': url, 'params': params}
        key = hashlib.sha256(json.dumps(request, sort_keys = True).encode()).hexdigest()
        if key in self.memo:
            return self.memo[key]
        index = self.root / 'requests' / f'{key}.json'
        hit = self._cached(index) if not self.refresh else None
        if hit is not None and all(hit[1].get(k) == v for k, v in request.items()):
            result = hit
        elif self.offline:
            result = None, {**request, 'status': 'cache_miss_or_corrupt', 'cache': 'offline'}
        else:
            result = self._download(request, index)
        self.records.append(result[1])
        self.memo[key] = result
        return result

    def _download(self, request, index):
        url = request['url']
        ncbi = url.startswith(EUTILS)
        host = urlsplit(url).hostname
        auth = self.credentials if ncbi else {}
        params = {**request['params'], **auth}
        delay, attempts = 0, []
        for attempt in range(3):
            now = self.clock()
            wait = max(delay, self.next_request.get(host, now) - now)
            if wait > 0:
                self.sleep(wait)
            self.next_request[host] = self.clock() + (.15 if ncbi and auth.get('api_key') else .4)
            record = {**request, 'retrieved_at': datetime.now(UTC).isoformat(),
                      'cache': 'miss', 'attempts': attempts}
            try:
                with self.session.get(url, params = params, timeout = (10, 25),
                                      allow_redirects = False, stream = True) as response:
                    code = response.status_code
                    attempts.append(code)
                    record['http_status'] = code
                    if code in TRANSIENT and attempt < 2:
                        delay = max(2 ** attempt, self._retry_after(response))
                        if delay <= 60:
                            continue
                    if code != 200:
                        return None, {**record, 'status': 'http_error'}
                    chunks = bytearray()
                    for chunk in response.iter_content(65536):
                        chunks.extend(chunk)
                        if len(chunks) > MAX_BYTES:
                            return None, {**record, 'status': 'size_limit'}
                    payload = bytes(chunks)
            except requests.exceptions.SSLError:
                return None, {**record, 'status': 'tls_error'}
            except requests.RequestException as exc:
                attempts.append(type(exc).__name__)
                if isinstance(exc, (requests.Timeout, requests.ConnectionError)) and attempt < 2:
                    delay = 2 ** attempt
                    continue
                return None, {**record, 'status': 'transport_error'}
            secret_forms = {form for secret in auth.values() if secret
                            for form in (secret, quote(secret, safe = ''), quote_plus(secret))}
            if any(secret.encode() in payload for secret in secret_forms):
                return None, {**record, 'status': 'credential_echo'}
            digest = hashlib.sha256(payload).hexdigest()
            path = f'blobs/{digest}.bin'
            _atomic_blob(self.root / path, payload)
            record.update(status = 'retrieved', path = path, sha256 = digest, bytes = len(payload))
            write_json(index, record)
            return payload, record
        raise AssertionError('Request loop exhausted')
