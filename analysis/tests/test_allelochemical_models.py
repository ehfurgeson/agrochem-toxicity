import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_models import (
    TanimotoClassifier,
    _fit_predict,
    applicability,
    evaluate,
    profiles,
    representatives,
)
from structure import DESCRIPTORS, structure_features
from structure_models import feature_matrix


def fixture():
    rows, features = [], {}
    for i, smiles in enumerate(['CC', 'CCO', 'CCC', 'CCCO', 'CCCC', 'CCCCO',
                                'CCCCC', 'CCCCCO', 'CCCCCC', 'CCCCCCO']):
        f = structure_features(smiles)
        key = f['structure_inchikey']
        features[key] = f
        rows.append({'full_key': key, 'global_group': key, 'fold': i // 2, 'target': i % 2})
    return rows, features


def test_preprocessing_and_applicability_use_training_only():
    rows, f = fixture()
    train, test = rows[:6], rows[6:]
    profile = next(p for p in profiles() if p['id'] == 'lr-descriptors-C1')
    model, first = _fit_predict(train, test, f, 'target', profile)
    assert model[-2].mean_[0] == pytest.approx(np.mean([f[r['full_key']][DESCRIPTORS[0]] for r in train]))
    domain = applicability(train, test, f, 'target')
    assert all(v['nearest_training_key'] in {r['full_key'] for r in train} for v in domain.values())
    assert all(v['similarity'] < 1 for v in domain.values())
    for r in test:
        r['target'] = 1 - r['target']
    _, second = _fit_predict(train, test, f, 'target', profile)
    assert first == second
    before = feature_matrix(list(f.values()), 'combined')
    for value in f.values():
        value.update(evidence_tier='P1', toxicity_prediction=1, source='evil', model_1_target=1)
    assert np.allclose(before, feature_matrix(list(f.values()), 'combined'), equal_nan=True)


def test_nested_fold_comparison_has_matched_memberships_and_no_self_references():
    rows, features = fixture()
    configs = [profiles()[0], next(p for p in profiles() if p['id'] == 'lr-descriptors-C1')]
    preds, summary, _, selected, _ = evaluate(rows, features, 'target', configs)
    assert len(selected) == 5
    for profile in [p['id'] for p in configs]:
        for calibration in ('raw', 'sigmoid'):
            subset = [r for r in preds if r['profile'] == profile and r['calibration'] == calibration]
            assert {r['full_key'] for r in subset} == {r['full_key'] for r in rows}
            assert all(r['nearest_training_key'] != r['full_key'] for r in subset)
    assert any(r['profile'] == 'nested_selected' and r['fold'] == 'pooled' for r in summary)
    broken = [dict(r, global_group='same') for r in rows]
    with pytest.raises(ValueError, match='leakage'):
        evaluate(broken, features, 'target', configs)


def test_tanimoto_neighbor_and_label_blind_representatives():
    model = TanimotoClassifier(1).fit([[1, 0], [0, 1]], [0, 1])
    assert model.predict_proba([[1, 0]]).tolist() == [[1, 0]]
    rows = [{'full_key': 'a', 'global_group': 'g', 'actual': 0},
            {'full_key': 'b', 'global_group': 'g', 'actual': 1}]
    chosen = representatives(rows)[0]['full_key']
    for r in rows:
        r['actual'] = 1 - r['actual']
    assert representatives(rows)[0]['full_key'] == chosen


def test_outer_labels_cannot_fit_calibration_or_choose_outer_profile():
    rows, features = fixture()
    configs = [profiles()[0], next(p for p in profiles() if p['id'] == 'lr-descriptors-C1')]
    first = evaluate(rows, features, 'target', configs)
    for row in rows:
        if row['fold'] == 0:
            row['target'] = 1 - row['target']
    second = evaluate(rows, features, 'target', configs)
    def scores(result):
        return {(r['profile'], r['calibration'], r['full_key']): r['probability']
                for r in result[0] if r['fold'] == 0}
    assert scores(first) == scores(second)
    assert first[3][0] == second[3][0]


def test_multicomponent_structure_abstains_without_becoming_negative():
    rows, features = fixture()
    rows.append({'full_key': 'salt', 'global_group': 'salt', 'fold': 0, 'target': 1})
    features['salt'] = structure_features('CC.[Na+]')
    preds, _, _, _, _ = evaluate(rows, features, 'target', [profiles()[0]])
    held = [r for r in preds if r['full_key'] == 'salt']
    assert held and all(r['actual'] == 1 and r['probability'] is None for r in held)
    assert all(r['feature_status'] == 'multicomponent' for r in held)
