"""Audit matched development evidence before fitting a multi-model screen."""

import argparse
import json
import math
from collections import Counter
from pathlib import Path

import polars as pl

from data_sprint import sha256
from plant_selectivity import compare
from plant_splits import ASSIGNMENT_SCHEMA, freeze_splits
from plant_task_inventory import duration_hours, quantitative
from screening_protocol import DEFAULT_PROTOCOL, PLANT_CONTEXT, load_protocol, validate_protocol


def load_panel_releases(releases):
    """Verify frozen evidence bytes while recording historical generator drift."""
    rows, inputs, code_drift = [], {}, []
    generator = Path(__file__).with_name('plant_evidence_release.py').resolve()
    for release in sorted(map(Path, releases)):
        manifest_path = (release / 'manifest.json').resolve()
        inputs[str(manifest_path)] = sha256(manifest_path)
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        product_name = 'plant_measurements.parquet'
        if manifest.get('schema_version') != 1 or product_name not in manifest['products']:
            raise ValueError('A schema 1 reviewed plant release is required')
        for name, expected in manifest['products'].items():
            path = (release / name).resolve()
            if not path.is_relative_to(release.resolve()):
                raise ValueError('Product path escapes release')
            actual = sha256(path)
            if actual != expected:
                raise ValueError(f'Product hash mismatch: {path}')
            inputs[str(path)] = actual
        for name, expected in manifest['inputs'].items():
            path = Path(name).resolve()
            actual = sha256(path)
            if actual != expected:
                if path != generator:
                    raise ValueError(f'Upstream input hash mismatch: {path}')
                code_drift.append({'release': str(manifest_path), 'path': str(path),
                                   'frozen_sha256': expected, 'current_sha256': actual})
            inputs[str(path)] = actual
        rows.extend(pl.read_parquet(release / product_name).to_dicts())
    return rows, inputs, code_drift


def eligibility(row, plant):
    reasons = []
    roles = [role for role in ('weed', 'crop')
             if row.get('plant_species') == plant[role]['species']
             and row.get('assay_context_id') == plant[role]['context']]
    if not roles:
        reasons.append('outside_species_context')
    for key in PLANT_CONTEXT:
        if row.get(key) != plant[key]:
            reasons.append(f'context_mismatch:{key}')
    if row.get('disposition') != 'accepted' or row.get('evidence_class') not in {
        'measured', 'derived_from_measured',
    }:
        reasons.append('not_accepted_measurement')
    if row.get('identity_status') != 'exact_tested_form' or not row.get('tested_form'):
        reasons.append('unresolved_tested_form')
    if not quantitative(row):
        reasons.append('not_exact_finite_response')
    try:
        dose, hours = float(row['dose']), duration_hours(row)
        if not math.isfinite(dose) or not plant['dose_min'] <= dose <= plant['dose_max']:
            reasons.append('outside_dose_range')
        if hours != plant['duration_h']:
            reasons.append('duration_mismatch')
    except (KeyError, TypeError, ValueError):
        reasons.append('invalid_dose_or_duration')
    return roles[0] if roles else '', reasons


