"""Trace NPASS LD50 provenance and test conservative source-linked augmentation."""

import argparse
import json
from collections import Counter, defaultdict
from math import log10
from pathlib import Path
from statistics import median

import numpy as np

from accepted_uncertainty import paired_intervals
from data_sprint import read_csv, sha256
from evidence_models import classification_metrics, merged_groups, toxicity_forest
from evidence_release import FEATURES, ld50_bin, number, structure, write_csv
from sprint_report import compressed_rows, verify_bundle

UNIT_SCALE = {'mg/kg': 1, 'mg.kg-1': 1, 'g/Kg': 1000}


def source_links(npass, epa, measured):
    related, exact = defaultdict(list), defaultdict(set)
    for row in epa:
        key = row['full_inchikey']
        if not key or key in measured:
            continue
        dose = float(row['value'])
        related[key, dose, row['qualifier']].append(row)
        if row['status'] == 'endpoint_eligible_exact':
            exact[key].add(dose)
    leads, matches = [], []
    for row in npass:
        if row['endpoint'] != 'LD50' or row['test_species'] != 'Rattus norvegicus':
            continue
        key = row['full_inchikey']
        if not key or key in measured:
            continue
        scale, dose = UNIT_SCALE.get(row['unit']), number(row['value'])
        if scale is None or dose is None or dose <= 0 or row['qualifier'] not in {'=', '>', '>=', '<', '<='}:
            continue
        dose *= scale
        hit = related.get((key, dose, row['qualifier']), [])
        leads.append({**row, 'normalized_mg_kg': dose, 'epa_matches': len(hit)})
        matches.extend({
            'full_key': key, 'dose_mg_kg': dose, 'qualifier': row['qualifier'],
            'npass_record': row['source_record_id'], 'npass_citation': row['citation'],
            'epa_record': e['source_record_id'], 'epa_name': e['source_chemical_name'],
            'epa_table': e['source_table'], 'epa_status': e['status'], 'epa_study': e['source_study_id'],
            'epa_reference': e['citation'], 'epa_url': e['source_url'],
            'epa_tested_form_field': e['tested_form'],
        } for e in hit)
    return leads, matches, exact


def build_labels(matches, exact, identities, reviews):
    by_key = defaultdict(set)
    for row in matches:
        if row['epa_status'] == 'endpoint_eligible_exact' and row['npass_citation'] == 'Database:ToxVal':
            by_key[row['full_key']].add(row['dose_mg_kg'])
    pending = set(by_key)
    smiles = {}
    for row in identities:
        key = row['full_inchikey']
        if key in pending and row['identity_status'] == 'valid':
            smiles.setdefault(key, row['original_structure'])
    labels, decisions = [], []
    for key, doses in sorted(by_key.items()):
        source = reviews.get(key)
        identity = structure(smiles.get(key))
        bins = {ld50_bin(log10(dose)) for dose in exact[key]}
        point = median(doses)
        disposition = 'epa_linked_sensitivity'
        if identity.get('full_key') != key or identity['identity_status'] != 'valid':
            disposition = 'identity_hold'
        elif source and source['decision'] == 'hold':
            disposition = 'manual_source_hold'
        elif len(bins) != 1:
            disposition = 'epa_points_cross_bin'
        elif source and source['decision'] == 'endpoint_confirmed':
            point = float(source['dose_mg_kg'])
            if point not in doses:
                raise ValueError(f'Reviewed endpoint does not match source records: {key}')
            disposition = 'endpoint_confirmed'
        decisions.append({'full_key': key, 'matched_exact_doses': ';'.join(map(str, sorted(doses))),
                          'epa_exact_bins': ';'.join(map(str, sorted(bins))), 'disposition': disposition})
        if disposition in {'endpoint_confirmed', 'epa_linked_sensitivity'}:
            labels.append({**identity, 'ld50_bin': ld50_bin(log10(point)),
                           'dose_mg_kg': point, 'disposition': disposition})
    return labels, decisions


