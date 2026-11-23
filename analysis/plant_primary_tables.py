"""Prepare reviewed native cells from the versioned 2010 monoterpene JATS tables."""

import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from evidence_release import structure
from plant_evidence_release import verify_sources

PAPER = 'PMC6257799.1'
IDENTITY = 'pubchem-monoterpene-identities'
DOI = '10.3390/molecules15096630'
TABLES = {'molecules-15-06630-t001': ('germination_count', 'count'),
          'molecules-15-06630-t002': ('root_length', 'cm')}
SPECIES = ('Raphanus sativus', 'Lepidium sativum')
DOSE_HEADERS = ('[10−3] M', '[10−4] M', '[10−5] M', '[10−6] M')
DOSES_UM = ('1000', '100', '10', '1')
CELL = re.compile(r'(\d+(?:\.\d+)?)\s*±\s*(\d+(?:\.\d+)?)(\*{0,3})')
# Section 3.1 names commercial standards. Map only named single achiral
# structures with unambiguous PubChem titles. Other forms need review.
EXACT_NAMES = {
    '1,8-Cineole': (2758, '1,8-Cineole'), 'Carvacrol': (10364, 'Carvacrol'),
    'Estragole': (8815, 'Estragole'), 'Myrcene': (31253, 'Myrcene'),
    'p-Cymene': (7463, 'P-Cymene'), 'Thymol': (6989, 'Thymol'),
    'α-Terpinene': (7462, 'Alpha-Terpinene'), 'γ-Terpinene': (7461, 'Gamma-Terpinene'),
}


def _cells(row):
    return [''.join(cell.itertext()).strip() for cell in row]


def _identity_map(payload):
    rows = payload['PropertyTable']['Properties']
    index = {row['CID']: row for row in rows}
    if len(index) != len(rows):
        raise ValueError('Duplicate PubChem identity')
    identities = {}
    for name, (cid, title) in EXACT_NAMES.items():
        row = index.get(cid, {})
        if row.get('Title') != title:
            raise ValueError(f'PubChem title does not support source name: {name}')
        parsed = structure(row['ConnectivitySMILES'])
        if parsed['identity_status'] != 'valid' or parsed['full_key'] != row['InChIKey']:
            raise ValueError(f'PubChem full key does not match named structure: {name}')
        identities[name] = {
            'full_key': parsed['full_key'], 'connectivity': parsed['connectivity'],
            'scaffold': parsed['scaffold'], 'canonical_structure': parsed['smiles'],
            'tested_form': 'named single achiral commercial standard',
            'identity_status': 'exact_tested_form',
            'identity_locator': f'Primary methods section 3.1 and PubChem registry {IDENTITY}, CID {cid}',
        }
    return identities


