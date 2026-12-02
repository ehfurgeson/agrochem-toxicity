"""Exact FOR bounds and power planning, independent of any model performance."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import beta, binom

from allelochemical_release import dump, release, table
from plant_abstention import upper_for_bound


def bound(errors, negatives, confidence=.95):
    # Reuse the repository's validated individual one-sided bound.
    result = upper_for_bound(errors, negatives)
    if not 0 < confidence < 1:
        raise ValueError('Confidence must be strictly between zero and one')
    if confidence == .95 or result is None or errors == negatives:
        return result
    return float(beta.ppf(confidence, errors + 1, negatives - errors))


def required_negatives(errors=0, target=.05, confidence=.95):
    if type(errors) is not int or errors < 0 or not 0 < target < 1:
        raise ValueError('Invalid planning parameters')
    low, high = errors, max(1, errors + 1)
    while bound(errors, high, confidence) > target:
        high *= 2
    while high - low > 1:
        middle = (low + high) // 2
        if bound(errors, middle, confidence) <= target:
            high = middle
        else:
            low = middle
    return high


def allowable_errors(n, target=.05, confidence=.95):
    if type(n) is not int or n < 0 or not 0 < target < 1 or not 0 < confidence < 1:
        raise ValueError('Invalid sample size, target or confidence')
    if not n or bound(0, n, confidence) > target:
        return -1
    low, high = 0, n
    while high - low > 1:
        middle = (low + high) // 2
        if bound(middle, n, confidence) <= target:
            low = middle
        else:
            high = middle
    return low


def qualification_power(n, true_for, target=.05, confidence=.95):
    if not 0 <= true_for <= 1:
        raise ValueError('Invalid true FOR')
    maximum = allowable_errors(n, target, confidence)
    return float(binom.cdf(maximum, n, true_for)) if maximum >= 0 else 0.


def power_curve(max_n=10000, target=.05, confidence=.95):
    """Vectorized exact inversion; power is sawtoothed, not monotone in n."""
    if type(max_n) is not int or max_n < 1000:
        raise ValueError('Plan at least 1000 independent negative predictions')
    sizes = np.arange(1, max_n + 1)
    k = binom.ppf(1 - confidence, sizes, target).astype(int)
    # The quantile is the first CDF >= alpha; equality is allowed.
    k -= binom.cdf(k, sizes, target) > (1 - confidence)
    return [{'negative_predictions': int(n), 'allowable_errors': int(errors),
             'true_for': rate, 'qualification_probability': float(power)}
            for rate in (.005, .01, .02, .03, .04)
            for n, errors, power in zip(sizes, k, binom.cdf(k, sizes, rate), strict=True)]


def prevalence_projection(prevalence, false_negative_rate, true_negative_rate):
    if any(not 0 <= p <= 1 for p in (prevalence, false_negative_rate, true_negative_rate)):
        raise ValueError('Rates must be within [0, 1]')
    false_omissions = prevalence * false_negative_rate
    coverage = false_omissions + (1 - prevalence) * true_negative_rate
    return {'prevalence': prevalence, 'expected_for': false_omissions / coverage if coverage else None,
            'negative_screening_coverage': coverage, 'false_omissions_per_1000': 1000 * false_omissions}


def run(inventory, output, max_n=10000):
    inventory = Path(inventory)
    counts = json.loads(inventory.read_text())
    curves = power_curve(max_n)
    minima = []
    for rate in (.005, .01, .02, .03, .04):
        for power in (.8, .9):
            supported = [r['negative_predictions'] for r in curves
                         if r['true_for'] == rate and r['qualification_probability'] >= power]
            minima.append({'true_for': rate, 'desired_power': power,
                           'minimum_negative_predictions': min(supported, default=None),
                           'search_limit': max_n})
    planning = next(r['minimum_negative_predictions'] for r in minima
                    if r['true_for'] == .02 and r['desired_power'] == .8)
    feasibility = []
    for task, cohort in counts['tasks'].items():
        available = cohort['untouched_qualification_groups']
        for coverage in (.1, .2, .3, .4, .5, .7, .9):
            evaluation = math.ceil(planning / coverage) if planning else None
            feasibility.append({
                'task': task, 'assumed_true_for': .02, 'desired_power': .8,
                'assumed_coverage': coverage, 'available_joint_groups': cohort['joint_groups'],
                'available_untouched_qualification_groups': available,
                'development_class_group_deficits': {str(c): max(
                    0, 5 - cohort['class_bearing_groups'][str(c)]) for c in (0, 1)},
                'threshold_selection_best_case_negative_requirement': required_negatives(),
                'qualification_best_case_negative_requirement': required_negatives(),
                'qualification_power_negative_requirement': planning,
                'evaluation_groups_required_at_assumed_coverage': evaluation,
                'qualification_group_deficit': max(0, evaluation - available) if evaluation else None,
                'best_case_possible': available >= required_negatives(),
                'power_based_possible': available >= evaluation if evaluation else False,
                'status': 'INSUFFICIENT_QUALIFICATION_POWER',
                'limits': 'Planning assumptions only; excludes additional losses from unresolved labels, '
                          'missing features and out-of-domain cases. Separate development and threshold '
                          'groups are also required; group counts alone do not establish independence.',
            })
    with release(output, [inventory]) as dest:
        table(dest / 'qualification_power.csv', curves)
        table(dest / 'power_sample_sizes.csv', minima)
        table(dest / 'feasibility.csv', feasibility)
        summary = {'error_count_minima': {str(k): required_negatives(k) for k in range(6)},
                   'simultaneous_two_task_zero_error_minimum': required_negatives(confidence=.975),
                   'initial_planning_negative_predictions': planning,
                   'initial_planning_true_for': .02, 'initial_planning_power': .8,
                   'confidence': .95, 'for_target': .05,
                   'sampling_assumption': 'independent, equally weighted group representatives; '
                                          'binomial superpopulation interpretation',
                   'feasibility': feasibility}
        dump(dest / 'feasibility.json', summary)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--max-n', type=int, default=10000)
    args = parser.parse_args()
    print(json.dumps(run(args.inventory, args.output, args.max_n), indent=2))
