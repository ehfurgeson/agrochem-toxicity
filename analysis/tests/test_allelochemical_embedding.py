import sys
from pathlib import Path

import numpy as np
import pytest
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_embedding import cohort, prepare_matrix
from allelochemical_release import release, table
from structure import structure_features


def test_shared_constant_bits_retain_exact_tanimoto_distances():
    smiles = ['CCO', 'CCCO', 'CCCCO']
    features = [structure_features(s) for s in smiles]
    _, distances, info = prepare_matrix(features, 'morgan')
    generator = rdFingerprintGenerator.GetMorganGenerator(
        radius=2, fpSize=2048, includeChirality=True,
    )
    fingerprints = [generator.GetFingerprint(Chem.MolFromSmiles(s)) for s in smiles]
    assert any(all(f['fingerprint'][i] for f in features) for i in range(2048))
    for i in range(len(smiles)):
        for j in range(len(smiles)):
            assert distances[i, j] == pytest.approx(
                1 - DataStructs.TanimotoSimilarity(fingerprints[i], fingerprints[j]))
    assert info['scaling'].startswith('center only')


@pytest.mark.parametrize('representation', ['morgan', 'descriptors', 'combined'])
def test_class_and_provenance_fields_cannot_change_embedding_inputs(representation):
    features = [structure_features(s) for s in ['CCO', 'CCCC', 'c1ccccc1', 'CC(=O)O']]
    before = prepare_matrix(features, representation)
    for i, row in enumerate(features):
        row.update(model_1_target=i % 2, model_2_target=1 - i % 2,
                   evidence_tier='P1', source='changed', toxicity=99999,
                   compound_id='new', full_key='new')
    after = prepare_matrix(features, representation)
    assert np.array_equal(before[0], after[0])
    assert np.array_equal(before[1], after[1])


def test_exact_cohort_excludes_multicomponent_forms_without_parent_substitution(tmp_path):
    rows = []
    for smiles, target in [('CCO', 1), ('CCCC', 0), ('CCO.[Na+]', 0), ('CCCCC', None)]:
        rows.append({'full_key': Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)),
                     'canonical_smiles': smiles, 'model_1_target': target})
    labels = tmp_path / 'labels'
    with release(labels, []) as dest:
        table(dest / 'compound_labels.csv', rows)
        table(dest / 'evidence_ledger.csv', [
            {'full_key': r['full_key'], 'compound_name': r['canonical_smiles']} for r in rows])
    valid, _, excluded = cohort(labels, 'model_1')
    assert len(valid) == 2
    assert len(excluded) == 1
    assert excluded[0]['canonical_smiles'] == 'CCO.[Na+]'
    assert excluded[0]['target'] == 0
    assert excluded[0]['structure_status'] == 'multicomponent'
    assert {r['full_key'] for r in valid} == {r['full_key'] for r in rows[:2]}
