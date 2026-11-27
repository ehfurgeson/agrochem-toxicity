"""Find older Daphnia archive results eligible for bibliographic review."""

import argparse
import json
from collections import Counter
from pathlib import Path

from agrotox.ecotox_inventory import digest

from daphnia_transfer import EXTERNAL, POLICIES, bulk_rows
from evidence_models import read
from evidence_release import write_csv


def run(archive, catalog, output):
    script_root = Path(__file__).resolve().parent
    paths = (archive, catalog, EXTERNAL, POLICIES, Path(__file__),
             script_root / 'daphnia_transfer.py', script_root / 'evidence_release.py',
             script_root / 'uv.lock', script_root.parent / 'pipeline/src/agrotox/ecotox_selected.py',
             script_root.parent / 'pipeline/src/agrotox/ecotox_inventory.py')
    inputs = {str(path.resolve()): digest(path) for path in paths}
    candidates, audit = bulk_rows(archive, read(catalog), json.loads(EXTERNAL.read_bytes()), citation_audit=True)
    if any(digest(path) != expected for path, expected in inputs.items()):
        raise ValueError('A citation-audit input changed during review')
    output.mkdir(parents=True, exist_ok=False)
    products = {}
    if candidates:
        path = output / 'needs_citation_review.csv'
        write_csv(path, candidates)
        products[path.name] = digest(path)
    manifest = {
        'status': 'citation_review_only', 'rows': len(candidates),
        'references': len({row['reference_number'] for row in candidates}),
        'rows_by_basis': dict(Counter(row['basis'] for row in candidates)),
        'audit': audit, 'inputs': inputs, 'products': products,
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'catalog', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive, args.catalog, args.output), indent=2))
