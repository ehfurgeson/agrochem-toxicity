"""Read bulk COCONUT and LOTUS exports and cache versioned prediction features."""

import argparse
import csv
import multiprocessing
from itertools import batched
from pathlib import Path

import numpy as np
import polars as pl
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdFingerprintGenerator, rdMolDescriptors

from formula import FORMULA_FEATURES
from structure import DESCRIPTORS, FINGERPRINT_SIZE, molecule_features

MODEL1_FEATURES = [*FORMULA_FEATURES, *DESCRIPTORS]
TOX_FEATURES = ['molecular_weight', 'tpsa', 'hbd', 'hba', 'rotatable_bonds', 'rings', 'fraction_sp3']
MORGAN = rdFingerprintGenerator.GetMorganGenerator(
    radius=2, fpSize=FINGERPRINT_SIZE, includeChirality=True)
SOURCE_FIELDS = ['source', 'record', 'source_id', 'original_smiles', 'provider_key', 'name']
SCHEMA = {
    **dict.fromkeys(SOURCE_FIELDS, pl.String), 'record': pl.UInt32,
    **dict.fromkeys(['full_key', 'canonical_smiles', 'identity_status', 'model1_status',
                    'feature_error'], pl.String),
    'daphnia_eligible': pl.Boolean, 'fingerprint': pl.Binary,
    **dict.fromkeys(dict.fromkeys([*MODEL1_FEATURES, *TOX_FEATURES]), pl.Float64),
}


def source_rows(coconut, lotus):
    with coconut.open(encoding='utf-8-sig', newline='') as stream:
        csv.field_size_limit(32 * 1024 * 1024)
        reader = csv.DictReader(stream)
        required = {'identifier', 'canonical_smiles', 'standard_inchi_key', 'name'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Unrecognized COCONUT CSV header')
        for record, row in enumerate(reader, 1):
            if None in row or any(row[field] is None for field in required):
                raise ValueError(f'Malformed COCONUT CSV record {record}')
            yield ('coconut', record, row['identifier'], row['canonical_smiles'],
                   row['standard_inchi_key'], row['name'])
    with lotus.open(encoding='utf-8-sig') as stream:
        for record, line in enumerate(stream, 1):
            fields = line.split()
            smiles, identifier = fields if len(fields) == 2 else ('', '')
            yield ('lotus', record, identifier, smiles or line.strip(), '', '')


def prepare(record):
    row = dict(zip(SOURCE_FIELDS, record, strict=True))
    smiles = row['original_smiles'].strip()
    if not row['source_id'] or not smiles or any(c.isspace() for c in smiles):
        return {**row, 'identity_status': 'missing_or_malformed_record'}
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None or not mol.GetNumAtoms():
            return {**row, 'identity_status': 'invalid_smiles'}
        key = Chem.MolToInchiKey(mol)
        canonical = Chem.MolToSmiles(mol)
        row.update(full_key=key or None, canonical_smiles=canonical)
        if not key:
            return {**row, 'identity_status': 'missing_derived_key'}
        if len(Chem.GetMolFrags(mol)) != 1:
            return {**row, 'identity_status': 'multiple_components'}
        if row['source'] == 'coconut' and row['provider_key'] != key:
            return {**row, 'identity_status': 'provider_key_missing_or_conflicting'}
        mol = Chem.MolFromSmiles(canonical)
        if mol is None or Chem.MolToInchiKey(mol) != key:
            return {**row, 'identity_status': 'canonical_round_trip_failed'}
        features = molecule_features(mol, key=key, canonical_smiles=canonical)
        if features['structure_status'] == 'valid':
            row.update({k: features[k] for k in MODEL1_FEATURES})
            row['molecular_weight'] = features['mw']
            row['fraction_sp3'] = features['fraction_csp3']
            packed = np.packbits(features['fingerprint'], bitorder='little').tobytes()
        else:
            values = (Descriptors.MolWt(mol), rdMolDescriptors.CalcTPSA(mol),
                      Lipinski.NumHDonors(mol), Lipinski.NumHAcceptors(mol),
                      Lipinski.NumRotatableBonds(mol), Lipinski.RingCount(mol),
                      rdMolDescriptors.CalcFractionCSP3(mol))
            row.update(zip(TOX_FEATURES, values, strict=True))
            row['logp'] = Crippen.MolLogP(mol)
            packed = DataStructs.BitVectToBinaryText(MORGAN.GetFingerprint(mol))
        daphnia = (features['structure_status'] == 'valid'
                   and not any(center.specified == Chem.StereoSpecified.Unspecified
                               for center in Chem.FindPotentialStereo(mol)))
        return {**row, 'identity_status': 'valid', 'model1_status': features['structure_status'],
                'daphnia_eligible': daphnia, 'fingerprint': packed}
    except (ValueError, RuntimeError, OverflowError) as exc:
        return {**row, 'identity_status': 'rdkit_processing_error', 'feature_error': str(exc)}


def run_batch(work):
    path, records = work
    table = pl.DataFrame([prepare(row) for row in records], schema=SCHEMA)
    temporary = path.with_suffix('.tmp')
    table.write_parquet(temporary, compression='zstd')
    temporary.replace(path)
    return path.name, table.height


def quiet_rdkit():
    RDLogger.DisableLog('rdApp.*')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('coconut', 'lotus', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    records = source_rows(args.coconut, args.lotus)
    args.output.mkdir(parents=True, exist_ok=True)
    work = ((path, batch) for index, batch in enumerate(batched(records, 4096))
            if not (path := args.output / f'part-{index:04d}.parquet').exists())
    with multiprocessing.get_context('spawn').Pool(args.workers, initializer=quiet_rdkit) as pool:
        for index, (name, count) in enumerate(pool.imap_unordered(run_batch, work), 1):
            if index % 10 == 1:
                print(name, count, 'completed batches this invocation:', index, flush=True)


if __name__ == '__main__':
    main()