def audit_panel(rows, reviews, protocol):
    validate_protocol(protocol)
    plant = protocol['plant']
    ids = [r['observation_id'] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate observations across panel releases')
    audit, eligible = [], []
    for row in sorted(rows, key=lambda r: r['observation_id']):
        role, reasons = eligibility(row, plant)
        audit.append({**row, 'screening_role': role,
                      'panel_status': 'excluded' if reasons else 'awaiting_matched_pair',
                      'panel_reasons': '|'.join(reasons)})
        if not reasons:
            eligible.append(row)
    relevant = [r for r in reviews if r['weed'] == plant['weed'] and r['crop'] == plant['crop']]
    contrasts = compare(eligible, relevant)
    matched_ids = set()
    for row in contrasts:
        if row['status'] == 'matched_descriptive':
            for role in ('weed', 'crop'):
                matched_ids.update(row[f'{role}_observation_ids'].split('|'))
    # One observation may appear in several explicit reviews, but counts and splits
    # use it once. Study/chemistry bridges across either arm remain protected.
    matched = [r for r in audit if r['observation_id'] in matched_ids]
    for row in audit:
        if row['observation_id'] in matched_ids:
            row['panel_status'] = 'matched_development'
        elif row['panel_status'] == 'awaiting_matched_pair':
            row.update(panel_status='held', panel_reasons='no_comparable_reviewed_pair')
    split = freeze_splits(matched, folds=protocol['support']['folds'])
    assignments = [r for r in split['assignments'] if r['protocol'] == 'joint']
    by_id = {r['observation_id']: r for r in matched}
    support = []
    for part in ('all', 'development', 'outer_test'):
        subset = matched if part == 'all' else [by_id[r['observation_id']] for r in assignments
                                                if r['role'] == part]
        for role in ('weed', 'crop'):
            members = [r for r in subset if r['screening_role'] == role]
            values = [r['normalized_inhibition_percent'] for r in members]
            support.append({
                'partition': part, 'role': role, 'rows': len(members),
                'structures': len({r['full_key'] for r in members}),
                'studies': len({r['source_lineage_id'] for r in members}),
                'low': sum(v <= plant['crop_max_inhibition_pp'] for v in values),
                'intermediate': sum(plant['crop_max_inhibition_pp'] < v <
                                    plant['weed_min_inhibition_pp'] for v in values),
                'high': sum(v >= plant['weed_min_inhibition_pp'] for v in values),
                'missing_replication': sum(not r.get('replicate_count') for r in members),
            })
    groups = Counter()
    for part in ('development', 'outer_test'):
        groups[part] = len({r['holdout_group'] for r in assignments if r['role'] == part})
    reasons = []
    if not matched:
        reasons.append('no_matched_observations')
    if split['status']['joint'] != 'assigned':
        reasons.append('infeasible_joint_study_chemistry_split')
    for part, minimum in [('development', 'minimum_development_groups'),
                          ('outer_test', 'minimum_outer_groups')]:
        if groups[part] < protocol['support'][minimum]:
            reasons.append(f'insufficient_{part}_groups')
    if any(not r['low'] or not r['high'] for r in support if r['partition'] != 'all'):
        reasons.append('insufficient_response_range_by_arm_and_partition')
    summary = {
        'protocol_id': protocol['protocol_id'], 'status': 'development_only',
        'input_observations': len(rows), 'matched_observations': len(matched),
        'matched_contrasts': sum(r['status'] == 'matched_descriptive' for r in contrasts),
        'observation_statuses': dict(Counter(r['panel_status'] for r in audit)),
        'joint_groups': split['group_counts']['joint'], 'partition_groups': dict(groups),
        'model_comparison_support': 'insufficient' if reasons else 'supported_development_only',
        'support_holds': reasons, 'screening_decision': 'held',
        'advancement_holds': ['development_draft_protocol', 'no_untouched_independent_test',
                              'unresolved_hazard_thresholds', 'exact_form_occurrence_unreviewed',
                              'required_hazard_evidence_not_joined'],
        'test_interpretation': 'outer_test memberships are diagnostic only; input studies have '
                               'already been reviewed and are not an untouched final test',
    }
    return audit, contrasts, support, split, summary


def run(releases, reviews, output, protocol_path=DEFAULT_PROTOCOL):
    protocol_path, reviews = Path(protocol_path).resolve(), Path(reviews).resolve()
    # Bind configuration bytes before parsing, then recheck all inputs before completion.
    inputs = {str(p): sha256(p) for p in (protocol_path, reviews)}
    protocol = load_protocol(protocol_path)
    review_spec = json.loads(reviews.read_text(encoding='utf-8'))
    rows, release_inputs, code_drift = load_panel_releases(releases)
    inputs.update(release_inputs)
    for name in ('screening_panel.py', 'screening_protocol.py', 'plant_selectivity.py',
                 'plant_task_inventory.py', 'plant_splits.py', 'evidence_models.py',
                 'data_sprint.py', 'sprint_report.py', 'uv.lock'):
        p = Path(__file__).with_name(name).resolve()
        inputs[str(p)] = sha256(p)
    audit, contrasts, support, split, summary = audit_panel(rows, review_spec, protocol)
    summary['historical_generator_drift'] = code_drift
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    audit_frame = (pl.DataFrame(audit) if audit else
                   pl.DataFrame(schema={'observation_id': pl.String, 'panel_status': pl.String}))
    audit_frame.write_csv(output / 'observation_audit.csv')
    if contrasts:
        pl.from_dicts(contrasts, infer_schema_length=None).write_csv(output / 'contrasts.csv')
    else:
        pl.DataFrame(schema={'comparison_id': pl.String, 'status': pl.String}).write_csv(
            output / 'contrasts.csv')
    pl.DataFrame(support).write_csv(output / 'support.csv')
    pl.DataFrame(split.pop('assignments'), schema=ASSIGNMENT_SCHEMA).write_csv(
        output / 'split_membership.csv')
    (output / 'split_audit.json').write_text(json.dumps(split, indent=2) + '\n', encoding='utf-8')
    (output / 'protocol.json').write_text(json.dumps(protocol, indent=2) + '\n', encoding='utf-8')
    (output / 'support_summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Input changed during panel audit; no completion manifest written')
    manifest = {'schema_version': 1, **summary, 'inputs': inputs,
                'products': {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()}}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', type=Path, action='append', required=True)
    parser.add_argument('--reviews', type=Path, required=True)
    parser.add_argument('--protocol', type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.reviews, args.output, args.protocol), indent=2))
