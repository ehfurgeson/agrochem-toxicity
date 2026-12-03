import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_addition_comparison import run
from allelochemical_models import profiles
from allelochemical_release import release, table, verify_products
from data_sprint import read_csv
from structure import structure_features


def test_comparison_uses_identical_unchanged_cases_and_protected_folds(tmp_path):
    rows = []
    for i, smiles in enumerate(['CC', 'CCO', 'CCC', 'CCCO', 'CCCC', 'CCCCO',
                                'CCCCC', 'CCCCCO', 'CCCCCC', 'CCCCCCO']):
        f = structure_features(smiles)
        rows.append({'full_key': f['structure_inchikey'], 'canonical_smiles': smiles,
                     'model_1_target': i % 2, 'model_2_target': i % 2})
    old = tmp_path / 'old'
    with release(old, []) as dest:
        table(dest / 'compound_labels.csv', rows[:8])
    rows[0]['model_1_target'] = rows[0]['model_2_target'] = 1
    expanded = tmp_path / 'expanded'
    with release(expanded, []) as dest:
        table(dest / 'compound_labels.csv', rows)
    validation = tmp_path / 'validation'
    with release(validation, []) as dest:
        table(dest / 'primary_joint_groups.csv', [
            {'full_key': r['full_key'], 'global_group': r['full_key']} for r in rows])
        table(dest / 'primary_joint_folds.csv', [
            {'full_key': r['full_key'], 'fold': i // 2} for i, r in enumerate(rows)])
    output = tmp_path / 'comparison'
    run(old, expanded, validation, output, configs=[profiles()[0]])
    verify_products(output)
    predictions = read_csv(output / 'matched_predictions.csv')
    for task in ('model_1', 'model_2'):
        previous = [r for r in predictions if r['task'] == task and r['membership'].startswith('previous')]
        new = [r for r in predictions if r['task'] == task and r['membership'] == 'expanded_membership']
        assert len(previous) == len(new) == 7
        assert {r['full_key'] for r in previous} == {r['full_key'] for r in new}
        assert rows[0]['full_key'] not in {r['full_key'] for r in new}
        assert {r['full_key']: r['fold'] for r in previous} == {r['full_key']: r['fold'] for r in new}
