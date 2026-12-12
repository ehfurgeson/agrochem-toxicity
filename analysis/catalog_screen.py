"""Score the COCONUT and LOTUS feature inventory and write auditable Parquet results."""

import argparse
import json
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from itertools import chain
from pathlib import Path

import joblib
import numpy as np
import polars as pl
from rdkit import Chem, rdBase
from scipy.sparse import csr_matrix
from sklearn import __version__ as sklearn_version

from catalog_screen_features import MODEL1_FEATURES, SOURCE_FIELDS, TOX_FEATURES, source_rows
from catalog_screen_models import fit_models
from data_sprint import sha256
from research_followup import CHEMISTRY

BATCH_SIZE = 16384
OUTPUT_FIELDS = ['full_key', 'canonical_smiles', 'model1_status', 'daphnia_eligible']
SCORE_POLICY = (
    'Model 1 is the pinned raw ChEMBL-successor logistic fit. Toxicity estimators were '
    'refitted on their stated cohorts; training_match marks in-sample outputs. No '
    'operating threshold or combined toxicity score was applied. Class scores are raw. '
    'Numeric outputs are log10 of the model-specific native units. Daphnia uses the '
    'nominal, static, 48-hour immobilization endpoint. The frozen and expanded panels '
    'reserve Küster holdout chemistry. The monoterpene probe reserves its own holdout. '
    'Daphnia scores for supported organic molecules with unspecified stereochemistry '
    'are extrapolations flagged by daphnia_eligible=False. '
    'The published December mammalian cohort is retained, including the reviewed oral '
    'tested-form mismatch. Constant reference baselines and intermediate acquisition '
    'checkpoints are omitted from the model panel.'
)


def save(table, path):
    temporary = path.with_suffix('.tmp')
    table.write_parquet(temporary, compression='zstd')
    temporary.replace(path)


def descriptors(table, columns):
    return table.select(columns).to_numpy(order='c').astype(np.float64, copy=False)


def chemistry(molecules, tox, logp):
    halogens_and_charge = []
    for mol in molecules:
        counts = Counter(atom.GetAtomicNum() for atom in mol.GetAtoms())
        halogens_and_charge.append([counts[9], counts[17], counts[35], counts[53],
                                    Chem.GetFormalCharge(mol)])
    return np.column_stack((tox, logp, np.array(halogens_and_charge).reshape(-1, 5)))


def score_part(table, models):
    keys = table['full_key'].to_list()
    result = {field: table[field] for field in OUTPUT_FIELDS}
    raw_tox = descriptors(table, TOX_FEATURES)
    logp = descriptors(table, ['logp'])
    raw_bits = np.frombuffer(b''.join(table['fingerprint']), dtype=np.uint8).reshape(-1, 256)
    bits = np.unpackbits(raw_bits, axis=1, bitorder='little')
    numeric = {
        tuple(TOX_FEATURES): raw_tox,
        (*TOX_FEATURES, 'logp'): np.column_stack((raw_tox, logp)),
        tuple(MODEL1_FEATURES): np.nan_to_num(descriptors(table, MODEL1_FEATURES),
                                              nan=np.nan, posinf=np.nan, neginf=np.nan),
    }
    molecules = np.asarray([Chem.MolFromSmiles(smi) for smi in table['canonical_smiles']],
                           dtype=object)
    if any(model.representation == 'chemistry' for model in models):
        numeric[tuple(CHEMISTRY)] = chemistry(molecules, raw_tox, logp)
    joined = {('numeric_morgan', tuple(TOX_FEATURES)): np.column_stack(
                  (raw_tox.astype(np.float32), bits)),
              ('model1_morgan', tuple(MODEL1_FEATURES)): np.column_stack(
                  (numeric[tuple(MODEL1_FEATURES)], bits))}
    tox_eligible = np.isfinite(raw_tox).all(axis=1)
    m1_eligible = table['model1_status'].to_numpy() == 'valid'
    domains = {}
    for spec in models:
        prefix = spec.name
        is_daphnia = prefix.startswith('daphnia_')
        eligible = m1_eligible.copy() if prefix == 'model1' else tox_eligible.copy()
        if is_daphnia:
            eligible &= m1_eligible
        values = numeric.get(spec.columns)
        if values is not None and prefix != 'model1':
            eligible &= np.isfinite(values).all(axis=1)
        positions = np.flatnonzero(eligible)
        indexer = slice(None) if len(positions) == len(keys) else positions
        if spec.representation == 'morgan':
            x = bits[indexer]
            if spec.task == 'log10_regression':
                x = csr_matrix(x, dtype=np.float64)
        elif spec.representation in {'numeric_morgan', 'model1_morgan'}:
            x = joined[spec.representation, spec.columns][indexer]
        elif spec.representation == 'daphnia_tanimoto':
            x = molecules[indexer]
        else:
            x = values[indexer]
        result[prefix + '__training_match'] = np.fromiter(
            (key in spec.training_keys for key in keys), dtype=np.bool_, count=len(keys))
        if spec.bounds is not None:
            low, high = spec.bounds
            cache_key = (spec.columns, low.tobytes(), high.tobytes(), eligible.tobytes())
            if cache_key not in domains:
                counts = np.full(len(keys), -1, dtype=np.int16)
                counts[positions] = ((values[positions] < low)
                                     | (values[positions] > high)).sum(axis=1)
                domains[cache_key] = pl.Series(counts).replace(-1, None).cast(pl.UInt8)
            result[prefix + '__outside_training_feature_ranges'] = domains[cache_key]
        labels = ('low', 'medium', 'high') if spec.task == 'multiclass' else (
            ('log10_prediction',) if spec.task == 'log10_regression' else ('score',))
        score = np.full((len(keys), len(labels)), np.nan, dtype=np.float32)
        if len(positions):
            if spec.task == 'multiclass':
                score[positions, :] = spec.model.predict_proba(x)
            else:
                score[positions, 0] = (spec.model.predict_proba(x)[:, 1]
                                       if spec.task == 'binary' else spec.model.predict(x))
            if not np.isfinite(score[positions]).all():
                raise ValueError(f'Nonfinite model output for {prefix}')
        for i, label in enumerate(labels):
            result[prefix + '__' + label] = pl.Series(score[:, i]).fill_nan(None)
    return pl.DataFrame(result)


