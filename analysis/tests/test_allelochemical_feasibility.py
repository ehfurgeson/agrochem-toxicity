import sys
from pathlib import Path

import pytest
from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_feasibility import (
    allowable_errors,
    bound,
    power_curve,
    prevalence_projection,
    qualification_power,
    required_negatives,
)


@pytest.mark.parametrize('errors,n', list(enumerate([59, 93, 124, 153, 181, 208])))
def test_exact_minimum(errors, n):
    assert required_negatives(errors) == n
    assert bound(errors, n - 1) > .05
    assert bound(errors, n) <= .05


def test_empty_all_errors_invalid_counts_and_joint_claim():
    assert bound(0, 0) is None
    assert bound(10, 10) == 1
    assert required_negatives(confidence=.975) == 72
    for counts in [(-1, 2), (3, 2), (1.5, 3), (True, 2)]:
        with pytest.raises(ValueError):
            bound(*counts)


def test_power_matches_exact_binomial_and_sawtooth():
    assert qualification_power(58, .02) == 0
    assert qualification_power(59, .02) == pytest.approx(.98 ** 59)
    for n in (59, 93, 124, 300, 1000):
        k = allowable_errors(n)
        assert qualification_power(n, .02) == binom.cdf(k, n, .02)
    curves = power_curve(1000)
    for r in curves[::37]:
        assert r['allowable_errors'] == allowable_errors(r['negative_predictions'])
        assert r['qualification_probability'] == qualification_power(
            r['negative_predictions'], r['true_for'])


def test_prevalence_dependence_and_zero_coverage():
    assert prevalence_projection(.9, .02, .5)['expected_for'] > .05
    assert prevalence_projection(.1, .02, .5)['expected_for'] < .05
    assert prevalence_projection(.5, 0, 0)['expected_for'] is None
