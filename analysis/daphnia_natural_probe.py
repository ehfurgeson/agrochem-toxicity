"""Check the frozen nominal Daphnia cohort against independent monoterpene measurements."""

import argparse
import json
import math
from collections import Counter
from pathlib import Path

from agrotox.ecotox_inventory import digest
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator
from sklearn.kernel_ridge import KernelRidge

from daphnia_transfer import _fit, _identity, external_split, scores
from evidence_models import read
from evidence_release import FEATURES, write_csv

REVIEW = Path(__file__).with_name('resources') / 'daphnia_monoterpene_probe_v1.json'
FROZEN_COHORT_SHA256 = '1557b9e2d6605e0862bc4ea50cfe54668b4a23a0f4cc62b6907814175a2bbf1e'
PROTOCOL = 'external_monoterpene_study_and_scaffold'
MORGAN = rdFingerprintGenerator.GetMorganGenerator(radius = 2, fpSize = 2048)


def holdout_series(review, source_pdf):
    source = review['source']
    if digest(source_pdf) != source['sha256']:
        raise ValueError('Source does not match the reviewed Yammine et al. PDF')
    records = []
    for row in review['results']:
        identity = _identity(row['smiles'])
        if not identity or identity['full_key'] != row['full_key']:
            raise ValueError('Review requires matching full-key structure identity')
        records.append({
            **row, **identity, 'source_lineage_id': source['doi'], 'source_locator': source['locator'],
            'observation_id': 'source:' + row['full_key'], 'basis': 'nominal',
            'target': math.log10(row['ec50_mg_l']),
        })
    if len({row['full_key'] for row in records}) != len(records) or not records:
        raise ValueError('Require unique source measurements')
    return records


def fingerprint_probe(train, test):
    def fingerprints(rows):
        return [MORGAN.GetFingerprint(Chem.MolFromSmiles(row['smiles'])) for row in rows]

    train_fps, test_fps = fingerprints(train), fingerprints(test)
    train_kernel = [DataStructs.BulkTanimotoSimilarity(fp, train_fps) for fp in train_fps]
    test_kernel = [DataStructs.BulkTanimotoSimilarity(fp, train_fps) for fp in test_fps]
    counts = Counter(row['full_key'] for row in train)
    weights = [1 / counts[row['full_key']] for row in train]
    study_targets = [row['target'] for row in train]
    center = math.fsum(value * weight for value, weight in zip(study_targets, weights, strict = True))
    center /= math.fsum(weights)
    fit = KernelRidge(alpha = 1.0, kernel = 'precomputed').fit(
        train_kernel, [target - center for target in study_targets], sample_weight = weights,
    )
    return [{
        'basis': 'nominal', 'protocol': PROTOCOL, 'fold': 0, 'profile': 'ridge_morgan',
        'observation_id': row['observation_id'], 'full_key': row['full_key'],
        'study': row['source_lineage_id'], 'observed': row['target'], 'predicted': float(prediction + center),
        'max_training_tanimoto': max(similarities),
    } for row, prediction, similarities in zip(test, fit.predict(test_kernel), test_kernel, strict = True)]


def run(study_series, source_pdf, output):
    paths = [study_series, source_pdf, REVIEW, Path(__file__), Path(__file__).with_name('daphnia_transfer.py'),
             Path(__file__).with_name('evidence_models.py'), Path(__file__).with_name('uv.lock')]
    inputs = {str(path.resolve()): digest(path) for path in paths}
    if inputs[str(study_series.resolve())] != FROZEN_COHORT_SHA256:
        raise ValueError('Expected the frozen, pre-probe Daphnia benchmark study series')
    cohort = [row for row in read(study_series) if row['basis'] == 'nominal']
    cohort = [{**row, **{field: float(row[field]) for field in (*FEATURES, 'target', 'logp')}}
              for row in cohort]
    test = holdout_series(json.loads(REVIEW.read_bytes()), source_pdf)
    train = external_split(cohort, test)
    predictions = _fit(train, test, 'nominal', PROTOCOL, 0)
    if not predictions:
        raise ValueError('Insufficient training structures after external holdout')
    predictions += fingerprint_probe(train, test)
    if any(digest(path) != expected for path, expected in inputs.items()):
        raise ValueError('Probe input changed during evaluation')
    output.mkdir(parents = True, exist_ok = False)
    products = {}
    for name, data in (
        ('training.csv', train), ('external.csv', test), ('predictions.csv', predictions),
        ('metrics.csv', scores(predictions)),
    ):
        path = output / name
        write_csv(path, data)
        products[name] = digest(path)
    manifest = {
        'status': 'exploratory_no_promotion', 'target': 'log10(mg/L)', 'train_rows': len(train),
        'train_structures': len({row['full_key'] for row in train}),
        'external_studies': len({row['source_lineage_id'] for row in test}), 'test_rows': len(test),
        'morgan_radius': 2, 'morgan_bits': 2048, 'kernel_ridge_alpha': 1.0,
        'inputs': inputs, 'products': products,
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent = 2) + '\n', encoding = 'utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for arg in ('study_series', 'source_pdf', 'output'):
        parser.add_argument(arg, type = Path)
    args = parser.parse_args()
    print(json.dumps(run(args.study_series, args.source_pdf, args.output), indent = 2))
