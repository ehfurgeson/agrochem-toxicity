"""Recover the complete source-reported pulegone Table 2 potency family offline.

Fitted IC50s stay separate from measured dose-level percent responses. Named
enantiomers remain unresolved exact structures until a separate identity review.
"""

import argparse
import json
import re
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from data_sprint import sha256, write_csv
from literature_jats import extract
from plant_evidence_release import verify_sources

DOI = '10.3390/plants11101296'
PAPER = 'PMC9143748.1'
TABLE = 'plants-11-01296-t002'
SPECIES = ('Lactuca sativa', 'Hordeum vulgare', 'Eruca sativa')
ENDPOINTS = ('germination', 'root_length', 'shoot_biomass')
CELL = re.compile(r'(\d+(?:\.\d+)?) ± (\d+(?:\.\d+)?)')


def potency_rows(xml, *, reviewed_at):
    """Preserve all 18 source slots, including missing values and reported errors."""
    date.fromisoformat(reviewed_at)
    root = ET.fromstring(xml)
    if (root.findtext(".//article-id[@pub-id-type='doi']") != DOI
            or root.findtext(".//article-id[@pub-id-type='pmcid-ver']") != PAPER):
        raise ValueError('Expected pinned pulegone publication')
    evidence = extract(root, DOI, '')
    tables = [t for t in evidence['tables'] if t['locator'] == TABLE]
    if len(tables) != 1:
        raise ValueError('Expected one potency table')
    rows = tables[0]['rows']
    headers = [[c['text'] for c in r['cells']] for r in rows[:2]]
    expected = ['', 'IC50 Germination (mg/L)', 'IC50 Root Length (mg/L)',
                'IC50 Shoot Biomass (mg/L)']
    if (headers != [expected, ['', *(['R-Pulegone', 'S-Pulegone'] * 3)]]
            or [c['colspan'] for c in rows[0]['cells']] != ['1', '2', '2', '2']
            or any(c['rowspan'] != '1' for r in rows for c in r['cells'])
            or any(c['colspan'] != '1' for r in rows[1:] for c in r['cells'])
            or len(rows) != 5
            or any(len(r['cells']) != 7 for r in rows[2:])
            or [r['cells'][0]['text'] for r in rows[2:]] != list(SPECIES)):
        raise ValueError('Unexpected potency species/endpoint/enantiomer grid')
    # Context is specific to this pinned source, not inferred from table values.
    for section, phrases in {
        'sec3dot1-plants-11-01296': ['purity > 98%', 'prepared in water'],
        'sec3dot4-plants-11-01296': ['triplicate Petri dishes', 'hermetically sealed',
                                    'After 5 days', 'percent of the values obtained for the control'],
        'sec3dot6-plants-11-01296': ['three-parameter log-logistic', 'Standard errors'],
    }.items():
        node = root.find(f".//sec[@id='{section}']")
        text = ' '.join(''.join(node.itertext()).split()) if node is not None else ''
        if not all(phrase in text for phrase in phrases):
            raise ValueError(f'Unverified potency context: {section}')
    result = []
    for row in rows[2:]:
        species = row['cells'][0]['text']
        for column, cell in enumerate(row['cells'][1:]):
            native = cell['text']
            match = CELL.fullmatch(native)
            if native != '-' and (not match or float(match[1]) <= 0):
                raise ValueError(f'Unsupported potency value: {cell["locator"]}')
            result.append({
                'observation_id': f'{DOI}:{cell["locator"]}',
                'source_lineage_id': DOI, 'source_release': PAPER,
                'source_locator': cell['locator'], 'plant_species': species,
                'native_substance': ('R-pulegone', 'S-pulegone')[column % 2],
                'endpoint': ENDPOINTS[column // 2], 'quantity': 'IC50',
                'native_result_text': native, 'value': match[1] if match else '',
                'unit': 'mg/L', 'relation': '=' if match else '',
                'reported_error': match[2] if match else '',
                'error_kind': 'source_reported_standard_error' if match else '',
                'error_limit': 'fit error computation not specified; not replicate-level uncertainty',
                'status': 'source_reported_fitted_potency' if match else 'not_reported',
                'evidence_class': 'author_fitted_experimental_summary',
                'tested_form': 'named enantiopure commercial standard; purity >98%',
                'identity_status': 'named_enantiomer_pending_exact_structure_review',
                'full_key': '', 'origin_status': 'unknown',
                'medium': 'filter paper in sealed Petri dish', 'vehicle': 'water',
                'duration': '5', 'duration_unit': 'd', 'replicate_count': '3',
                'dose_axis': 'nominal aqueous concentration', 'control_basis': 'water control',
                'methods_locator': 'sec3dot1-plants-11-01296; sec3dot4-plants-11-01296; '
                                   'sec3dot6-plants-11-01296',
                'response_percent_eligible': 'false', 'matched_protocol_eligible': 'false',
                'reviewer': 'AI source review', 'reviewed_at': reviewed_at,
                'review_policy': 'source_reported_potency_separate_v1',
            })
    return result


def run(acquisition, snapshot_root, output, *, reviewed_at):
    acquisition, snapshot_root, output = map(Path, (acquisition, snapshot_root, output))
    inputs = {}

    def read(path, expected=None):
        digest = sha256(path)
        if expected is not None and digest != expected:
            raise ValueError(f'Input hash mismatch: {path}')
        inputs[str(path.resolve())] = digest
        return path.read_bytes()

    manifest = json.loads(read(acquisition / 'manifest.json'))
    for name, digest in manifest['products'].items():
        read(acquisition / name, digest)
    records = [json.loads(line) for line in read(acquisition / 'source_registry.jsonl').splitlines()]
    sources, _ = verify_sources(records, snapshot_root.resolve())
    papers = [s for s in sources.values() if s.get('release') == PAPER]
    if len(papers) != 1 or papers[0]['status'] != 'retrieved':
        raise ValueError('Required pinned primary snapshot unavailable')
    source = papers[0]
    xml = read(snapshot_root / source['path'], source['sha256'])
    rows = potency_rows(xml, reviewed_at=reviewed_at)
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / 'potency_audit.csv', rows, list(rows[0]))
    result = {
        'schema_version': 1, 'status': 'AI_reviewed_source_potency_only',
        'source': source, 'native_slots': len(rows),
        'reported_potencies': sum(r['status'] != 'not_reported' for r in rows),
        'missing_slots': sum(r['status'] == 'not_reported' for r in rows),
        'independent_studies': 1, 'named_enantiomers': 2, 'species': 3,
        'accepted_response_training_rows_added': 0,
        'model_support': 'unsupported: one study; exact identities unresolved; distinct endpoint tasks',
        'limits': 'No reconstructed dose responses, zero imputation, monotone fit, occurrence '
                  'adoption, matched weed-crop claim or safety inference. Eruca root hormesis '
                  'is reported in section 2.3; supplemental dose curves remain unextracted. '
                  'Soil arms are separate. Novelty against all provider holdings is unverified.',
        'inputs': inputs,
        'code_hashes': {str(Path(__file__).resolve()): sha256(Path(__file__)),
                        str(Path(__file__).with_name('literature_jats.py').resolve()):
                            sha256(Path(__file__).with_name('literature_jats.py'))},
        'lock_hashes': {str(Path(__file__).with_name('uv.lock').resolve()):
                            sha256(Path(__file__).with_name('uv.lock'))},
        'products': {'potency_audit.csv': sha256(output / 'potency_audit.csv')},
    }
    if any(sha256(Path(p)) != digest for p, digest in inputs.items()):
        raise ValueError('Input changed during release')
    (output / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('acquisition', 'snapshot_root', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--reviewed-at', required=True)
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), indent=2))
