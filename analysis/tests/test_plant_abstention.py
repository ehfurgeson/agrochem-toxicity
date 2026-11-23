import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plant_abstention import Policy, evaluate, run, upper_for_bound
from sprint_report import verify_bundle

POLICY = Policy('radish/root/120h', 0.15, 0.8, 'development')


def case(index, actual = 0, probability = 0.15, **changes):
    return {'id': str(index), 'context': POLICY.context, 'actual': actual,
            'probability': probability, 'applicable': True,
            'chemical_group': f'chemical-{index}', 'source_lineage_id': f'paper-{index}', **changes}


@pytest.mark.parametrize('n,limit,passes', [(58, .05, False), (59, .05, True),
                                           (298, .01, False), (299, .01, True)])
def test_zero_miss_bound_at_support_thresholds(n, limit, passes):
    assert (upper_for_bound(0, n) < limit) is passes
    result = evaluate(POLICY, [case(i) for i in range(n)], test_split = 'held-out',
                      independence_attested = True)
    assert result['target_met'] is (n >= 59)
    assert all(r['decision'] == ('high_confidence_inactive' if n >= 59 else 'uncertain')
               for r in result['decisions'])


def test_false_omission_and_false_negative_rates_have_distinct_denominators():
    rows = [case(1, actual = 1), case(2), case(3, actual = 1, probability = .8),
            case(4, actual = 1, probability = .5), case(5, actual = 0, probability = .7)]
    result = evaluate(POLICY, rows, test_split = 'held-out', independence_attested = True)
    assert result['false_omission_rate'] == .5
    assert result['false_negative_rate'] == pytest.approx(1 / 3)
    assert result['missed_actives'] == 1
    assert result['predicted_inactive_n'] == 2
    assert result['decisions'][2]['decision'] == 'likely_active'
    assert result['decisions'][3]['decision'] == 'uncertain'


@pytest.mark.parametrize('issue,expected', [
    ('correlation', 'correlated_cases'), ('missing', 'unresolved_reference'),
    ('unattested', 'independence_unverified'), ('no-inactive', 'no_predicted_inactive'),
])
def test_unsupported_validation_withholds_inactivity(issue, expected):
    rows = [case(i) for i in range(60)]
    if issue == 'correlation':
        rows[0]['source_lineage_id'] = rows[1]['source_lineage_id']
    elif issue == 'missing':
        rows[0]['actual'] = None
    elif issue == 'no-inactive':
        for row in rows:
            row['probability'] = .5
    result = evaluate(POLICY, rows, test_split = 'held-out',
                      independence_attested = issue != 'unattested')
    assert result['validation_status'] == expected
    assert result['upper_for_95'] is None
    assert all(r['decision'] == 'uncertain' for r in result['decisions'])
    if issue == 'correlation':
        assert result['cluster_sensitivity']['study']['predicted_inactive_groups'] == 59


def test_policy_protects_split_and_marks_unscored_rows_uncertain():
    rows = [case(1, probability = None), case(2, context = 'wrong assay'),
            case(3, applicable = False)]
    with pytest.raises(ValueError, match = 'distinct test split'):
        evaluate(POLICY, rows, test_split = 'development', independence_attested = True)
    report = evaluate(POLICY, rows, test_split = 'held-out', independence_attested = True)
    assert report['predicted_inactive_n'] == 0
    assert report['abstention_rate'] == 1.
    assert {r['reason'] for r in report['decisions']} == {
        'missing_probability', 'outside_assay_context', 'outside_applicability',
    }


def test_report_manifest_pins_frozen_policy_and_test_predictions(tmp_path):
    policy, predictions, output = (tmp_path / name for name in ('policy.json', 'test.json', 'evaluation'))
    policy.write_text(json.dumps(asdict(POLICY)), encoding = 'utf-8')
    predictions.write_text(json.dumps({'test_split': 'separate-test', 'cases': [case(1)]}), encoding = 'utf-8')
    result = run(policy, predictions, output)
    assert result['validation_status'] == 'independence_unverified'
    assert verify_bundle(output) == result
    with pytest.raises(FileExistsError):
        run(policy, predictions, output)
