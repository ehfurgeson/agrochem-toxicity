"""Diagnose oral model agreement at a fixed review budget without advancing candidates."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr

from accepted_uncertainty import confusion_scores
from data_sprint import read_csv, sha256, write_csv
from evidence_release import ld50_bin
from screening_protocol import DEFAULT_PROTOCOL, load_protocol
from sprint_report import verify_bundle

PROFILES = ('stored_descriptor_forest', 'morgan_ridge_alpha10')
LOW = math.log10(1080)
HIGH = math.log10(3400)


def align_predictions(rows):
    indexed = {name: {} for name in PROFILES}
    for row in rows:
        name = row['profile']
        if name not in indexed:
            continue
        key = row['full_key']
        if not key or key in indexed[name]:
            raise ValueError('Every oral profile must predict each exact key once')
        numeric = ('observed_log10_mg_kg', 'predicted_log10_mg_kg',
                   'nearest_training_morgan_tanimoto')
        if any(not math.isfinite(float(row[field])) for field in numeric):
            raise ValueError('Finite common-case predictions and applicability values are required')
        if not 0 <= float(row['nearest_training_morgan_tanimoto']) <= 1:
            raise ValueError('Invalid fingerprint similarity')
        indexed[name][key] = row
    keys = sorted(indexed[PROFILES[0]])
    if not keys or set(keys) != set(indexed[PROFILES[1]]):
        raise ValueError('Oral profiles must cover the same nonempty exact-key cohort')
    aligned, group_folds = [], {}
    for key in keys:
        left, right = (indexed[name][key] for name in PROFILES)
        if (float(left['observed_log10_mg_kg']) != float(right['observed_log10_mg_kg'])
                or any(left[field] != right[field] for field in ('fold', 'chemical_group'))):
            raise ValueError('Paired oral outcomes or held-out memberships differ')
        group, fold = left['chemical_group'], int(left['fold'])
        if not group or not 0 <= fold < 5 or group_folds.setdefault(group, fold) != fold:
            raise ValueError('Missing chemical group or chemical-group leakage across folds')
        f, m = (float(r['predicted_log10_mg_kg']) for r in (left, right))
        actual = float(left['observed_log10_mg_kg'])
        fclass, mclass = ld50_bin(f), ld50_bin(m)
        aligned.append({
            'full_key': key, 'fold': fold, 'chemical_group': group,
            'observed_log10_mg_kg': actual, 'observed_bin': ld50_bin(actual),
            'forest_log10_mg_kg': f, 'morgan_log10_mg_kg': m,
            'forest_bin': fclass, 'morgan_bin': mclass,
            'strict_agreement_bin': fclass if fclass == mclass else None,
            'either_model_low_ld50_flag': f <= LOW or m <= LOW,
            'both_models_high_ld50': f > HIGH and m > HIGH,
            'nearest_training_morgan_tanimoto': float(right['nearest_training_morgan_tanimoto']),
            'applicability_status': 'unqualified_no_domain_gate',
        })
    return aligned


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def classify_summary(cases, field):
    scored = [r for r in cases if r[field] is not None]
    confusion = np.zeros((3, 3))
    for row in scored:
        confusion[row['observed_bin'], row[field]] += 1
    low_n = sum(r['observed_bin'] == 0 for r in cases)
    return {
        'policy': field, 'cohort_n': len(cases), 'scored_n': len(scored),
        'coverage': ratio(len(scored), len(cases)),
        'macro_f1_scored': confusion_scores(confusion)['macro_f1'] if scored else None,
        'low_ld50_recall_all_cases': ratio(confusion[0, 0], low_n),
        'low_ld50_recall_scored_cases': ratio(confusion[0, 0], confusion[0].sum()),
        'low_ld50_unscored': sum(r['observed_bin'] == 0 and r[field] is None for r in cases),
        'high_bin_precision_scored': ratio(confusion[2, 2], confusion[:, 2].sum()),
        'low_ld50_in_high_bin': int(confusion[0, 2]),
        'confusion_scored': json.dumps(confusion.astype(int).tolist()),
    }


def budget_review(cases, budget):
    if type(budget) is not int or budget < 1:
        raise ValueError('Use a positive integer review budget')
    policies = {
        'forest': (lambda r: r['forest_bin'] == 2, lambda r: r['forest_log10_mg_kg']),
        'morgan': (lambda r: r['morgan_bin'] == 2, lambda r: r['morgan_log10_mg_kg']),
        'strict_agreement': (lambda r: r['both_models_high_ld50'],
                             lambda r: min(r['forest_log10_mg_kg'], r['morgan_log10_mg_kg'])),
    }
    summaries, selected = [], []
    for name, (eligible, score) in policies.items():
        # Rankings never consult observed responses. Exact key resolves score ties.
        pool = sorted((r for r in cases if eligible(r)), key=lambda r: (-score(r), r['full_key']))
        queue = pool[:budget]
        low = sum(r['observed_bin'] == 0 for r in queue)
        summaries.append({
            'policy': name, 'review_budget': budget, 'eligible_pool_n': len(pool),
            'selected_n': len(queue), 'unused_budget': budget - len(queue),
            'observed_high_bin_n': sum(r['observed_bin'] == 2 for r in queue),
            'observed_high_bin_precision': ratio(sum(r['observed_bin'] == 2 for r in queue), len(queue)),
            'observed_low_ld50_n': low,
            'selected_chemical_groups': len({r['chemical_group'] for r in queue}),
            'pool_observed_low_ld50_n': sum(r['observed_bin'] == 0 for r in pool),
        })
        selected.extend({'policy': name, 'rank': rank, 'ranking_score': score(row),
                         **row, 'queue_status': 'diagnostic_only_no_candidate_advancement'}
                        for rank, row in enumerate(queue, 1))
    return summaries, selected


def evaluate(rows, budget):
    cases = align_predictions(rows)
    classifications = [classify_summary(cases, field)
                       for field in ('forest_bin', 'morgan_bin', 'strict_agreement_bin')]
    review, selected = budget_review(cases, budget)
    y = np.array([r['observed_log10_mg_kg'] for r in cases])
    f = np.array([r['forest_log10_mg_kg'] for r in cases])
    m = np.array([r['morgan_log10_mg_kg'] for r in cases])
    flag = [r for r in cases if r['either_model_low_ld50_flag']]
    actual_low = sum(r['observed_bin'] == 0 for r in cases)
    # Correlations are descriptive dependence diagnostics; no independence p-values.
    def correlation(function, left, right):
        if len(left) < 2 or len(set(left)) < 2 or len(set(right)) < 2:
            return None
        return float(function(left, right).statistic)
    summary = {
        'status': 'oral_only_exploratory', 'cohort_n': len(cases), 'review_budget': budget,
        'chemical_groups': len({r['chemical_group'] for r in cases}),
        'prediction_pearson': correlation(pearsonr, f, m),
        'signed_error_pearson': correlation(pearsonr, f - y, m - y),
        'absolute_error_spearman': correlation(spearmanr, abs(f - y), abs(m - y)),
        'either_model_low_flag_n': len(flag),
        'either_model_low_flag_recall': ratio(sum(r['observed_bin'] == 0 for r in flag), actual_low),
        'either_model_low_flag_precision': ratio(sum(r['observed_bin'] == 0 for r in flag), len(flag)),
        'strict_disagreement_n': sum(r['strict_agreement_bin'] is None for r in cases),
        'nominations': 0,
    }
    return cases, classifications, review, selected, summary


def run(models, output, protocol_path=DEFAULT_PROTOCOL):
    models, protocol_path = Path(models).resolve(), Path(protocol_path).resolve()
    manifest = verify_bundle(models)
    if manifest.get('status') != 'exploratory_chemical_holdout_only':
        raise ValueError('A fixed oral fingerprint comparison bundle is required')
    paths = [models / 'manifest.json', models / 'predictions.csv', protocol_path]
    paths.extend(Path(__file__).with_name(name) for name in (
        'oral_agreement.py', 'accepted_uncertainty.py', 'evidence_release.py',
        'data_sprint.py', 'screening_protocol.py', 'sprint_report.py', 'uv.lock'))
    inputs = {str(p.resolve()): sha256(p) for p in paths}
    protocol = load_protocol(protocol_path)
    results = evaluate(read_csv(models / 'predictions.csv'), protocol['review_budget'])
    if results[-1]['cohort_n'] != manifest.get('cohort_n'):
        raise ValueError('Agreement cases do not match the frozen model cohort size')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for name, records in zip(('cases', 'classification', 'budget_review', 'selected_review'),
                             results[:4], strict=True):
        if records:
            write_csv(output / f'{name}.csv', records, list(records[0]))
        else:
            # A zero-sized high-bin pool is valid and must leave an inspectable table.
            write_csv(output / f'{name}.csv', [], ['policy', 'full_key', 'queue_status'])
    summary = results[-1]
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Agreement inputs changed; no completion manifest written')
    completed = {
        **summary, 'inputs': inputs,
        'policy': 'Historical LD50 bins: low <=1080; high >3400 mg/kg. Fixed protocol review '
                  'budget. Rank single high-bin predictions descending; strict rule ranks '
                  'the smaller prediction among dual high-bin cases. No tuning or refitting.',
        'limits': 'Previously evaluated chemical folds with shared training labels, not an '
                  'independent study test or two independent hazard votes. No calibrated '
                  'applicability gate, plant response, occurrence or other required hazards. '
                  'Scored-only F1 must be read with coverage and all-case hazard recall. '
                  'Budget counts are descriptive and lack an independent uncertainty estimate. '
                  'Disagreements remain review cases; no evidence-first comparison is possible '
                  'without the matched plant and independently reviewed endpoint evidence.',
        'products': {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()},
    }
    (output / 'manifest.json').write_text(json.dumps(completed, indent=2) + '\n', encoding='utf-8')
    return {'summary': summary, 'classification': results[1], 'budget_review': results[2]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--protocol', type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.models, args.output, args.protocol), indent=2))