def monoterpene_review(xml, identity_payload, *, reviewed_at):
    """Transcribe the two complete tables and retain every source body cell."""
    date.fromisoformat(reviewed_at)
    root = ET.fromstring(xml)
    if (root.findtext(".//article-id[@pub-id-type='doi']") != DOI
            or root.findtext(".//article-id[@pub-id-type='pmcid-ver']") != PAPER):
        raise ValueError('Expected the pinned monoterpene primary publication')
    names, candidates = None, []
    identities = _identity_map(identity_payload)
    for table_id, (endpoint, unit) in TABLES.items():
        table = root.find(f".//table-wrap[@id='{table_id}']")
        if table is None:
            raise ValueError(f'Missing primary source table: {table_id}')
        header = table.findall('.//thead/tr')
        rows = [_cells(row) for row in table.findall('.//tbody/tr')]
        if len(header) != 2 or _cells(header[1]) != list(DOSE_HEADERS * 2):
            raise ValueError(f'Unexpected dose columns in {table_id}')
        species_headers = list(header[0])[1:]
        if (len(species_headers) != len(SPECIES)
                or any(not ''.join(node.itertext()).startswith(species) or node.get('colspan') != '4'
                       for node, species in zip(species_headers, SPECIES, strict = True))):
            raise ValueError(f'Unexpected species columns in {table_id}')
        if len(rows) != 28 or any(len(row) != 9 for row in rows):
            raise ValueError(f'Incomplete treatment and control grid in {table_id}')
        labels = {row[0] for row in rows[1:]}
        if (rows[0][0] != 'Control' or len(labels) != 27 or 'Control' in labels
                or not identities.keys() <= labels or (names is not None and names != labels)):
            raise ValueError(f'Invalid treatment and control rows in {table_id}')
        names = labels
        control = rows[0]
        for row_number, (name, *values) in enumerate(rows, start = 1):
            for column, value in enumerate(values, start = 2):
                species = SPECIES[(column - 2) // 4]
                dose = DOSES_UM[(column - 2) % 4]
                locator = f'{table_id} tbody row {row_number} column {column}'
                native = CELL.fullmatch(value)
                reference = CELL.fullmatch(control[column - 1])
                if not reference or (value and not native):
                    raise ValueError(f'Unrecognized native result at {locator}')
                candidates.append({
                    'raw_record_id': f'{PAPER}:{table_id}:{row_number}:{column}',
                    'snapshot_id': PAPER, 'source_locator': locator,
                    'source_study_id': PAPER, 'source_lineage_id': DOI,
                    'assay_id': 'biological-assay-section-3.2',
                    'assay_context_id': f'{endpoint}:{species}',
                    'result_slot': f'{name}:{dose}' if row_number > 1 else f'control-cell:{column}',
                    'primary_snapshot_id': PAPER, 'primary_citation': DOI, 'primary_locator': locator,
                    'evidence_class': 'measured', 'plant_species': species, 'endpoint': endpoint,
                    'cultivar': 'Saxa' if species == SPECIES[0] else '',
                    'tissue': 'radicle' if endpoint == 'root_length' else 'seed',
                    'medium': 'filter paper', 'duration': '120', 'duration_unit': 'h',
                    'control_basis': 'reported water control; vehicle-only comparison reported in methods',
                    'vehicle': 'water:acetone 99.5:0.5',
                    'dose': dose if row_number > 1 else '0', 'dose_basis': 'molar', 'dose_unit': 'uM',
                    'native_substance': name, 'origin_status': 'unknown',
                    'response_availability': ('control_reference' if row_number == 1 else
                                              'observed' if native else 'not_reported'),
                    'native_value': native[1] if native else '', 'native_unit': unit,
                    'native_qualifier': '=' if native else '', 'native_result_text': value,
                    'native_control_value': reference[1], 'native_control_unit': unit,
                    'native_control_qualifier': '=', 'native_control_text': control[column - 1],
                    'control_locator': f'{table_id} tbody row 1 column {column}',
                    'response_basis': 'treated_control_ratio' if endpoint == 'root_length' else 'native_count',
                    'replicate_count': '3', 'reported_variance': native[2] if native else '', 'variance_kind': 'SEM',
                    'identity_status': 'source_form_requires_review',
                    'reviewer': 'plant-evidence source review', 'reviewed_at': reviewed_at,
                    **identities.get(name, {}),
                })
    return candidates


def run(registry, snapshot_root, output, *, reviewed_at):
    root = Path(snapshot_root).resolve()
    records = json.loads(Path(registry).read_text(encoding = 'utf-8'))
    sources, _ = verify_sources(records, root)
    contents = []
    for key in (PAPER, IDENTITY):
        source = sources.get(key, {})
        if source.get('status') != 'retrieved':
            raise ValueError(f'Required source unavailable: {key}')
        payload = (root / source['path']).read_bytes()
        if hashlib.sha256(payload).hexdigest() != source['sha256']:
            raise ValueError(f'Snapshot changed while reading: {key}')
        contents.append(payload)
    candidates = monoterpene_review(contents[0], json.loads(contents[1]), reviewed_at = reviewed_at)
    with Path(output).open('x', encoding = 'utf-8') as stream:
        json.dump({'sources': records, 'candidates': candidates}, stream, indent = 2, ensure_ascii = False)
        stream.write('\n')
    return len(candidates)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('registry', 'snapshot_root', 'output'):
        parser.add_argument(name, type = Path)
    parser.add_argument('--reviewed-at', required = True)
    args = parser.parse_args()
    print(run(args.registry, args.snapshot_root, args.output, reviewed_at = args.reviewed_at))
