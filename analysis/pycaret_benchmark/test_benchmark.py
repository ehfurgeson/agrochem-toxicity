"""Offline integration checks in the isolated PyCaret environment."""

import copy
import json

import numpy as np
import pytest
from run_benchmark import (
    MODEL_NAMES,
    choose_feature,
    digest,
    dump,
    feature_stage,
    load_export,
    model_stage,
    verify,
)


def export_fixture(path, flip_test=False):
    path.mkdir()
    rng = np.random.default_rng(72)
    y = np.array([(i // 2) % 2 for i in range(48)])
    x = np.column_stack([y * 4 - 2 + rng.normal(0, .1, len(y)), rng.normal(size=len(y))])
    train, test = list(range(36)), list(range(36, 48))
    if flip_test:
        y[test] = 1 - y[test]
    inner = []
    for fold in range(3):
        valid = [i for i in train if (i // 2) % 3 == fold]
        inner.append({'train': [i for i in train if i not in valid], 'validation': valid})
    design = {'columns': ['signal', 'noise'],
              'feature_sets': {'signal': ['signal'], 'noise': ['noise'],
                               'combined': ['signal', 'noise']},
              'rows': [{'full_key': f'fixture-{i}', 'global_group': f'group-{i//2}',
                        'model_1_target': int(value)} for i, value in enumerate(y)],
              'partitions': [{'fold': 0, 'train': train, 'test': test,
                              'abstention_keys': [], 'inner': inner}]}
    np.savez_compressed(path / 'features.npz', x=x, y=y)
    dump(path / 'design.json', design)
    seal(path)
    return design


def seal(path):
    dump(path / 'manifest.json', {'products': {p.name: digest(p) for p in path.iterdir()
                                              if p.name != 'manifest.json'}})


def test_pycaret_feature_selection_ignores_outer_outcomes_and_models_fit(tmp_path):
    original, changed = tmp_path / 'original', tmp_path / 'changed'
    export_fixture(original)
    export_fixture(changed, flip_test=True)
    a, b = tmp_path / 'features-a', tmp_path / 'features-b'
    result_a = feature_stage(original, a)
    result_b = feature_stage(changed, b)
    assert json.loads((a / 'selected_features.json').read_text()) == json.loads(
        (b / 'selected_features.json').read_text())
    assert (a / 'inner_scores.csv').read_text() == (b / 'inner_scores.csv').read_text()
    assert result_a[0]['macro_f1'] == 1 and result_b[0]['macro_f1'] == 0
    model_results = tmp_path / 'models'
    rows = model_stage(original, a, model_results)
    assert len(rows) == 2 * len(MODEL_NAMES)
    assert {r['model'] for r in rows} == set(MODEL_NAMES)
    assert {r['scored'] for r in rows} == {12}
    verify(model_results)
    assert json.loads((model_results / 'design.json').read_text())['model_2_changed'] is False
    with pytest.raises(FileExistsError):
        feature_stage(original, a)


@pytest.mark.parametrize('where', ['outer', 'inner', 'duplicate', 'hash'])
def test_source_hash_and_group_leakage_guards(tmp_path, where):
    original = tmp_path / 'original'
    design = export_fixture(original)
    if where == 'hash':
        (original / 'design.json').write_text('tampered input')
        with pytest.raises(ValueError, match='hash mismatch'):
            load_export(original)
        return
    changed = copy.deepcopy(design)
    if where == 'outer':
        changed['rows'][36]['global_group'] = changed['rows'][0]['global_group']
    elif where == 'inner':
        changed['rows'][2]['global_group'] = changed['rows'][0]['global_group']
    else:
        changed['partitions'][0]['inner'][0]['train'].append(2)
    dump(original / 'design.json', changed)
    seal(original)
    with pytest.raises(ValueError, match='leakage|membership'):
        load_export(original)


def test_feature_ties_follow_prespecified_metric_order():
    scores = {'a': {'macro_f1': .8, 'auroc': .9}, 'b': {'macro_f1': .8, 'auroc': .95}}
    assert choose_feature(scores, ['a', 'b']) == 'b'
    scores['a']['auroc'] = .95
    assert choose_feature(scores, ['a', 'b']) == 'a'


def test_interpretation_keeps_identity_and_oob_scope(tmp_path):
    from interpret_benchmark import run
    original = tmp_path / 'original'
    design = export_fixture(original)
    design['feature_sets']['formula'] = ['signal', 'noise']
    dump(original / 'design.json', design)
    seal(original)
    output = tmp_path / 'interpret'
    summary = run(original, output)
    verify(output)
    assert summary['minimum_oob_votes'] > 0
    assert summary['formula_forest_oob_metrics']['scored'] == 48
    assert 'not significance' in summary['limits']
    assert 'no model promotion' in summary['scope']