def evaluate(measured, folds, additions):
    rows = [*measured, *additions]
    x = np.array([[float(row[f]) for f in FEATURES] for row in rows])
    y = np.array([int(row['ld50_bin']) for row in rows])
    n = len(measured)
    keys = [row['full_key'] for row in rows]
    if len(set(keys)) != len(keys) or set(keys[:n]) != folds.keys() or not np.isfinite(x).all():
        raise ValueError('Duplicate structures, missing split membership or invalid features')
    assignment = np.array([int(folds[key]['fold']) for key in keys[:n]])
    baseline_groups = np.array([folds[key]['group'] for key in keys[:n]])
    joint_groups = merged_groups(rows)
    verified = np.array([r.get('disposition') == 'endpoint_confirmed' for r in rows])
    names = ('structure', 'source_checked_additions', 'all_source_linked_additions')
    held = {name: np.full((n, 3), np.nan) for name in names}
    training = []
    for fold in sorted(set(assignment)):
        test = np.flatnonzero(assignment == fold)
        baseline = np.flatnonzero(assignment != fold)
        if set(baseline_groups[test]) & set(baseline_groups[baseline]):
            raise ValueError('Original split contains group leakage')
        allowed = (np.arange(len(rows)) >= n) & ~np.isin(joint_groups, joint_groups[test])
        for name, extra in zip(names, ([], np.flatnonzero(allowed & verified), np.flatnonzero(allowed)),
                               strict=True):
            train = np.concatenate((baseline, np.asarray(extra, dtype=int)))
            model = toxicity_forest().fit(x[train], y[train])
            held[name][test] = model.predict_proba(x[test])
            training.append({'fold': int(fold), 'profile': name, 'train_measured': len(baseline),
                             'train_additions': len(extra), 'test_measured': len(test)})
        print(f'NPASS fold {fold}: {int(allowed.sum())} eligible additions', flush=True)
    if any(not np.isfinite(prob).all() for prob in held.values()):
        raise ValueError('Incomplete paired predictions')
    preds = {name: prob.argmax(axis=1) for name, prob in held.items()}
    metrics = [{'profile': name, 'structures': n,
                **classification_metrics(y[:n], preds[name], held[name])} for name in names]
    intervals = [{'profile': name, **row} for name in names[1:] for row in paired_intervals(
        y[:n], preds['structure'], preds[name], baseline_groups, 'classification')]
    predictions = [{'full_key': key, 'fold': int(assignment[i]), 'profile': name,
                    'observed': int(y[i]), 'predicted': int(preds[name][i]),
                    **{f'probability_{c}': float(held[name][i, c]) for c in (0, 1, 2)}}
                   for i, key in enumerate(keys[:n]) for name in names]
    return {'metrics.csv': metrics, 'paired_intervals.csv': intervals,
            'held_out_predictions.csv': predictions, 'training_support.csv': training}


def run(release, models, npass, toxval, review, output):
    release, models, npass, review, output = map(Path, (release, models, npass, review, output))
    toxval = list(map(Path, toxval))
    for bundle in (release, npass, *toxval):
        verify_bundle(bundle)
    metadata = json.loads((models / 'manifest.json').read_text())
    split_path = models / 'splits.csv'
    if (metadata['release_manifest_sha256'] != sha256(release / 'manifest.json')
            or metadata['outputs']['splits.csv'] != sha256(split_path)):
        raise ValueError('Model splits do not match release')
    folds = {row['full_key']: row for row in read_csv(split_path)
             if row['pathway'] == 'A' and row['role'] == 'test'}
    measured = read_csv(release / 'A_compounds.csv')
    leads, matches, exact = source_links(
        compressed_rows(npass / 'npass_toxicity_all.csv.gz'),
        (row for folder in toxval for row in compressed_rows(folder / 'toxval_candidate_rat_oral.csv.gz')),
        {r['full_key'] for r in measured})
    reviews = {row['full_key']: row for row in read_csv(review)}
    additions, decisions = build_labels(matches, exact, compressed_rows(npass / 'npass_identity.csv.gz'), reviews)
    results = evaluate(measured, folds, additions)
    products = {**results, 'npass_leads.csv': leads, 'epa_links.csv': matches,
                'label_decisions.csv': decisions, 'candidate_labels.csv': additions}
    output.mkdir(parents=True, exist_ok=False)
    for name, rows in products.items():
        write_csv(output / name, rows)
    inputs = [review, split_path, *(p / 'manifest.json' for p in (release, models, npass, *toxval))]
    summary = {'inputs': {str(p): sha256(p) for p in inputs},
               'products': {name: sha256(output / name) for name in products},
               'decisions': dict(Counter(row['disposition'] for row in decisions)),
               'lead_records': len(leads), 'lead_structures': len({r['full_inchikey'] for r in leads}),
               'linked_records': len({r['npass_record'] for r in matches}),
               'linked_structures': len({r['full_key'] for r in matches})}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2) + '\n')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('release', 'models', 'npass', 'review', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--toxval', type=Path, action='append', required=True)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
