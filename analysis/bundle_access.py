"""Verify portable research bundles without modifying historical manifests.

This module deliberately uses only the standard library so an offline reader can
inspect the tracked example before installing the scientific environments.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

HASH_FIELDS = {
    'products': 'product', 'output_hashes': 'product', 'outputs': 'product',
    'inputs': 'input', 'input_hashes': 'input', 'input_sha256': 'input',
    'code': 'code', 'code_hashes': 'code', 'code_sha256': 'code',
    'lock_hashes': 'lock', 'lockfiles': 'lock', 'locks': 'lock',
}
DIGEST = re.compile(r'^[0-9a-f]{64}$')


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def contained(root, relative):
    """Reject lexical traversal and symlinks escaping an explicitly approved root."""
    root, relative = Path(root).resolve(), Path(relative)
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError(f'Escaping bundle path: {relative}')
    result = (root / relative).resolve()
    if not result.is_relative_to(root):
        raise ValueError(f'Escaping bundle path: {relative}')
    return result


class Resolver:
    """Map recorded paths using explicit roots or exact file mappings, never names.

    File mappings are {recorded_path: {root: approved_root, path: relative_path}}.
    An absolute path requires an explicit historical-prefix mapping, even if the
    recorded path happens to exist on this machine. Relative inputs use data_root;
    relative products use the manifest's parent. Longest matching prefix wins.
    """

    def __init__(self, data_root, *, roots=None, files=None):
        self.data_root = Path(data_root).resolve()
        self.roots = {Path(k): Path(v).resolve() for k, v in (roots or {}).items()}
        if any(not p.is_absolute() or '..' in p.parts for p in self.roots):
            raise ValueError('Historical roots must be absolute and cannot contain traversal')
        self.files = files or {}

    def resolve(self, recorded, *, bundle=None, product=False):
        path = Path(recorded)
        if '..' in path.parts:
            raise ValueError(f'Escaping bundle path: {recorded}')
        if recorded in self.files:
            mapping = self.files[recorded]
            return contained(mapping['root'], mapping['path'])
        if path.is_absolute():
            for old, new in sorted(self.roots.items(), key=lambda item: -len(item[0].parts)):
                if path.is_relative_to(old):
                    return contained(new, path.relative_to(old))
            raise ValueError(f'Absolute path needs an explicit root/file mapping: {recorded}')
        return contained(bundle if product else self.data_root, path)


def references(manifest):
    """Yield every supported path/digest assertion, retaining its manifest field."""
    for field, kind in HASH_FIELDS.items():
        entries = manifest.get(field, {})
        if not isinstance(entries, dict):
            continue  # Scalar code hashes contain no locator; not a file assertion.
        for name, value in entries.items():
            digest = value.get('sha256') if isinstance(value, dict) else value
            if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
                raise ValueError(f'Invalid SHA-256 in {field}: {name}')
            yield field, kind, name, digest


def inspect_bundle(manifest_path, resolver, *, dependencies=False, recursive=False):
    """Return separate product/dependency findings; do not unpickle or execute data."""
    findings, visited = [], set()

    def visit(path):
        path = Path(path).resolve()
        if path in visited:
            return
        visited.add(path)
        manifest_bytes = path.read_bytes()
        manifest = json.loads(manifest_bytes)
        product_count = 0
        for field, kind, recorded, expected in references(manifest):
            product_count += kind == 'product'
            if kind != 'product' and not dependencies:
                continue
            item = {'manifest': str(path), 'field': field, 'kind': kind,
                    'recorded_path': recorded, 'expected_sha256': expected}
            try:
                target = resolver.resolve(recorded, bundle=path.parent, product=kind == 'product')
                item['resolved_path'] = str(target)
                if not target.is_file():
                    item['status'] = 'missing'
                else:
                    item['actual_sha256'] = sha256(target)
                    item['status'] = ('verified' if item['actual_sha256'] == expected
                                      else 'hash_mismatch')
            except ValueError as error:
                item.update(status='unmapped_or_escaping', reason=str(error))
            findings.append(item)
            if (recursive and kind == 'input' and item['status'] == 'verified'
                    and target.name == 'manifest.json'):
                visit(target)
        if not product_count:
            findings.append({'manifest': str(path), 'kind': 'product',
                             'status': 'no_product_hashes'})
        if path.read_bytes() != manifest_bytes:
            raise ValueError('Manifest changed during verification')

    visit(manifest_path)
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--data-root', type=Path, default=Path.cwd())
    parser.add_argument('--mapping', type=Path, help='JSON with roots and exact files mappings')
    parser.add_argument('--dependencies', action='store_true')
    parser.add_argument('--recursive', action='store_true', help='Also verify upstream manifests')
    args = parser.parse_args()
    mapping = json.loads(args.mapping.read_text()) if args.mapping else {}
    resolver = Resolver(args.data_root, **mapping)
    findings = inspect_bundle(args.manifest, resolver,
                              dependencies=args.dependencies or args.recursive,
                              recursive=args.recursive)
    print(json.dumps(findings, indent=2))
    return int(any(item['status'] != 'verified' for item in findings))


if __name__ == '__main__':
    raise SystemExit(main())
