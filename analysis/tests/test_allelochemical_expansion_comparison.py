import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_expansion_comparison import compare, fixed_partitions, run
from allelochemical_models import profiles
from allelochemical_release import release, table, verify_products
from data_sprint import read_csv
from structure import structure_features


def fixture():
    rows, features, folds = [], {}, {}
    for i, smiles in enumerate(['CC', 'CCO', 'CCC', 'CCCO', 'CCCC', 'CCCCO',
                                'CCCCC', 'CCCCCO', 'CCCCCC', 'CCCCCCO']):
        f = structure_features(smiles)
        key = f['structure_inchikey']
        rows.append({'full_key': key, 'canonical_smiles': smiles, 'connectivity': key[:14],
                     'scaffold': 'ACYCLIC', 'global_group': key, 'model_1_target': i % 2,
                     'model_2_target': None, 'source_lineage_ids': [], 'protected_source_ids': []})
        features[key], folds[key] = f, i // 2
    return rows, features, folds


def test_new_connected_compound_and_bridged_old_folds_are_protected():
    old, _, folds = fixture()
    expanded = copy.deepcopy(old)
    # Newly discovered lineage merges original folds zero and one.
    for row in expanded[:4]:
        row['global_group'] = 'merged'
    expanded += [dict(expanded[0], full_key='new-linked'),
                 dict(expanded[0], full_key='new-unlinked', global_group='new')]
    parts, audit = fixed_partitions(old, expanded, folds)
    assert {r['full_key'] for _, _, _, test in parts for r in test} == set(folds)
    for fold, baseline, train, test in parts:
        assert {r['full_key'] for r in test} == {k for k, f in folds.items() if f == fold}
        assert not {r['global_group'] for r in train} & {r['global_group'] for r in test}
        assert 'new-unlinked' in {r['full_key'] for r in train}
        if fold in (0, 1):
            assert not {r['full_key'] for r in expanded[:4]} & {r['full_key'] for r in baseline}
            assert 'new-linked' not in {r['full_key'] for r in train}
        else:
            assert 'new-linked' in {r['full_key'] for r in train}
    assert len(audit) == 5 * len(expanded)


def test_changed_targets_are_excluded_and_missing_identities_fail():
    old, _, folds = fixture()
    expanded = copy.deepcopy(old)
    expanded[0]['model_1_target'] = 1
    parts, _ = fixed_partitions(old, expanded, folds)
    assert old[0]['full_key'] not in {r['full_key'] for _, _, _, test in parts for r in test}
    with pytest.raises(ValueError, match='removed baseline'):
        fixed_partitions(old, expanded[1:], folds)
    with pytest.raises(ValueError, match='Missing frozen'):
        fixed_partitions(old, expanded, {})
    with pytest.raises(ValueError, match='Duplicate'):
        fixed_partitions(old, expanded + expanded[:1], folds)


def test_later_baseline_keeps_training_additions_out_of_original_evaluation():
    original, _, folds = fixture()
    earlier_addition = dict(original[0], full_key='earlier', global_group='earlier')
    latest_addition = dict(original[0], full_key='latest', global_group=original[0]['global_group'])
    previous = original + [earlier_addition]
    expanded = previous + [latest_addition]
    with pytest.raises(ValueError, match='Missing frozen'):
        fixed_partitions(previous, expanded, folds)
    parts, _ = fixed_partitions(previous, expanded, folds, original)
    for fold, baseline, train, test in parts:
        assert 'earlier' in {r['full_key'] for r in baseline}
        assert 'earlier' in {r['full_key'] for r in train}
        assert not {'earlier', 'latest'} & {r['full_key'] for r in test}
        assert {r['full_key'] for r in test} == {k for k, f in folds.items() if f == fold}
        assert ('latest' in {r['full_key'] for r in train}) == (fold != 0)


def test_expansion_outcomes_do_not_select_baseline_rule():
    old, features, folds = fixture()
    parts, _ = fixed_partitions(old, old, folds)
    first = compare(parts, features, [profiles()[0]])
    # Vary only expanded training labels, keeping baseline/test records intact.
    changed = [(fold, baseline, [dict(r, model_1_target=1-r['model_1_target']) for r in train], test)
               for fold, baseline, train, test in parts]
    second = compare(changed, features, [profiles()[0]])
    assert first[3] == second[3]
    assert [r for r in first[0] if r['condition'] == 'baseline_membership'] == [
        r for r in second[0] if r['condition'] == 'baseline_membership']


def test_release_reuses_frozen_evaluation_and_fits_only_model_one(tmp_path):
    rows, _, folds = fixture()
    for name, cohort in [('old', rows), ('expanded', rows)]:
        with release(tmp_path / name, []) as dest:
            table(dest / 'compound_labels.csv', cohort)
            table(dest / 'evidence_ledger.csv', [], ['evidence_id'])
    with release(tmp_path / 'validation', []) as dest:
        table(dest / 'primary_joint_folds.csv', [{'full_key': k, 'fold': f} for k, f in folds.items()])
    output = tmp_path / 'comparison'
    run(tmp_path / 'old', tmp_path / 'expanded', tmp_path / 'validation', output,
        configs=[profiles()[0]])
    verify_products(output)
    predictions = read_csv(output / 'matched_predictions.csv')
    for condition in ('baseline_membership', 'expanded_membership'):
        subset = [r for r in predictions if r['condition'] == condition]
        assert len(subset) == len(rows)
        assert {r['full_key']: int(r['fold']) for r in subset} == folds
    assert not (output / 'model_2').exists()
