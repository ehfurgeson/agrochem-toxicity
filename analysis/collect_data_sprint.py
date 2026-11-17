"""Acquire explicitly selected public sprint exports, preserving bytes and failures."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

from data_sprint import sha256

NPASS = 'https://bidd.group/NPASS/downloadFiles/'
SOURCES = {
    name: (NPASS + filename, 'NPASS 3.0', 'Provider terms not yet qualified; local research only')
    for name, filename in [
        ('npass-structure', 'NPASS3.0_naturalproducts_structure.txt'),
        ('npass-general', 'NPASS3.0_naturalproducts_generalinfo.txt'),
        ('npass-toxicity', 'NPASS3.0_toxicity.txt'),
        ('npass-occurrence', 'NPASS3.0_naturalproducts_species_pair.txt'),
        ('npass-species', 'NPASS3.0_species_info.txt'),
        ('npass-activity', 'NPASS3.0_activities.txt'),
        ('npass-target', 'NPASS3.0_target.txt'),
    ]
}
SOURCES['coconut-lite'] = (
    'https://coconut.s3.uni-jena.de/prod/downloads/2026-11/coconut_csv_lite-11-2026.zip',
    'COCONUT November 2026', 'CC0 per provider download page')


def collect(run, names):
    run = Path(run)
    raw = run / 'raw'
    raw.mkdir(parents = True, exist_ok = True)
    registry = run / 'sources.json'
    records = json.loads(registry.read_text()) if registry.exists() else []
    for name in names:
        if any(r['source_id'] == name for r in records) or (raw / name).exists():
            raise ValueError(f'Refusing to overwrite source: {name}')
        url, version, license_note = SOURCES[name]
        record = {'source_id': name, 'url': url, 'version': version, 'license': license_note,
                  'acquired_at': datetime.now(UTC).isoformat(), 'file': f'raw/{name}'}
        started = time.monotonic()
        try:
            with requests.get(url, stream = True, timeout = (15, 60)) as response:
                record.update(http_status = response.status_code, final_url = response.url,
                              content_type = response.headers.get('Content-Type'),
                              last_modified = response.headers.get('Last-Modified'))
                with (raw / name).open('xb') as stream:
                    for chunk in response.iter_content(1024 * 1024):
                        if time.monotonic() - started > 1800:
                            raise TimeoutError('30 minute source acquisition budget exhausted')
                        stream.write(chunk)
                record['status'] = 'downloaded' if response.ok else 'http_error'
        except (requests.RequestException, TimeoutError) as exc:
            record.update(status = 'failed', error = type(exc).__name__)
        if (raw / name).exists():
            record.update(sha256 = sha256(raw / name), bytes = (raw / name).stat().st_size)
        record['seconds'] = round(time.monotonic() - started, 2)
        records.append(record)
        registry.write_text(json.dumps(records, indent = 2) + '\n')
        print(name, record['status'], record.get('bytes'), flush = True)
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument('--run', type = Path, required = True)
    parser.add_argument('--only', choices = list(SOURCES), nargs = '+', required = True)
    args = parser.parse_args()
    collect(args.run, args.only)
