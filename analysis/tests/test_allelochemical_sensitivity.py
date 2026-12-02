import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_sensitivity import policy_cohort


def test_policy_sensitivity_never_silently_flips_removed_positives_to_negatives():
    rows = [{'full_key': 'p2', 'supported_evidence_tiers': ['P2', 'N2'],
             'model_2_target': 1, 'model_2_permissive_target': 1},
            {'full_key': 'p3', 'supported_evidence_tiers': ['P3', 'N2'],
             'model_2_target': 0, 'model_2_permissive_target': 1},
            {'full_key': 'low', 'supported_evidence_tiers': ['N3'],
             'model_2_target': 0, 'model_2_permissive_target': 0}]
    assert {r['full_key'] for r in policy_cohort(rows, 'model_2', 'P1_only')} == {'p3', 'low'}
    permissive = policy_cohort(rows, 'model_2', 'P1_P2_P3')
    assert next(r for r in permissive if r['full_key'] == 'p3')['model_2_target'] == 1
    assert rows[1]['model_2_target'] == 0
    assert [r['full_key'] for r in policy_cohort(rows, 'model_2', 'N3_only')] == ['p2', 'low']
