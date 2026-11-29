"""Export held research cards with separate plant and endpoint-specific evidence."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from data_sprint import read_csv, sha256
from screening_oral_evidence import load_ice_records
from screening_protocol import load_protocol
from sprint_report import verify_bundle

LEDGER_FIELDS = ('publication', 'snapshot_sha256', 'locator', 'full_key', 'organism',
                 'endpoint', 'hours', 'statistic', 'value', 'unit', 'basis',
                 'evidence', 'disposition', 'notes')


def build_cards(contrasts, observations, hazards, protocol, *, oral_records=()):
    by_key, names, sources = defaultdict(list), defaultdict(set), defaultdict(list)
    for row in observations:
        names[row['full_key']].add(row.get('native_substance') or row['full_key'])
        sources[row['full_key']].append({k: row.get(k, '') for k in (
            'observation_id', 'source_lineage_id', 'primary_citation', 'primary_locator',
            'primary_sha256', 'identity_locator', 'origin_status')})
    for row in contrasts:
        if row['status'] == 'matched_descriptive':
            by_key[row['full_key']].append(row)
    cards = []
    plant = protocol['plant']
    for key, pairs in sorted(by_key.items()):
        tags = set()
        for pair in pairs:
            weed, crop = (float(pair[f'{r}_mean_inhibition_pp']) for r in ('weed', 'crop'))
            if crop > plant['crop_max_inhibition_pp']:
                tags.add('crop_injury_comparator')
            if weed < plant['weed_min_inhibition_pp']:
                tags.add('weak_weed_response_comparator')
            if weed >= plant['weed_min_inhibition_pp'] and crop <= plant['crop_max_inhibition_pp']:
                tags.add('plant_effect_followup')
        linked = [r for r in hazards if r['full_key'] == key]
        oral_linked = [r for r in oral_records if r['full_key'] == key]
        axes = []
        for endpoint in protocol['required_hazards']:
            # This ledger adapter identifies the 48-hour aquatic endpoint only.
            # It does not equate EC10, chronic outcomes, LC50 or another taxon.
            records = [r for r in linked if endpoint['endpoint_id'] ==
                       'daphnia_48h_immobilization_ec50' and r['organism'] == 'Daphnia magna'
                       and r['endpoint'] == 'immobilization' and r['hours'] in ('48', '48.0')
                       and r['statistic'] == 'EC50' and r['unit'] == 'mg/L']
            if endpoint['endpoint_id'] == 'rat_acute_oral_ld50':
                records = oral_linked
            axes.append({**endpoint, 'status': 'review_required' if records else 'unknown',
                         'records': records, 'model_estimates': [],
                         'qualified_model_families': 0,
                         'agreement_status': 'not_evaluated'})
        cards.append({
            'full_key': key, 'compound_names': sorted(names[key]),
            'queue': 'held', 'review_roles': sorted(tags), 'plant_contrasts': pairs,
            'plant_provenance': sorted(sources[key], key=lambda r: r['observation_id']),
            'hazard_axes': axes, 'all_linked_hazard_records': [*linked, *oral_linked],
            'hazard_linkage_limit': 'Exact-key ledger links only; tested form and primary '
                                    'snapshot bytes must be rechecked before endpoint admission. '
                                    'Preserve each reported basis, study and disposition.',
            'occurrence': {'status': 'unknown', 'primary_exact_form_sources': []},
            'model_agreement': {'status': 'not_evaluated', 'qualified_families': 0},
            'required_followup': [
                'independent matched weed/crop studies with new joint chemistry groups',
                'replicated dose series with weak, intermediate and strong responses',
                'primary-source natural occurrence for exact tested form',
                'review measured rat oral evidence and source overlap',
                'verify aquatic form, exposure basis and primary source bytes',
                'define exposure-specific hazard thresholds on development evidence',
            ],
        })
    return cards


def run(panel, hazard_ledgers, output, *, oral_release=None):
    panel = Path(panel).resolve()
    frozen = verify_bundle(panel)
    if frozen.get('status') != 'development_only' or frozen.get('screening_decision') != 'held':
        raise ValueError('A held development panel is required')
    inputs = dict(frozen['inputs'])
    paths = [panel / 'manifest.json', *[panel / p for p in frozen['products']],
             *map(Path, hazard_ledgers)]
    paths.extend(Path(__file__).with_name(p) for p in (
        'screening_cards.py', 'screening_protocol.py', 'screening_oral_evidence.py',
        'evidence_release.py', 'collect_evidence_sources.py', 'data_sprint.py', 'sprint_report.py',
        'uv.lock'))
    inputs.update({str(p.resolve()): sha256(p) for p in paths})
    hazards = []
    for path in sorted(map(Path, hazard_ledgers)):
        for line, row in enumerate(read_csv(path), 2):
            if not all(row.get(k) for k in LEDGER_FIELDS):
                raise ValueError(f'Incomplete reviewed hazard ledger: {path}:{line}')
            hazards.append({**row, 'ledger': str(path.resolve()), 'ledger_line': line})
    contrasts = read_csv(panel / 'contrasts.csv')
    oral_records = []
    if oral_release is not None:
        keys = {r['full_key'] for r in contrasts if r['status'] == 'matched_descriptive'}
        oral_records, oral_inputs = load_ice_records(oral_release, keys)
        inputs.update(oral_inputs)
    cards = build_cards(contrasts,
                        [r for r in read_csv(panel / 'observation_audit.csv')
                         if r['panel_status'] == 'matched_development'],
                        hazards, load_protocol(panel / 'protocol.json'), oral_records=oral_records)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    product = output / 'candidate_cards.json'
    product.write_text(json.dumps(cards, indent=2) + '\n', encoding='utf-8')
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Card input changed; no completion manifest written')
    summary = {'status': 'held_research_queue', 'cards': len(cards), 'nominations': 0,
               'prediction_only_hypotheses': 0, 'inputs': inputs,
               'products': {product.name: sha256(product)},
               'limits': 'No ranking, model fit, calibrated agreement, occurrence adoption or '
                         'hazard threshold decision. Hazard ledgers are linked review evidence; '
                         'aquatic primary snapshots are not reopened. Optional ICE links verify provider '
                         'source cells, not original studies.'}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    return {k: summary[k] for k in ('status', 'cards', 'nominations', 'prediction_only_hypotheses')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panel', type=Path, required=True)
    parser.add_argument('--hazard-ledger', type=Path, action='append', default=[])
    parser.add_argument('--oral-release', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.panel, args.hazard_ledger, args.output,
                         oral_release=args.oral_release), indent=2))
