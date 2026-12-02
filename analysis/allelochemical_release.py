"""Hashed, non-overwriting releases for the two allelochemical tasks."""

import json
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

from data_sprint import sha256
from evidence_release import write_csv

ROOT = Path(__file__).resolve().parents[1]


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def table(path, rows, fields=None):
    rows = list(rows)
    # Nested provenance stays lossless JSON inside CSV fields.
    write_csv(path, [{k: json.dumps(v, sort_keys=True) if isinstance(v, (list, dict)) else v
                      for k, v in row.items()} for row in rows], fields or None)


def verify_products(directory):
    directory = Path(directory).resolve()
    manifest = json.loads((directory / 'manifest.json').read_text())
    products = manifest.get('products', manifest.get('output_hashes', {}))
    if not products:
        raise ValueError(f'No product hashes: {directory}')
    for name, digest in products.items():
        path = Path(name) if Path(name).is_absolute() else directory / name
        if not path.resolve().is_relative_to(directory):
            raise ValueError('Product outside release')
        if sha256(path) != digest:
            raise ValueError(f'Product hash mismatch: {path}')
    return manifest


@contextmanager
def release(output, inputs):
    """Publish a completion manifest only after inputs and products are stable."""
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    inputs = {str(Path(p).resolve()): sha256(p) for p in inputs}
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f'.{output.name}-', dir=output.parent))
    try:
        yield stage
        if any(sha256(p) != digest for p, digest in inputs.items()):
            raise ValueError('Input changed during release')
        code = {str(p.relative_to(ROOT)): sha256(p) for p in sorted((ROOT / 'analysis').glob('*.py'))}
        locks = {str(p.relative_to(ROOT)): sha256(p) for p in
                 (ROOT / 'analysis/uv.lock', ROOT / 'pipeline/uv.lock')}
        products = {str(p.relative_to(stage)): sha256(p) for p in sorted(stage.rglob('*'))
                    if p.is_file()}
        dump(stage / 'manifest.json', {
            'schema_version': 1, 'inputs': inputs, 'code': code, 'lockfiles': locks,
            'git_checkpoint': subprocess.check_output(
                ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            'products': products,
        })
        if output.exists():
            raise FileExistsError(output)
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
