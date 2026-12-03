"""Recover explicitly identified historical inputs from Git by exact blob digest.

Recovered source is data until separately reviewed. This command never imports it,
changes the checkout or rewrites an original manifest. All hashes are checked
before creating a fresh output directory.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

from bundle_access import contained, sha256


def run(index, repository, output):
    index, repository, output = Path(index), Path(repository), Path(output).resolve()
    with index.open(newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    recovered = {}
    for row in rows:
        if not re.fullmatch(r'[0-9a-f]{40}', row['git_commit']):
            raise ValueError('Recovery requires an immutable Git commit')
        contained(output, row['git_path'])
        destination = contained(output, row['recorded_path'])
        data = subprocess.run(['git', '-C', str(repository), 'show',
                               row['git_commit'] + ':' + row['git_path']],
                              check=True, capture_output=True).stdout
        if hashlib.sha256(data).hexdigest() != row['expected_sha256']:
            raise ValueError('Historical Git blob does not match the recorded digest')
        if destination in recovered:
            raise ValueError('Duplicate recovery destination')
        recovered[destination] = data
    output.mkdir(parents=True, exist_ok=False)
    mapping = {'files': {}}
    for row in rows:
        path = contained(output, row['recorded_path'])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(recovered[path])
        mapping['files'][row['recorded_path']] = {'root': str(output), 'path': row['recorded_path']}
    (output / 'mapping.json').write_text(json.dumps(mapping, indent=2) + '\n')
    manifest = {'schema_version': 1, 'inputs': {str(index.resolve()): sha256(index)},
                'products': {p.relative_to(output).as_posix(): sha256(p)
                             for p in sorted(output.rglob('*')) if p.is_file()},
                'limits': 'Exact input bytes recovered. No historical generator executed or model replayed.'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--repository', type=Path, default=Path.cwd())
    args = parser.parse_args()
    print(json.dumps(run(args.index, args.repository, args.output), indent=2))
