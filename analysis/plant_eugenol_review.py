"""Reconstruct eugenol native paper-plate cells without assuming growth timing.

Germination ratios use the published panel comparator as an explicit experimental
assumption. Growth means remain held: 7DAG does not establish exposure duration.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal
from io import StringIO
from pathlib import Path
from xml.etree import ElementTree as ET

from evidence_release import structure
from plant_evidence_release import verify_sources

DOI = '10.3390/plants11233384'
PAPER = 'PMC9738586.1'
CELLS = 'eugenol-cell-transcription-v1'
IDENTITY = 'pubchem-eugenol'
SUPPLEMENT = PAPER + '-supplement'
SUPPLEMENT_SHA256 = 'bf7cf5d51cdcdb3a0a115089352fcf1685c770b92adb246f1b440289a4515947'
PANELS = {
    'Rice': ('Oryza sativa', ['0', '0.08', '0.16', '0.32', '0.64']),
    'Swollen finger grass': ('Chloris barbata', ['0', '0.02', '0.04', '0.08']),
    'False daisy': ('Eclipta prostrata', ['0', '0.04', '0.08', '0.16', '0.32']),
    'Barnyard grass': ('Echinochloa crus-galli', ['0', '0.08', '0.16', '0.32']),
    'Weedy rice': ('Oryza sativa', ['0', '0.08', '0.16', '0.32', '0.64']),
}
CELL = re.compile(r'(\d+(?:\.\d+)?) ± (\d+(?:\.\d+)?) ([a-z]+)')


def candidates(native_rows, identity_payload, *, reviewed_at):
    date.fromisoformat(reviewed_at)
    properties = identity_payload['PropertyTable']['Properties']
    if len(properties) != 1 or properties[0]['Title'] != 'Eugenol':
        raise ValueError('Expected a single named eugenol identity')
    identity = structure(properties[0]['SMILES'])
    if (identity['identity_status'] != 'valid' or identity['full_key'] != properties[0]['InChIKey']
            or identity['full_key'] != 'RRAFCDWBNXTKKO-UHFFFAOYSA-N'):
        raise ValueError('Eugenol structure and full key disagree')
    grouped = defaultdict(list)
    for row in native_rows:
        grouped[row['panel']].append(row)
    if set(grouped) != set(PANELS):
        raise ValueError('Incomplete eugenol panel family')
    records = []
    for panel, (species, doses) in PANELS.items():
        rows = grouped[panel]
        if [r['dose_mg_ml'] for r in rows] != doses:
            raise ValueError(f'Incomplete or duplicated dose grid: {panel}')
        controls = rows[0]
        for row in rows:
            for field, endpoint, unit, table in (
                ('germination_text', 'germination_fraction', '%', 'S4'),
                ('root_text', 'root_length', 'cm', 'S5'),
                ('shoot_text', 'shoot_length', 'cm', 'S5'),
            ):
                cell, control = CELL.fullmatch(row[field]), CELL.fullmatch(controls[field])
                if not cell or not control or Decimal(control[1]) <= 0:
                    raise ValueError(f'Invalid native cell/control: {panel}/{field}')
                if endpoint == 'germination_fraction' and Decimal(cell[1]) > 100:
                    raise ValueError('Germination percentage exceeds 100')
                dose = row['dose_mg_ml']
                locator = f'Table {table}/panel {panel}/dose {dose} mg/mL/{endpoint}'
                growth = endpoint != 'germination_fraction'
                records.append({
                    'raw_record_id': f'{DOI}:{panel}:{dose}:{endpoint}',
                    'snapshot_id': CELLS, 'source_locator': locator,
                    'source_study_id': PAPER, 'source_lineage_id': DOI,
                    'assay_id': 'section-4.5-paper-plate', 'assay_context_id': f'paper-plate:{panel}',
                    'result_slot': f'{dose}:{endpoint}', 'primary_snapshot_id': SUPPLEMENT,
                    'primary_citation': DOI, 'primary_locator': locator + '; methods 4.1/4.2/4.5',
                    'evidence_class': 'measured', 'plant_species': species,
                    'cultivar': 'Phitsanulok 2' if panel == 'Rice' else '',
                    'endpoint': endpoint, 'tissue': 'seed' if not growth else endpoint.split('_')[0],
                    'medium': 'sterilized germination paper K-1 in sealed Petri dish',
                    'control_basis': 'published_single_panel_comparator_not_dilution_resolved',
                    'vehicle': 'ethanol/Tween-80 dilution-specific mixture; control means unresolved',
                    'duration': '' if growth else '7', 'duration_unit': 'd',
                    'dose': dose, 'dose_unit': 'mg/mL', 'dose_basis': 'mass_per_volume',
                    'native_substance': 'Eugenol',
                    'tested_form': 'named achiral Acros eugenol standard; purity not reported',
                    'canonical_structure': identity['smiles'],
                    **{k: identity[k] for k in ('full_key', 'connectivity', 'scaffold')},
                    'identity_status': 'exact_tested_form',
                    'identity_locator': 'Primary methods 4.2 and PubChem CID 3314 named eugenol',
                    'origin_status': 'unknown',
                    'response_availability': 'control_reference' if dose == '0' else 'observed',
                    'native_value': cell[1], 'native_unit': unit, 'native_qualifier': '=',
                    'native_result_text': row[field], 'native_control_value': control[1],
                    'native_control_unit': unit, 'native_control_qualifier': '=',
                    'native_control_text': controls[field],
                    'control_locator': f'Table {table}/panel {panel}/dose 0 mg/mL/{endpoint}',
                    'response_basis': 'treated_control_ratio',
                    'replicate_count': '3', 'reported_variance': cell[2], 'variance_kind': 'SD',
                    'reviewer': 'AI experimental source review', 'reviewed_at': reviewed_at,
                    'review_decision': 'quarantine' if growth and dose != '0' else '',
                    'review_decision_reason': (
                        '7DAG seedling age does not establish fixed exposure time; growth zeros '
                        'also coincide with absent/nearly absent germination. Native means retained.'
                        if growth else
                        'Experimental ratio uses published panel comparator; per-dilution controls '
                        'unreported. Table triplicates versus methods >3 remains unresolved. '
                        'Not strict matched protocol or inactivity validation.'),
                })
    return records


def run(registry, snapshot_root, output, *, reviewed_at):
    root = Path(snapshot_root).resolve()
    sources = json.loads(Path(registry).read_bytes())
    index, _ = verify_sources(sources, root)
    payloads = {}
    for sid in (PAPER, SUPPLEMENT, CELLS, IDENTITY):
        source = index[sid]
        payloads[sid] = (root / source['path']).read_bytes()
        if hashlib.sha256(payloads[sid]).hexdigest() != source['sha256']:
            raise ValueError('Source changed during review')
    if index[SUPPLEMENT]['sha256'] != SUPPLEMENT_SHA256:
        raise ValueError('Supplement changed; re-review the source-cell transcription')
    transcription = Path(__file__).with_name('resources') / 'eugenol_paper_plate_cells_v1.csv'
    if payloads[CELLS] != transcription.read_bytes():
        raise ValueError('Source-cell copy differs from the versioned reviewed transcription')
    article = ET.fromstring(payloads[PAPER])
    if (article.findtext(".//article-id[@pub-id-type='doi']") != DOI
            or article.findtext(".//article-id[@pub-id-type='pmcid-ver']") != PAPER):
        raise ValueError('Expected pinned eugenol publication')
    native = list(csv.DictReader(StringIO(payloads[CELLS].decode('utf-8'))))
    rows = candidates(native, json.loads(payloads[IDENTITY]), reviewed_at=reviewed_at)
    verify_sources(sources, root)
    with Path(output).open('x', encoding='utf-8') as handle:
        json.dump({'sources': sources, 'candidates': rows, 'review_generation': {
            'adapter': str(Path(__file__).resolve()),
            'adapter_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'source_cells_sha256': index[CELLS]['sha256'],
        }}, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    return {'native_response_cells': len(rows),
            'growth_timing_held': sum(r['review_decision'] == 'quarantine' for r in rows),
            'published_panel_germination_candidates': sum(
                r['endpoint'] == 'germination_fraction' and r['response_availability'] == 'observed'
                for r in rows),
            'control_references': sum(r['response_availability'] == 'control_reference' for r in rows)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('registry', 'snapshot_root', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--reviewed-at', required=True)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
