"""Development selective rules; search bounds never establish qualification."""

import math

from allelochemical_feasibility import bound, prevalence_projection

THRESHOLDS = (0., .025, .05, .1, .15, .2, .3, .4, .5)
DOMAINS = (0., .3, .5, .7)


def decision(probability, similarity, threshold, domain, positive_threshold=.8):
    if not 0 <= threshold < positive_threshold <= 1 or not 0 <= domain <= 1:
        raise ValueError('Invalid decision thresholds')
    if probability is None or similarity is None:
        return 'abstain_review'
    if not all(math.isfinite(v) and 0 <= v <= 1 for v in (probability, similarity)):
        raise ValueError('Scores and similarity must be probabilities')
    if similarity < domain:
        return 'abstain_review'
    if probability <= threshold:
        return 'screen_negative'
    return 'prioritize_positive' if probability >= positive_threshold else 'abstain_review'


def evaluate(rows, threshold, domain, score='probability', decisions=None):
    rows = list(rows)
    outcomes = decisions if decisions is not None else [
        decision(r.get(score), r.get('similarity'), threshold, domain) for r in rows]
    if len(outcomes) != len(rows) or set(outcomes) - {
            'screen_negative', 'abstain_review', 'prioritize_positive'}:
        raise ValueError('Invalid decision vector')
    negatives = [r for r, result in zip(rows, outcomes, strict=True) if result == 'screen_negative']
    n = len(negatives)
    unknown = sum(r.get('actual') is None for r in rows)
    unknown_negatives = sum(r.get('actual') is None for r in negatives)
    fn = sum(r.get('actual') == 1 for r in negatives)
    positives = sum(r.get('actual') == 1 for r in rows)
    actual_negatives = sum(r.get('actual') == 0 for r in rows)
    for95 = bound(fn, n) if n and not unknown_negatives else None
    fnr = fn / positives if positives and not unknown else None
    return {'threshold': threshold, 'domain': domain, 'cases': len(rows),
            'predicted_negatives': n, 'false_omissions': fn,
            'unresolved_reference_cases': unknown, 'unresolved_negative_cases': unknown_negatives,
            'observed_for': fn / n if n and not unknown_negatives else None,
            'upper_for_95_descriptive': for95,
            'worst_case_upper_for_95': bound(fn + unknown_negatives, n),
            'coverage': n / len(rows) if rows else None,
            'all_case_fnr': fnr, 'allelochemical_retention': 1 - fnr if fnr is not None else None,
            'negative_class_retention': sum(r.get('actual') == 0 for r in negatives) /
                                        actual_negatives if actual_negatives and not unknown else None,
            'abstention_rate': outcomes.count('abstain_review') / len(rows) if rows else None,
            'qualification_status': 'NOT_RUN',
            'bound_interpretation': 'pointwise development diagnostic; independence unverified; not post-selection assurance'}


def select(rows, score='probability'):
    """Deterministically maximize coverage; report empirical fallback explicitly."""
    rows = list(rows)
    candidates = [evaluate(rows, threshold, domain, score) for threshold in THRESHOLDS for domain in DOMAINS]
    eligible = [r for r in candidates if r['upper_for_95_descriptive'] is not None
                and r['upper_for_95_descriptive'] <= .05 and not r['unresolved_reference_cases']]
    status = 'DESCRIPTIVE_BOUND_MET' if eligible else 'EXPLORATORY_EMPIRICAL_ONLY'
    if not eligible:
        eligible = [r for r in candidates if r['observed_for'] is not None and
                    r['observed_for'] <= .05 and not r['unresolved_reference_cases']]
    if not eligible:
        return None, candidates
    chosen = min(eligible, key=lambda r: (-r['coverage'], r['upper_for_95_descriptive'],
                 r['all_case_fnr'], -r['negative_class_retention'], r['threshold'], r['domain']))
    return {**chosen, 'selection_status': status}, candidates


def prevalence_sensitivity(rule_result):
    r, s = rule_result['all_case_fnr'], rule_result['negative_class_retention']
    return [prevalence_projection(pi, r, s) for pi in (.01, .05, .1, .2, .3, .5, .7, .9)] if (
        r is not None and s is not None) else []