def model_cache(output, threads):
    cache = output / 'refits.joblib'
    if cache.exists():
        raise ValueError(f'{cache} already exists. Use a fresh model build directory.')
    write_model_cache(output, list(fit_models(threads)))


def write_model_cache(output, models):
    cache = output / 'refits.joblib'
    if len({model.name for model in models}) != len(models):
        raise ValueError('Repeated model identifier')
    inputs = {str(path): sha256(path) for path in sorted({p for m in models for p in m.source})}
    report = {
        'models': [model.manifest() for model in models],
        'model_input_sha256': inputs,
        'runtime': {'rdkit': rdBase.rdkitVersion, 'scikit_learn': sklearn_version,
                    'numpy': np.__version__, 'polars': pl.__version__},
        'unavailable': {
            'ar_agonist_transactivation': 'insufficient grouped support in archived benchmark',
            'measured_daphnia_48h_immobilization': 'no supported frozen measured-basis fit',
            'assay_assisted_oral': 'requires measured assay inputs beyond these structure exports',
            'provider_TEST_or_CATMoS_lookup': 'provider outputs are not locally fitted estimators; '
                                              'local CATMoS student is included',
        },
        'score_policy': SCORE_POLICY,
    }
    temporary = cache.with_suffix('.tmp')
    joblib.dump(models, temporary, compress=3)
    report['model_cache_sha256'] = sha256(temporary)
    cache_meta = output / 'model_panel.json'
    cache_meta.write_text(json.dumps(report, indent=2) + '\n')
    temporary.replace(cache)


def inventory(root, feature_paths):
    rows = pl.scan_parquet(feature_paths)
    sources = rows.select([*SOURCE_FIELDS, 'full_key', 'canonical_smiles', 'identity_status',
                           'feature_error'])
    ledger = root / 'source_records.parquet'
    sources.sink_parquet(ledger, compression='zstd')
    # The ordered input starts with COCONUT. A second source with the same exact key
    # is retained in the ledger and references one prediction row.
    unique = (rows.filter(pl.col('identity_status') == 'valid')
              .unique('full_key', keep='first', maintain_order=True)
              .select([*OUTPUT_FIELDS, *dict.fromkeys([*MODEL1_FEATURES, *TOX_FEATURES]),
                       'fingerprint']))
    unique_path = root / 'unique_features.parquet'
    unique.sink_parquet(unique_path, compression='zstd', row_group_size=BATCH_SIZE)
    return ledger, unique_path


def score_batches(unique, score_dir, models, workers):
    def write(index, batch):
        path = score_dir / f'part-{index:05d}.parquet'
        save(score_part(batch, models), path)
        if index % 5 == 0:
            print('Scored batch', index, 'size', batch.height, flush=True)
        return path

    parts = []
    pending = deque()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for index, batch in enumerate(pl.scan_parquet(unique).collect_batches(chunk_size=BATCH_SIZE)):
            pending.append(pool.submit(write, index, batch))
            if len(pending) >= workers:
                parts.append(pending.popleft().result())
        parts.extend(future.result() for future in pending)
    return parts


