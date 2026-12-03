"""Join task-specific predictions and observations into a held research review queue.

No cross-task probability product, fitting, threshold selection or qualification
occurs here. The caller supplies a declared context, task contract and review
budget. A future catalog inference runner must supply frozen-model predictions.
"""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

from bundle_access import sha256

PREDICTION_KEY = ('catalog_release', 'full_key', 'task_id', 'context_id', 'model_version', 'role')
ROLES = {'OOF', 'external', 'frozen_model_inference'}


def validate_rows(rows, tasks, *, measured=False):
    seen = set()
    for row in rows:
        task = tasks.get(row.get('task_id'))
        if task is None:
            raise ValueError('Unknown task in long table')
        if (row.get('unit') != task['unit'] or row.get('direction') != task['direction']
                or row.get('context_id') != task['context_id']):
            raise ValueError('Wrong unit, direction or context in task join')
        if task['direction'] not in {'higher', 'lower'}:
            raise ValueError('Task direction must be higher or lower')
        key = (tuple(row.get(k) for k in PREDICTION_KEY) if not measured else
               (row.get('catalog_release'), row.get('full_key'), row.get('observation_id')))
        if not all(key) or key in seen:
            raise ValueError('Missing or duplicate long-table key')
        seen.add(key)
        if measured:
            if row.get('evidence_class') != 'measured' or not row.get('source_locator'):
                raise ValueError('Measured evidence requires an observation and source locator')
            if row.get('relation') not in {'=', '<', '<=', '>', '>='}:
                raise ValueError('Measured evidence requires its native relation')
        elif row.get('role') not in ROLES:
            raise ValueError('Invalid prediction role; model output cannot be observed evidence')
        value = row.get('estimate')
        if value in {None, ''}:
            if not row.get('unavailable_reason'):
                raise ValueError('Missing estimate requires an unavailable reason')
            continue
        value = float(value)
        if not math.isfinite(value):
            raise ValueError('Estimate must be finite')
        if task.get('probability') and not 0 <= value <= 1:
            raise ValueError('Membership probability outside [0, 1]')
        lower, upper = row.get('lower'), row.get('upper')
        if lower not in {None, ''} or upper not in {None, ''}:
            if (lower in {None, ''} or upper in {None, ''}
                    or not math.isfinite(float(lower)) or not math.isfinite(float(upper))
                    or not float(lower) <= value <= float(upper)):
                raise ValueError('Invalid uncertainty interval')
        elif not measured and not row.get('uncertainty_unavailable_reason'):
            raise ValueError('Prediction requires uncertainty or its unavailable reason')


def audit_holdout(training, held_out):
    """Audit all lanes together; different task names cannot conceal shared lineage."""
    axes = ('full_key', 'chemical_group', 'source_lineage_id')
    if not training or not held_out or any(
        not r.get(axis) for r in [*training, *held_out] for axis in axes
    ):
        raise ValueError('Shared holdout registry requires full memberships on all protected axes')
    overlaps = {axis: sorted({r[axis] for r in training} & {r[axis] for r in held_out})
                for axis in axes}
    if any(overlaps.values()):
        raise ValueError(f'Cross-task training/test overlap: {overlaps}')
    return overlaps


