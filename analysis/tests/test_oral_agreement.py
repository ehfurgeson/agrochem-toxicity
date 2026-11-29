import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_sprint import sha256, write_csv
from oral_agreement import PROFILES, align_predictions, budget_review, evaluate, run
from screening_protocol import DEFAULT_PROTOCOL
from sprint_report import verify_bundle


def predictions():
    cases = [('a', 100, 5000, 5000), ('b', 100, 100, 4000), ('c', 5000, 5000, 5000),
             ('d', 5000, 3400, 3400), ('e', 100, 1080, 1080), ('f', 2000, 2000, 2000)]
    return [{'full_key': key, 'fold': str(i % 5), 'chemical_group': f'group{i}',
             'profile': profile, 'observed_log10_mg_kg': math.log10(actual),
             'predicted_log10_mg_kg': math.log10(forest if profile == PROFILES[0] else morgan),
             'nearest_training_morgan_tanimoto': .4}
            for i, (key, actual, forest, morgan) in enumerate(cases) for profile in PROFILES]


def test_strict_agreement_retains_missed_hazards_and_coverage_denominators():
    cases, metrics, review, _, summary = evaluate(predictions(), 12)
    strict = metrics[-1]
    assert strict['scored_n'] == 5
    assert strict['coverage'] == 5 / 6
    assert strict['low_ld50_recall_all_cases'] == 1 / 3
    assert strict['low_ld50_recall_scored_cases'] == 1 / 2
    assert strict['low_ld50_unscored'] == 1
    assert strict['low_ld50_in_high_bin'] == 1
    assert summary['either_model_low_flag_recall'] == 2 / 3
    assert summary['nominations'] == 0
    by_key = {r['full_key']: r for r in cases}
    assert by_key['d']['both_models_high_ld50'] is False
    assert by_key['e']['forest_bin'] == 0
    assert review[-1]['selected_n'] == 2
    assert review[-1]['unused_budget'] == 10
    assert review[-1]['observed_low_ld50_n'] == 1


def test_ranking_never_uses_observed_outcomes_and_has_deterministic_score_ties():
    rows = predictions()
    original = evaluate(rows, 1)[3]
    altered = [{**r, 'observed_log10_mg_kg': 5} for r in reversed(rows)]
    changed = evaluate(altered, 1)[3]
    assert [(r['policy'], r['full_key']) for r in original] == [
        (r['policy'], r['full_key']) for r in changed]
    assert {r['full_key'] for r in original} == {'a'}


@pytest.mark.parametrize('damage', ['missing', 'duplicate', 'target', 'fold', 'nonfinite', 'group'])
def test_incomplete_or_misaligned_predictions_fail(damage):
    rows = predictions()
    if damage == 'missing':
        rows.pop()
    elif damage == 'duplicate':
        rows.append(rows[0])
    elif damage == 'target':
        rows[0]['observed_log10_mg_kg'] = 8
    elif damage == 'fold':
        rows[0]['fold'] = '2'
    elif damage == 'nonfinite':
        rows[0]['predicted_log10_mg_kg'] = 'nan'
    elif damage == 'group':
        for row in rows[2:4]:
            row['chemical_group'] = 'group0'
    with pytest.raises(ValueError):
        align_predictions(rows)


def test_no_high_bin_pool_leaves_zero_selection_without_relaxing_threshold():
    rows = [{**r, 'predicted_log10_mg_kg': math.log10(3400)} for r in predictions()]
    cases, _, review, selected, summary = evaluate(rows, 12)
    assert selected == []
    assert all(r['unused_budget'] == 12 and r['observed_high_bin_precision'] is None for r in review)
    assert summary['either_model_low_flag_precision'] is None
    with pytest.raises(ValueError):
        budget_review(cases, True)


def test_workflow_verifies_products_budget_and_original_case_count(tmp_path):
    models = tmp_path / 'models'
    models.mkdir()
    path = models / 'predictions.csv'
    rows = predictions()
    write_csv(path, rows, list(rows[0]))
    manifest = {'status': 'exploratory_chemical_holdout_only', 'cohort_n': 6,
                'inputs': {}, 'products': {path.name: sha256(path)}}
    (models / 'manifest.json').write_text(json.dumps(manifest))
    output = tmp_path / 'output'
    result = run(models, output, DEFAULT_PROTOCOL)
    assert result['summary']['review_budget'] == 12
    assert verify_bundle(output)['status'] == 'oral_only_exploratory'
    with pytest.raises(FileExistsError):
        run(models, output, DEFAULT_PROTOCOL)
    manifest['cohort_n'] = 7
    (models / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='cohort size'):
        run(models, tmp_path / 'bad-output', DEFAULT_PROTOCOL)
