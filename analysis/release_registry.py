"""Inventory selected local releases and their recursive hash-linked dependencies.

Only metadata is exported. A verified product does not assert upstream replay,
scientific acceptance or redistribution rights. Unknown metadata stays unknown.
"""

import argparse
import csv
import hashlib
import json
import mimetypes
from collections import Counter
from pathlib import Path

from bundle_access import Resolver, references, sha256

CORRECTIONS = {
    'ecotox-continuous-identity-v7': ('adopt/ecotox-continuous-v8', 'Result 2063905 held after review; 487 to 486 observations.'),
    'plant-v4': ('accept/plant-v5', 'Percent-of-control increase interpretation corrected; preserve historical cohort.'),
    'plant-v1': ('accept/plant-v5', 'Retracted after response-scale correction.'),
    'plant-models-v2': ('plant-models-v5', 'Retracted after response-scale correction.'),
    'integrated-screen-v2': ('accept/integrated-screen-v5', 'Retracted after response-scale correction.'),
}


def write_csv(path, rows, fields):
    with Path(path).open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def inventory(root, seeds, output, *, historical_roots=()):
    root, output = Path(root).resolve(), Path(output)
    resolver = Resolver(root, roots={old: root for old in historical_roots})
    files, edges, releases, seen = {}, [], [], set()

    def portable(path):
        path = Path(path).resolve()
        return path.relative_to(root).as_posix() if path.is_relative_to(root) else '<external-unmapped>'

    def recorded_name(name):
        p = Path(name)
        if not p.is_absolute():
            return name
        for prefix in historical_roots:
            if p.is_relative_to(prefix):
                return '{historical_root}/' + p.relative_to(prefix).as_posix()
        return '<external-unmapped>/' + p.name

    def add_file(path, release_id, role):
        key = portable(path)
        if key in files:
            return files[key]
        exists = path.is_file()
        count, grain = '', 'unknown; see table schema'
        # Do not deserialize fitted objects or read large tables just for row counts.
        if exists and path.suffix == '.csv' and path.stat().st_size < 32 * 1024 * 1024:
            with path.open(newline='', encoding='utf-8-sig') as stream:
                count = max(0, sum(1 for _ in csv.reader(stream)) - 1)
            grain = 'CSV record; scientific grain requires dictionary'
        row = {
            'artifact_id': hashlib.sha256(key.encode()).hexdigest()[:20],
            'release_id': release_id, 'portable_path': key, 'role': role,
            'bytes': path.stat().st_size if exists else '', 'sha256': sha256(path) if exists else '',
            'media_type': mimetypes.guess_type(path.name)[0] or 'application/octet-stream',
            'row_count': count, 'row_grain': grain, 'primary_key': 'unknown; inspect schema',
            'foreign_keys': 'dependencies.csv; native row IDs in source tables',
            'units': 'native/per-row; never infer from filename',
            'license_attribution': 'unknown; consult source registry and provider terms',
            'access_route': 'maintainer-authorized-transfer; no public asset published',
            'availability': 'local_present' if exists else 'missing',
        }
        if key.startswith('docs/data/example/'):
            row.update(license_attribution='CC BY 4.0 source/extraction; otherwise synthetic wiring example',
                       access_route='tracked offline example; see its README attribution')
        files[key] = row
        return row

    def visit(manifest_path, release_id=None):
        path = manifest_path.resolve()
        if path in seen:
            return
        seen.add(path)
        release_id = release_id or portable(path.parent)
        if not path.is_file():
            releases.append({'release_id': release_id, 'manifest': portable(path),
                             'manifest_sha256': '', 'producing_commit': 'unknown',
                             'producing_command': 'unknown', 'product_status': 'missing_inputs',
                             'dependency_status': 'missing_inputs', 'product_assertions': 0,
                             'dependency_assertions': 0, 'successor': '', 'correction_reason': ''})
            return
        before = path.read_bytes()
        manifest = json.loads(before)
        add_file(path, release_id, 'manifest')
        statuses = {'product': [], 'dependency': []}
        for field, kind, recorded, expected in references(manifest):
            edge = {'release_id': release_id, 'manifest': portable(path), 'field': field,
                    'kind': kind, 'recorded_path': recorded_name(recorded),
                    'portable_path': '', 'expected_sha256': expected, 'actual_sha256': '',
                    'status': 'unmapped_or_escaping'}
            target = None
            try:
                target = resolver.resolve(recorded, bundle=path.parent, product=kind == 'product')
                item = add_file(target, release_id, kind)
                edge.update(portable_path=item['portable_path'], actual_sha256=item['sha256'],
                            status='missing' if item['availability'] == 'missing' else
                            'verified' if item['sha256'] == expected else 'hash_mismatch')
            except ValueError:
                pass
            edges.append(edge)
            statuses['product' if kind == 'product' else 'dependency'].append(edge['status'])
            if target is not None and target.name == 'manifest.json' and kind == 'input':
                visit(target)
        # Include unmanifested ledgers and supplements, without claiming verification.
        for child in sorted(path.parent.rglob('*')):
            if child.is_file() and not any(p.startswith('.') for p in child.relative_to(path.parent).parts):
                add_file(child, release_id, 'bundle_member')

        def status(values):
            if not values:
                return 'not_recorded'
            return 'verified' if set(values) == {'verified'} else 'partial_inputs'

        successor, reason = CORRECTIONS.get(path.parent.name, ('', ''))
        source = manifest.get('source', {})
        if not isinstance(source, dict):
            source = {}
        command = json.dumps(manifest.get('command', 'unknown'))
        for old in [str(root), *historical_roots]:
            command = command.replace(old, '{data_root}')
        releases.append({
            'release_id': release_id, 'manifest': portable(path),
            'manifest_sha256': hashlib.sha256(before).hexdigest(),
            'producing_commit': manifest.get('git_sha') or manifest.get('git_commit') or 'unknown',
            'producing_command': command,
            'product_status': status(statuses['product']),
            'dependency_status': status(statuses['dependency']),
            'product_assertions': len(statuses['product']),
            'dependency_assertions': len(statuses['dependency']),
            'successor': successor, 'correction_reason': reason,
            'snapshot_version': source.get('release', manifest.get('policy_version', 'unknown')),
            'native_source_ids': source.get('snapshot_id', 'see per-row source registry'),
            'source_citations': source.get('url', 'see native source registries and locators in files.csv'),
            'access_disposition': ('tracked_CC_BY_source_and_synthetic_example'
                                   if portable(path).startswith('docs/data/example/')
                                   else 'local_only_rights_unreviewed'),
            'release_status': 'superseded' if successor else 'historical_or_current_as_scoped; no filename precedence',
        })
        if path.read_bytes() != before:
            raise ValueError('Historical manifest changed during inventory')

    for seed in seeds:
        path = resolver.resolve(seed['path'])
        manifests = sorted(path.rglob('manifest.json')) if path.is_dir() else []
        if not manifests:
            visit(path / 'manifest.json', seed['id'])
        else:
            for manifest in manifests:
                visit(manifest, seed['id'] + (':' + manifest.parent.relative_to(path).as_posix()
                                            if manifest.parent != path else ''))
        if path.is_dir():
            for child in sorted(path.rglob('*')):
                if child.is_file():
                    add_file(child, seed['id'], 'bundle_member')
    output.mkdir(parents=True, exist_ok=False)
    products = {}
    for name, rows in [('releases.csv', sorted(releases, key=lambda r: r['release_id'])),
                       ('files.csv', sorted(files.values(), key=lambda r: r['portable_path'])),
                       ('dependencies.csv', sorted(edges, key=lambda r: (r['manifest'], r['field'], r['recorded_path'])))]:
        write_csv(output / name, rows, list(dict.fromkeys(k for r in rows for k in r)))
        products[name] = sha256(output / name)
    summary = {'schema_version': 1, 'scope': 'selected seeds and recursive manifest dependencies',
               'releases': len(releases), 'files': len(files), 'dependency_assertions': len(edges),
               'assertion_status': dict(Counter(e['status'] for e in edges)),
               'products': products, 'inputs': {},
               'limits': 'Metadata only. Hash integrity does not establish replay, acceptance or rights.'}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2) + '\n')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seeds', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--data-root', type=Path, default=Path.cwd())
    parser.add_argument('--historical-root', action='append', default=[])
    args = parser.parse_args()
    print(json.dumps(inventory(args.data_root, json.loads(args.seeds.read_text()), args.output,
                               historical_roots=args.historical_root), indent=2))
