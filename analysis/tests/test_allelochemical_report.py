import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_release import dump, release, table, verify_products
from allelochemical_report import run
from data_sprint import read_csv


def bundle(path, files):
    with release(path, []) as dest:
        for name, value in files.items():
            if name.endswith('.csv'):
                table(dest / name, value)
            else:
                dump(dest / name, value)
    return path


def test_blocker_report_retains_undefined_metrics_and_input_integrity(tmp_path):
    tasks = {task: {'positives': 2, 'negatives': 0, 'joint_groups': 1,
                    'verified_lineages': 0, 'untouched_qualification_groups': 0}
             for task in ('model_1', 'model_2')}
    inventory = bundle(tmp_path / 'inventory', {'inventory.json': {
        'tasks': tasks, 'supported_tiers': {'P1': 2, 'P3': 5, 'N2': 200}}})
    labels = bundle(tmp_path / 'labels', {'label_summary.json': {
        'policy_id': 'AGROTOX-ALLELOCHEMICAL-CLASSIFICATION-v1',
        'evidence_rows': 4258, 'exact_structures': 763}})
    feasibility = bundle(tmp_path / 'feasibility', {'feasibility.json': {
        'initial_planning_negative_predictions': 234,
        'error_count_minima': {'0': 59, '1': 93},
        'feasibility': [{'task': task, 'assumed_coverage': .3,
                         'qualification_group_deficit': 780} for task in tasks]},
        'qualification_power.csv': [{'negative_predictions': 59, 'true_for': .02,
                                     'qualification_probability': .98 ** 59}]})
    splits = bundle(tmp_path / 'splits', {'split_support.json': {
        task: {'status': 'INSUFFICIENT_GROUP_SUPPORT', 'class_group_deficits': {'0': 5, '1': 4}}
        for task in tasks}})
    acquisition = bundle(tmp_path / 'acquisition', {'acquisition.json': {
        'batch_compounds': 20, 'retrieval': {'publications_screened': 13, 'fulltexts_retrieved': 8}}})
    output = tmp_path / 'report'
    result = run(inventory, labels, feasibility, splits, acquisition, output)
    assert result['qualification'] == 'NOT_RUN'
    verify_products(output)
    summary = read_csv(output / 'final_summary.csv')
    assert len(summary) == 2
    assert all(r['observed_for'] == r['false_omissions'] == '' for r in summary)
    statuses = read_csv(output / 'figure_status.csv')
    assert len(statuses) == 12
    assert sum(r['status'] == 'GENERATED' for r in statuses) == 3
    assert all('<svg' in p.read_text() for p in (output / 'figures').glob('*.svg'))
    text = (output / 'report.md').read_text()
    assert '| Metric | Model 1 | Model 2 |\n|---|---|---|' in text
    assert json.loads((output / 'qualification_status.json').read_text())['attempts_consumed'] == 0
    (inventory / 'inventory.json').write_text('{}')
    with pytest.raises(ValueError, match='hash mismatch'):
        run(inventory, labels, feasibility, splits, acquisition, tmp_path / 'tampered')
