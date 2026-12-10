import copy

import pytest
from formula_benchmark import chart, fit, read, validate_predictions
from run_benchmark import MODEL_NAMES, digest, dump, release, table, verify
from test_benchmark import export_fixture, seal


def test_all_formula_models_and_chart_preserve_earlier_conditions(tmp_path):
    export = tmp_path / 'export'
    design = export_fixture(export)
    design['feature_sets']['formula'] = ['signal']
    dump(export / 'design.json', design)
    seal(export)
    formula = tmp_path / 'formula'
    results = fit(export, formula)
    verify(formula)
    assert len(results) == len(MODEL_NAMES)
    assert {r['scored'] for r in results} == {12}
    assert {r['n_features'] for r in read(formula / 'fit_support.csv')} == {'1'}
    assert {r['representation'] for r in read(formula / 'predictions.csv')} == {'formula'}
    assert read(formula / 'metrics.csv')[0]['macro_f1'] == '1.0'
    old_metrics, old_predictions = [], []
    for strategy in ('nested_selected', 'current_combined'):
        old_metrics.extend({**r, 'strategy': strategy} for r in read(formula / 'metrics.csv'))
        old_predictions.extend({**r, 'strategy': strategy} for r in read(formula / 'predictions.csv'))
    previous = tmp_path / 'previous'
    with release(previous, [export / 'manifest.json']) as dest:
        table(dest / 'metrics.csv', old_metrics)
        table(dest / 'predictions.csv', old_predictions)
    prior_hash = digest(previous / 'predictions.csv')
    output = tmp_path / 'chart'
    combined = chart(export, previous, formula, output)
    verify(output)
    assert len(combined) == 30 and combined[:20] == old_metrics
    assert digest(previous / 'predictions.csv') == prior_hash
    svg = (output / 'model_comparison.svg').read_text()
    assert 'Formula only (1 features)' in svg
    assert 'Features selected within training folds' in svg and 'Current combined features' in svg
    assert (output / 'model_comparison.png').stat().st_size > 1000
    changed = copy.deepcopy(read(formula / 'metrics.csv'))
    changed[0]['macro_f1'] = '.1'
    with pytest.raises(ValueError, match='metric disagrees'):
        validate_predictions(read(formula / 'predictions.csv'), changed, design, ['fixed_formula'])
    changed_predictions = copy.deepcopy(read(formula / 'predictions.csv'))
    changed_predictions[0]['full_key'] = 'other'
    with pytest.raises(ValueError, match='frozen evaluation keys'):
        validate_predictions(changed_predictions, read(formula / 'metrics.csv'), design, ['fixed_formula'])
    with pytest.raises(FileExistsError):
        fit(export, formula)