def run(output, coconut, lotus, workers):
    input_hashes = {str(p): sha256(p) for p in (coconut, lotus)}
    panel_dir = output / 'model-cache'
    panel = json.loads((panel_dir / 'model_panel.json').read_text())
    refits = panel_dir / 'refits.joblib'
    if sha256(refits) != panel['model_cache_sha256']:
        raise ValueError('Refit cache checksum mismatch')
    models = joblib.load(refits)
    feature_paths = sorted((output / 'features').glob('part-*.parquet'))
    if not feature_paths:
        raise ValueError('Missing completed features')
    ledger, unique = inventory(output, feature_paths)
    records = pl.scan_parquet(ledger).select(SOURCE_FIELDS).collect_batches(chunk_size=BATCH_SIZE)
    actual_records = chain.from_iterable(batch.iter_rows() for batch in records)
    for expected, actual in zip(source_rows(coconut, lotus), actual_records, strict=True):
        if expected != actual:
            raise ValueError(f'Feature inventory differs from {expected[0]} record {expected[1]}')
    score_dir = output / 'score-parts'
    score_dir.mkdir(exist_ok=True)
    parts = score_batches(unique, score_dir, models, workers)
    predictions = output / 'predictions.parquet'
    pl.scan_parquet(parts).sink_parquet(predictions, compression='zstd', row_group_size=BATCH_SIZE)
    pred = pl.scan_parquet(predictions)
    source = pl.scan_parquet(ledger)
    sources = (source.group_by(['source', 'identity_status']).len()
               .sort(['source', 'identity_status']).collect().to_dicts())
    per_source = (source.filter(pl.col('identity_status') == 'valid').group_by('source')
                  .agg(pl.col('full_key').n_unique().alias('unique_keys'))
                  .sort('source').collect().to_dicts())
    scores = [spec.name + ('__low' if spec.task == 'multiclass' else '__log10_prediction'
                           if spec.task == 'log10_regression' else '__score') for spec in models]
    coverage = pred.select(
        [pl.col(c).count().alias(c) for c in scores] +
        [pl.col(m.name + '__training_match').sum() for m in models] +
        [pl.len().alias('unique_structures'), pl.col('full_key').n_unique().alias('unique_keys'),
         pl.col('daphnia_eligible').sum().alias('daphnia_identity_policy_matches')]
    ).collect().row(0, named=True)
    all_keys = pred.select('full_key')
    expected = source.filter(pl.col('identity_status') == 'valid').select('full_key').unique()
    if (coverage['unique_structures'] != coverage['unique_keys']
            or expected.join(all_keys, on='full_key', how='anti').select(pl.len()).collect().item()
            or all_keys.join(expected, on='full_key', how='anti').select(pl.len()).collect().item()):
        raise ValueError('Predictions and source identity ledger differ')
    coverage_rows = [
        {**spec.manifest(), 'scored': coverage[column],
         'catalog_training_matches': coverage[spec.name + '__training_match'],
         'abstained_after_identity': coverage['unique_structures'] - coverage[column]}
        for column, spec in zip(scores, models, strict=True)
    ]
    if input_hashes != {str(p): sha256(p) for p in (coconut, lotus)}:
        raise ValueError('Source input changed during screening')
    summary = {
        'unique_structures': coverage['unique_structures'], 'source_counts': sources,
        'valid_unique_keys_by_source': per_source, 'models': coverage_rows,
        'daphnia_identity_policy_matches': coverage['daphnia_identity_policy_matches'],
        'model_input_sha256': panel['model_input_sha256'], 'runtime': panel['runtime'],
        'unavailable': panel['unavailable'], 'score_policy': SCORE_POLICY,
        'source_file_sha256': input_hashes,
        'screen_code_sha256': {
            name: sha256(Path(__file__).with_name(name))
            for name in ('catalog_screen.py', 'catalog_screen_features.py',
                         'catalog_screen_models.py', 'structure.py', 'evidence_release.py')
        },
        'product_sha256': {p.name: sha256(p) for p in (ledger, predictions)},
        'source_join': ('Filter source_records.parquet to identity_status=valid and join to '
                        'predictions.parquet on full_key. Each input record remains in the ledger.'),
        'abstentions': {
            'identity': 'See identity_status for each source record.',
            'model1': 'See model1_status for single-component identities.',
            'daphnia': 'Scores require supported organic chemistry. daphnia_eligible records '
                       'whether the molecule also meets the frozen stereochemistry policy.',
            'other_toxicity': 'A null score indicates missing or nonfinite model features.',
        },
    }
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2) + '\n')
    print('Verified', coverage['unique_structures'], 'keys and', len(models), 'models', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--coconut', type=Path)
    parser.add_argument('--lotus', type=Path)
    parser.add_argument('--fit-only', action='store_true')
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--score-workers', type=int, default=2)
    args = parser.parse_args()
    if args.fit_only:
        folder = args.output / 'model-cache'
        folder.mkdir(parents=True, exist_ok=True)
        model_cache(folder, args.threads)
    elif args.coconut and args.lotus:
        run(args.output, args.coconut, args.lotus, args.score_workers)
    else:
        parser.error('--coconut and --lotus are required when scoring')


if __name__ == '__main__':
    main()
