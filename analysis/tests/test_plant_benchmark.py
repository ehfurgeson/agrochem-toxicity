import json
import sys
from pathlib import Path

import polars as pl
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_sprint import sha256
from evidence_release import structure
from plant_benchmark import benchmark, run
from plant_context import CONTEXT_V2, select_context
from plant_splits import freeze_splits
from plant_splits import run as split_run


def panel():
    shapes = ['c1ccccc1', 'c1ccncc1', 'C1CC1', 'C1CCC1', 'C1CCCC1', 'C1CCCCC1',
              'C1CCCCCC1', 'c1ccoc1']
    return [
        {**structure(smiles), 'canonical_structure': smiles,
         'observation_id': f'plant-{i}:{dose}', 'source_lineage_id': str(i),
         'plant_species': 'Raphanus sativus', 'endpoint': 'root_length',
         'tissue': 'root', 'control_basis': 'vehicle matched', 'vehicle': 'water',
         'dose_basis': 'molar', 'dose_unit': 'uM', 'dose': str(dose), 'duration': '120',
         'duration_unit': 'h', 'normalized_inhibition_percent': float(dose + i),
         'normalized_qualifier': '=', 'derived_band': 'low' if dose == 10 else 'intermediate'}
        for i, smiles in enumerate(shapes)
        for dose in (10, 30)
    ]


def test_frozen_benchmark_compares_identical_outer_rows_and_ignores_outer_labels_for_selection(tmp_path):
    rows = panel()
    release = tmp_path / 'release'
    release.mkdir()
    product = release / 'plant_measurements.parquet'
    pl.DataFrame(rows).write_parquet(product)
    (release / 'manifest.json').write_text(json.dumps({
        'schema_version': 1, 'inputs': {}, 'products': {product.name: sha256(product)},
    }))
    splits, output = tmp_path / 'splits', tmp_path / 'benchmark'
    split_run(release, splits, species = 'Raphanus sativus', endpoint = 'root_length', folds = 2)
    measured = run(release, splits, output, 'joint')
    predictions = pl.read_csv(output / 'outer_predictions.csv')
    assert measured['status'] == 'EXPLORATORY_ONLY'
    chosen = measured['selected_on_development']
    assert set(measured['outer_test_mae']) == {'median', 'dose_only_ridge', chosen}
    assert predictions.height == 8
    assert predictions['nearest_development_tanimoto'].is_between(0, 1).all()
    assert measured['paired_difference_vs_baseline']['median']['holdout_clusters'] == 4
    assert measured['products']['outer_predictions.csv'] == sha256(output / 'outer_predictions.csv')

    test_ids = set(predictions['observation_id'])
    changed = [{**r, 'normalized_inhibition_percent': -200} if r['observation_id'] in test_ids else r for r in rows]
    changed_result = benchmark(changed, freeze_splits(rows, folds = 2)['assignments'], 'joint')
    assert changed_result['development_inner_mae'] == measured['development_inner_mae']
    assert changed_result['selected_on_development'] == chosen
    assert changed_result['outer_test_mae'] != measured['outer_test_mae']


def test_benchmark_holds_mixed_contexts_and_infeasible_splits():
    rows = panel()
    membership = freeze_splits(rows, folds = 2)['assignments']
    rows[0]['vehicle'] = 'solvent'
    assert benchmark(rows, membership, 'joint')['status'] == 'UNRESOLVED_ASSAY_CONTEXT'
    assert benchmark(rows, [], 'joint')['status'] == 'INFEASIBLE_SPLIT'


def test_version_two_uses_the_same_full_context_for_splits_and_benchmark(tmp_path):
    rows = [{**r, 'cultivar': 'fixture cultivar', 'medium': 'filter paper',
             'response_basis': 'percent_inhibition', 'native_unit': '%',
             'review_decision': 'accept', 'disposition': 'accepted'} for r in panel()]
    context = {f: rows[0][f] for f in CONTEXT_V2}
    other = [dict(rows[0], observation_id='different-' + field, **{field: 'different'})
             for field in ('cultivar', 'medium', 'vehicle', 'duration', 'dose_unit', 'response_basis')]
    assert select_context([*rows, *other], context) == rows
    release, splits = tmp_path / 'release', tmp_path / 'splits'
    release.mkdir()
    product = release / 'plant_measurements.parquet'
    pl.DataFrame([*rows, *other]).write_parquet(product)
    (release / 'manifest.json').write_text(json.dumps({'schema_version': 1, 'inputs': {},
                                                      'products': {product.name: sha256(product)}}))
    frozen = split_run(release, splits, species=context['plant_species'], endpoint=context['endpoint'],
                       folds=2, context=context)
    assert frozen['cohort_rows'] == len(rows)
    result = run(release, splits, tmp_path / 'benchmark', 'joint')
    assert result['status'] == 'EXPLORATORY_ONLY'
    assert result['context'] == context
    rows[0]['review_decision'] = ''
    with pytest.raises(ValueError, match='explicitly accepted'):
        benchmark(rows, freeze_splits(rows, folds=2)['assignments'], 'joint', context=context)