def review(identity_rows, predictions, observations, policy):
    tasks = policy['tasks']
    if type(policy['budget']) is not int or policy['budget'] < 1 or not tasks:
        raise ValueError('Declare tasks and a positive integer review budget before screening')
    validate_rows(predictions, tasks)
    validate_rows(observations, tasks, measured=True)
    predictions = sorted(predictions, key=lambda r: tuple(r[k] for k in PREDICTION_KEY))
    observations = sorted(observations, key=lambda r: (r['catalog_release'], r['full_key'], r['observation_id']))
    identities = {}
    for row in identity_rows:
        key = row['catalog_release'], row['native_catalog_id']
        if not all(key) or key in identities:
            raise ValueError('Missing or duplicate native catalog ID')
        if row['identity_status'] == 'valid' and not row.get('full_key'):
            raise ValueError('Valid identity requires a full structure key')
        identities[key] = row
    forms = {(r['catalog_release'], r['full_key']) for r in identities.values()
             if r['identity_status'] == 'valid'}
    if any((r['catalog_release'], r['full_key']) not in forms for r in [*predictions, *observations]):
        raise ValueError('Prediction/evidence has no valid native catalog identity')
    by_prediction, by_observation = defaultdict(list), defaultdict(list)
    for row in predictions:
        by_prediction[row['catalog_release'], row['full_key']].append(row)
    for row in observations:
        by_observation[row['catalog_release'], row['full_key']].append(row)
    cards = []
    for catalog, key in sorted(forms):
        predicted = by_prediction[catalog, key]
        observed = by_observation[catalog, key]
        axes, reasons, vector, applicability = {}, [], {}, []
        for task_id, task in tasks.items():
            matches = [r for r in predicted if r['task_id'] == task_id]
            if len(matches) > 1:
                raise ValueError('Select exactly one model version/role per task before card pivot')
            measurements = [r for r in observed if r['task_id'] == task_id]
            prediction = matches[0] if matches else None
            axes[task_id] = {'prediction': prediction, 'observations': measurements,
                             'status': 'unknown' if prediction is None and not measurements else 'linked'}
            accepted = [r for r in measurements if r.get('disposition') == 'accepted'
                        and r['relation'] == '=' and r.get('estimate') not in {None, ''}]
            threshold = task.get('adverse_below' if task['direction'] == 'higher' else 'adverse_above')
            def adverse(row, threshold=threshold, task=task):
                if threshold is None or row.get('disposition') != 'accepted' or row.get('estimate') in {None, ''}:
                    return False
                value = float(row['estimate'])
                if task['direction'] == 'higher':
                    return ((row['relation'] == '=' and value < threshold)
                            or (row['relation'] in {'<', '<='} and value < threshold)
                            or (row['relation'] == '<' and value == threshold))
                return ((row['relation'] == '=' and value > threshold)
                        or (row['relation'] in {'>', '>='} and value > threshold)
                        or (row['relation'] == '>' and value == threshold))
            if any(adverse(r) for r in measurements):
                reasons.append('known_adverse_measurement:' + task_id)
            # Never aggregate away observed conflicts; such axes need evidence review.
            if len({float(r['estimate']) for r in accepted}) > 1:
                reasons.append('conflicting_measurements:' + task_id)
            if accepted:
                values = {float(r['estimate']) for r in accepted}
                value = next(iter(values)) if len(values) == 1 else None
                applicability.append(task_id + ':observed')
            elif prediction and prediction.get('estimate') not in {None, ''}:
                value = float(prediction['estimate'])
                applicable = prediction.get('applicability_status') == 'in_domain'
                applicability.append(task_id + ':' + prediction.get('applicability_status', 'unknown'))
                if not applicable:
                    reasons.append('applicability_unresolved:' + task_id)
                if prediction.get('abstention_reason') or prediction.get('training_overlap') not in {False, 'false'}:
                    reasons.append('abstention_or_training_overlap:' + task_id)
            else:
                value = None
                reasons.append('missing_axis:' + task_id)
            if value is not None:
                vector[task_id] = value if task['direction'] == 'higher' else -value
        cards.append({'catalog_release': catalog, 'full_key': key,
                      'native_catalog_ids': sorted(r['native_catalog_id'] for r in identities.values()
                                                  if (r['catalog_release'], r.get('full_key')) == (catalog, key)
                                                  and r['identity_status'] == 'valid'),
                      'axes': axes, 'favorable_vector': vector,
                      'coverage_stratum': sorted(vector), 'applicability_stratum': sorted(applicability),
                      'hold_reasons': sorted(set(reasons)), 'qualification_status': 'NOT_EVALUATED',
                      'state': 'held', 'question': policy['scientific_question']})
    # Iterated Pareto fronts within identical coverage and applicability strata.
    strata = defaultdict(list)
    for card in cards:
        strata[tuple(card['coverage_stratum']), tuple(card['applicability_stratum'])].append(card)
    for members in strata.values():
        remaining, front = list(members), 0
        while remaining:
            non_dominated = [a for a in remaining if not any(
                all(b['favorable_vector'][axis] >= value for axis, value in a['favorable_vector'].items())
                and any(b['favorable_vector'][axis] > value for axis, value in a['favorable_vector'].items())
                for b in remaining if b is not a)]
            for card in non_dominated:
                card['pareto_front'] = front
            remaining = [r for r in remaining if r not in non_dominated]
            front += 1
    eligible = sorted((r for r in cards if not r['hold_reasons']),
                      key=lambda r: (r['pareto_front'], r['full_key'], r['catalog_release']))
    for card in eligible[:policy['budget']]:
        card['state'] = 'selected_for_evidence_review'
    return {'cards': cards, 'identity_audit': [identities[k] for k in sorted(identities)],
            'counts': {'native_rows': len(identities),
                       'valid_native_rows': sum(r['identity_status'] == 'valid' for r in identities.values()),
                       'valid_exact_forms': len(forms), 'cards': len(cards),
                       'complete_in_domain_profiles': len(eligible),
                       'selected_for_evidence_review': min(len(eligible), policy['budget']),
                       'held': len(cards) - min(len(eligible), policy['budget']),
                       'qualified': 0},
            'limits': 'Exploratory point-estimate Pareto fronts within coverage/domain strata; '
                      'exact-key tie-break, no probability multiplication or independent qualification.'}


def read_csv(path):
    with Path(path).open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def run(identities, predictions, observations, policy, output):
    paths = list(map(Path, (identities, predictions, observations, policy)))
    inputs = {str(p.resolve()): sha256(p) for p in [*paths, Path(__file__)]}
    result = review(*[read_csv(p) for p in paths[:3]], json.loads(paths[3].read_text()))
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Input changed during card export')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output / 'candidate_cards.json').write_text(json.dumps(result, indent=2) + '\n')
    manifest = {'schema_version': 1, 'inputs': inputs, 'counts': result['counts'],
                'products': {'candidate_cards.json': sha256(output / 'candidate_cards.json')}}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('identities', 'predictions', 'observations', 'policy', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.identities, args.predictions, args.observations, args.policy, args.output), indent=2))
