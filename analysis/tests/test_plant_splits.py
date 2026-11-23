import json
import sys
from pathlib import Path

import polars as pl
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_sprint import sha256
from plant_splits import freeze_splits, run


def cohort():
    return [
        {'observation_id': f'{study}:{chem}:{dose}', 'source_lineage_id': study,
         'full_key': chem, 'connectivity': connectivity, 'scaffold': scaffold,
         'derived_band': band, 'normalized_qualifier': '='}
        for study, chem, connectivity, scaffold in [
            ('paper1', 'key1', 'conn1', 'scaffold1'),
            ('paper2', 'key2', 'conn1', 'scaffold2'),
            ('paper2', 'key3', 'conn3', 'scaffold3'),
            ('paper2', 'key4', 'conn4', 'scaffold2'),
            ('paper3', 'key5', 'conn5', 'scaffold5'),
            ('paper4', 'key6', 'conn6', 'scaffold6'),
        ]
        for dose, band in [(10, 'low'), (20, 'high')]
    ]


def test_frozen_assignments_are_invariant_to_order_and_do_not_use_outcomes_for_selection():
    rows = cohort()
    result = freeze_splits(rows, folds = 3)
    assert freeze_splits(list(reversed(rows)), folds = 3) == result
    changed = [{**row, 'derived_band': 'low'} for row in rows]
    unsupported = freeze_splits(changed, folds = 3)
    assert unsupported['split_sha256'] == result['split_sha256']
    assert unsupported['assignments'] == result['assignments']
    assert all(item['binary_status'] == 'missing_class_support' for item in unsupported['support'])
    assert {row['protocol'] for row in result['assignments']} == {
        'exact_structure', 'scaffold_connectivity', 'study_lineage', 'joint',
    }
    for fold in result['support']:
        if fold['protocol'] != 'study_lineage':
            assert fold['overlap_full_keys'] == 0
        if fold['protocol'] in {'joint', 'scaffold_connectivity'}:
            assert fold['overlap_chemical_groups'] == 0
        if fold['protocol'] in {'joint', 'study_lineage'}:
            assert fold['overlap_study_lineages'] == 0

    joint = [r for r in result['assignments'] if r['protocol'] == 'joint']
    assert len({r['fold'] for r in joint if r['full_key'] in {'key1', 'key2', 'key3', 'key4'}}) == 1
    assert {r['role'] for r in joint} == {'development', 'outer_test'}


def test_joint_infeasibility_is_reported_without_separate_axis_fallback():
    result = freeze_splits(cohort(), folds = 4)
    assert result['status']['joint'] == 'INFEASIBLE_SPLIT'
    assert result['status']['study_lineage'] == 'assigned'
    assert not any(r['protocol'] == 'joint' for r in result['assignments'])


@pytest.mark.parametrize('changes,message', [
    ({'observation_id': 'paper1:key1:20'}, 'Duplicate observation'),
    ({'source_lineage_id': ''}, 'source_lineage_id'),
    ({'scaffold': 'unexpected'}, 'Inconsistent structure grouping'),
])
def test_freeze_rejects_inconsistent_keys(changes, message):
    rows = cohort()
    rows[0] = {**rows[0], **changes}
    with pytest.raises(ValueError, match = message):
        freeze_splits(rows, folds = 3)


def test_workflow_exports_frozen_membership_for_one_species_and_endpoint(tmp_path):
    release = tmp_path / 'release'
    release.mkdir()
    product = release / 'plant_measurements.parquet'
    radish = [{**r, 'plant_species': 'Raphanus sativus', 'endpoint': 'root_length'} for r in cohort()]
    pl.DataFrame([*radish, {**radish[0], 'plant_species': 'Lepidium sativum'}]).write_parquet(product)
    (release / 'manifest.json').write_text(json.dumps({
        'schema_version': 1, 'inputs': {}, 'products': {product.name: sha256(product)},
    }))
    output = tmp_path / 'splits'
    frozen = run(release, output, species = 'Raphanus sativus', endpoint = 'root_length', folds = 3)
    assignments = pl.read_csv(output / 'split_manifest.csv')
    assert frozen['cohort_rows'] == 12
    assert assignments.height == 48
    assert frozen['products']['split_manifest.csv'] == sha256(output / 'split_manifest.csv')
    with pytest.raises(FileExistsError):
        run(release, output, species = 'Raphanus sativus', endpoint = 'root_length', folds = 3)
