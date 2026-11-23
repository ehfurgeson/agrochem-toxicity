"""Evaluate a frozen assay inactivity rule on independently verified cases."""

import argparse
import hashlib
import json
import math
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from scipy.stats import beta

from data_sprint import sha256


@dataclass(frozen = True)
class Policy:
    context: str
    inactive_max: float
    active_min: float
    development_split: str
    for_target: float = .05

    def __post_init__(self):
        if (not self.context or not self.development_split
                or not 0 <= self.inactive_max < self.active_min <= 1
                or not 0 < self.for_target <= .05):
            raise ValueError('Invalid split, assay context, thresholds, or FOR target')

    def proposal(self, row):
        if row['context'] != self.context:
            return 'uncertain', 'outside_assay_context'
        if row.get('applicable') is not True:
            return 'uncertain', 'outside_applicability'
        score = row['probability']
        if score is None:
            return 'uncertain', 'missing_probability'
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError('Probability must be finite and within [0, 1]')
        if score <= self.inactive_max:
            return 'proposed_inactive', 'inactive_threshold'
        if score >= self.active_min:
            return 'likely_active', 'active_threshold'
        return 'uncertain', 'between_thresholds'


def upper_for_bound(missed, predicted_inactive):
    """Exact one-sided 95% Clopper-Pearson upper bound for independent cases."""
    if type(missed) is not int or type(predicted_inactive) is not int or not 0 <= missed <= predicted_inactive:
        raise ValueError('Invalid omission counts')
    if not predicted_inactive:
        return None
    if missed == predicted_inactive:
        return 1.
    return float(beta.ppf(.95, missed + 1, predicted_inactive - missed))


def _cluster_sensitivity(rows, field):
    labels = defaultdict(list)
    for row in rows:
        labels[row[field]].append(row['actual'])
    known = [values for values in labels.values() if None not in values]
    return {'predicted_inactive_groups': len(labels),
            'known_groups': len(known),
            'groups_with_missed_actives': sum(1 in values for values in known)}


def evaluate(policy, rows, *, test_split, independence_attested = False):
    """Report the proposed rule's errors and gate strong inactivity decisions."""
    if not test_split or test_split == policy.development_split:
        raise ValueError('Validation needs a distinct test split')
    rows = list(rows)
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate validation case')
    cohort, inactive, decisions = [], [], []
    for row in rows:
        if row['actual'] not in {0, 1, None}:
            raise ValueError('Actual must be an independently reviewed binary label or null')
        decision, reason = policy.proposal(row)
        decisions.append({'id': row['id'], 'proposal': decision, 'decision': decision, 'reason': reason})
        if row['context'] == policy.context:
            cohort.append(row)
        if decision == 'proposed_inactive':
            inactive.append(row)

    n = len(inactive)
    missed = sum(row['actual'] == 1 for row in inactive)
    unknown_inactive = sum(row['actual'] is None for row in inactive)
    actual_actives = sum(row['actual'] == 1 for row in cohort)
    axes = {'chemical': 'chemical_group', 'study': 'source_lineage_id'}
    groups = {axis: [r.get(field) for r in cohort] for axis, field in axes.items()}
    if not n:
        status = 'no_predicted_inactive'
    elif any(row['actual'] is None for row in cohort):
        status = 'unresolved_reference'
    elif independence_attested is not True or any(not all(keys) for keys in groups.values()):
        status = 'independence_unverified'
    elif any(len(set(keys)) != len(keys) for keys in groups.values()):
        status = 'correlated_cases'
    else:
        status = 'evaluated'
    bound = upper_for_bound(missed, n) if status == 'evaluated' else None
    target_met = bound is not None and bound < policy.for_target
    if status == 'evaluated' and not target_met:
        status = 'for_bound_not_below_target'
    for item in decisions:
        if item['proposal'] == 'proposed_inactive':
            item['decision'] = 'high_confidence_inactive' if target_met else 'uncertain'
            item['reason'] = 'validated_inactivity' if target_met else status

    policy_sha = hashlib.sha256(json.dumps(asdict(policy), sort_keys = True).encode()).hexdigest()
    cluster = {axis: _cluster_sensitivity(inactive, field)
               if all(r.get(field) for r in inactive) else None for axis, field in axes.items()}
    unresolved = sum(row['actual'] is None for row in cohort)
    return {
        'test_split': test_split, 'policy_sha256': policy_sha, 'validation_status': status,
        'target_met': target_met, 'for_target': policy.for_target, 'upper_for_95': bound,
        'test_rows': len(rows), 'assay_context_rows': len(cohort), 'predicted_inactive_n': n,
        'missed_actives': missed, 'unknown_predicted_inactive': unknown_inactive,
        'actual_actives': actual_actives, 'unknown_actual': unresolved,
        'false_omission_rate': missed / n if n and not unknown_inactive else None,
        'false_negative_rate': missed / actual_actives if actual_actives and not unresolved else None,
        'proposed_inactive_coverage': n / len(cohort) if cohort else None,
        'abstention_rate': (sum(r['decision'] == 'uncertain' for r in decisions) / len(rows)) if rows else None,
        'cluster_sensitivity': cluster, 'decisions': decisions,
    }


def run(policy_path, predictions_path, output, *, independence_attested = False):
    policy_path, predictions_path, output = (Path(path).resolve()
                                             for path in (policy_path, predictions_path, output))
    policy_bytes = policy_path.read_bytes()
    prediction_bytes = predictions_path.read_bytes()
    policy = Policy(**json.loads(policy_bytes))
    predictions = json.loads(prediction_bytes)
    report = evaluate(policy, predictions['cases'], test_split = predictions['test_split'],
                      independence_attested = independence_attested)
    output.mkdir(parents = True, exist_ok = False)
    product = output / 'validation_report.json'
    product.write_text(json.dumps(report, indent = 2) + '\n', encoding = 'utf-8')
    manifest = {
        'schema_version': 1, 'independence_attested': independence_attested,
        'policy_sha256': report['policy_sha256'], 'test_split': report['test_split'],
        'validation_status': report['validation_status'],
        'inputs': {
            str(policy_path): hashlib.sha256(policy_bytes).hexdigest(),
            str(predictions_path): hashlib.sha256(prediction_bytes).hexdigest(),
            str(Path(__file__).resolve()): sha256(__file__),
        },
        'products': {product.name: sha256(product)},
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent = 2) + '\n', encoding = 'utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('policy', 'predictions', 'output'):
        parser.add_argument(name, type = Path)
    parser.add_argument('--independence-attested', action = 'store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.policy, args.predictions, args.output,
                         independence_attested = args.independence_attested), indent = 2))
