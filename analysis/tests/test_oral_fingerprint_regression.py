import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence_release import structure
from oral_fingerprint_regression import REFERENCE_PROFILES, align_reference, evaluate, features


def cohort():
    return [{**structure(smiles), 'target_log10_mg_kg': str(2 + i / 10)}
            for i, smiles in enumerate(['c1ccccc1', 'c1ccncc1', 'c1ccoc1', 'c1ccsc1',
                                       'c1cncnc1', 'C1CCCCC1', 'C1CCCC1', 'C1CCNCC1',
                                       'C1COCCN1', 'C1CCOC1'])]


def reference(rows):
    membership = [{'full_key': r['full_key'], 'fold': str(i % 5)} for i, r in enumerate(rows)]
    predictions = [{'scenario': 'frozen_A', 'task': 'regression', 'evaluation_stratum': 'frozen_A',
                    'profile': name, 'full_key': r['full_key'], 'fold': str(i % 5),
                    'observed': r['target_log10_mg_kg'], 'predicted': '2.5'}
                   for name in REFERENCE_PROFILES for i, r in enumerate(rows)]
    return membership, predictions


def test_partial_or_changed_reference_predictions_are_rejected():
    rows = cohort()
    membership, predictions = reference(rows)
    with pytest.raises(ValueError, match='same frozen-A cases'):
        align_reference(rows, rows, membership, predictions[:-1])
    predictions[0]['observed'] = '99'
    with pytest.raises(ValueError, match='target or fold mismatch'):
        align_reference(rows, rows, membership, predictions)


def test_wider_universe_chemistry_bridges_cannot_leak_across_saved_folds():
    rows = cohort()
    membership, predictions = reference(rows)
    # A row outside frozen A bridges one scaffold to another connectivity.
    bridge = {**rows[0], 'full_key': 'new', 'scaffold': rows[1]['scaffold']}
    membership.append({'full_key': 'new', 'fold': '0'})
    with pytest.raises(ValueError, match='leaks a connected chemical group'):
        align_reference(rows, [*rows, bridge], membership, predictions)


def test_fingerprint_features_reject_a_wrong_exact_key():
    rows = cohort()
    rows[0]['full_key'] = rows[1]['full_key']
    with pytest.raises(ValueError, match='exact single-structure key'):
        features(rows)


def test_new_models_predict_all_common_cases_and_never_fit_on_their_held_targets():
    rows = cohort()
    membership, predictions = reference(rows)
    folds, groups, targets, stored = align_reference(rows, rows, membership, predictions)
    records, metrics, intervals, weights, support, fold_metrics = evaluate(rows, folds, groups, targets, stored)
    assert len(records) == len(rows) * 5
    assert all(m['n'] == len(rows) for m in metrics)
    assert len(intervals) == 4
    assert len(fold_metrics) == 25
    assert all(r['n'] == 2 for r in fold_metrics)
    assert len(weights) == 5 * (7 + 2048)
    assert all(r['train_n'] + r['test_n'] == len(rows) for r in support)
    changed = targets.copy()
    changed[folds == 0] += 100
    altered = evaluate(rows, folds, groups, changed, stored)[0]
    for profile in ('morgan_ridge_alpha10', 'descriptor_ridge_alpha10'):
        before = [r['predicted_log10_mg_kg'] for r in records
                  if r['fold'] == 0 and r['profile'] == profile]
        after = [r['predicted_log10_mg_kg'] for r in altered
                 if r['fold'] == 0 and r['profile'] == profile]
        np.testing.assert_allclose(before, after, atol=1e-10)


def test_workflow_writes_verified_results_and_refuses_to_overwrite(tmp_path):
    import json

    from data_sprint import sha256, write_csv
    from oral_fingerprint_regression import run
    from sprint_report import verify_bundle

    rows = cohort()
    membership, predictions = reference(rows)
    release, saved, output = (tmp_path / name for name in ('release', 'reference', 'output'))
    for directory, products in [
        (release, {'frozen_A_compounds.csv': rows, 'all_accepted_classification_compounds.csv': rows}),
        (saved, {'split_membership.csv': membership, 'predictions.csv': predictions}),
    ]:
        directory.mkdir()
        for name, records in products.items():
            write_csv(directory / name, records, list(records[0]))
        (directory / 'manifest.json').write_text(json.dumps({
            'inputs': {}, 'products': {name: sha256(directory / name) for name in products},
        }))
    assert len(run(release, saved, output)) == 5
    assert verify_bundle(output)['cohort_n'] == 10
    with pytest.raises(FileExistsError):
        run(release, saved, output)
