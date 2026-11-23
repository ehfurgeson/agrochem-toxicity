"""Adjudicate the complete biochar study supplement at the Petri-dish level."""

import argparse
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from agrotox.storage import write_json

from data_sprint import sha256
from evidence_release import structure
from plant_literature_review import load_acquisition

DOI = '10.1007/s42773-024-00339-w'
EXPERIMENTS = {1: '42773_2024_339_MOESM2_ESM.txt', 2: '42773_2024_339_MOESM3_ESM.txt'}
EXPECTED_ROWS = {1: 1059, 2: 990}
SPECIES = {'lettuce': 'Lactuca sativa', 'radish': 'Raphanus raphanistrum',
           'ryegrass': 'Lolium multiflorum', 'rye': 'Lolium multiflorum', 'basil': 'Ocimum basilicum'}
IDENTITY = 'biochar-commercial-standards'
STANDARDS = {'Benzene': (241, 'Benzene'), 'Toluene': (1140, 'Toluene'),
             'MS': (4133, 'Methyl Salicylate'), 'MEK': (6569, 'Methyl Ethyl Ketone')}


def _rows(table, experiment):
    header, *rows = table['rows']
    names = [c['text'] for c in header['cells']]
    required = {'dish', 'chem', 'sp', 'conc', 'concmM', 'germnum', 'radlen', 'rad1', 'rad2', 'rad3'}
    if experiment == 1:
        required |= {'batch', 'rep'}
    if (len(names) != len(set(names)) or not required <= set(names) or len(rows) != EXPECTED_ROWS[experiment]
            or any(len(row['cells']) != len(names) for row in rows)):
        raise ValueError('Biochar supplement column or grid size changed')
    parsed = [dict(zip(names, row['cells'], strict = True)) for row in rows]
    columns = ('batch', 'dish') if experiment == 1 else ('sp', 'chem', 'dish')
    if len({tuple(_value(row, key) for key in columns) for row in parsed}) != len(parsed):
        raise ValueError('Duplicate Petri-dish identifier')
    return parsed


def _value(row, column):
    return row[column]['text']


def _number(row, column):
    try:
        raw = Decimal(_value(row, column))
        return raw if raw.is_finite() else None
    except InvalidOperation:
        return None


def _key(row):
    return tuple(_value(row, column) for column in ('batch', 'sp', 'chem'))


def _measured(row):
    lengths = [_number(row, column) for column in ('rad1', 'rad2', 'rad3')]
    germinated, mean = _number(row, 'germnum'), _number(row, 'radlen')
    return (germinated is not None and germinated >= 3 and mean is not None
            and all(v is not None and v > 0 for v in lengths)
            and abs(mean - sum(lengths) / 3) < Decimal('0.0051'))


def _identities(payload):
    lookup = {record['CID']: record for record in payload['PropertyTable']['Properties']}
    mapped = {}
    for label, (cid, title) in STANDARDS.items():
        evidence = lookup[cid]
        parsed = structure(evidence['ConnectivitySMILES'])
        if (evidence['Title'].lower() != title.lower() or parsed['identity_status'] != 'valid'
                or evidence['InChIKey'] != parsed['full_key']):
            raise ValueError(f'Unexpected commercial standard identity: {label}')
        mapped[label] = {'full_key': parsed['full_key'], 'connectivity': parsed['connectivity'],
                         'scaffold': parsed['scaffold'], 'canonical_structure': parsed['smiles'],
                         'tested_form': 'named reagent-grade single compound, purity ≥99% as reported',
                         'identity_status': 'exact_tested_form',
                         'identity_locator': f'Sec2 commercial standards; registry {IDENTITY} CID {cid}'}
    return mapped


def _decision(row, experiment, controls, identities):
    dose, molar = _number(row, 'concmM'), _number(row, 'conc')
    chem = _value(row, 'chem')
    if dose is None or molar is None or dose < 0 or molar * 1000 != dose:
        return 'quarantine', 'Inconsistent or missing reported concentration'
    if dose == 0:
        return 'reject', 'Native zero-dose control reference'
    if experiment == 2:
        return 'quarantine', 'Separate experiment; assay duration and recorded seed denominator need review'
    if chem not in identities:
        return 'quarantine', 'No audited commercial test-form mapping for this first pass'
    if not controls:
        return 'quarantine', 'No complete same-batch, same-species, same-series water control'
    if not _measured(row):
        return 'quarantine', 'Fewer than three measurable radicles or inconsistent dish mean'
    return 'accept', 'Primary mean from three measured radicles with matched water-control dishes'


def adjudicate(article, identity_payload):
    """Review both complete experiment tables, with a strict first-study subset for admission."""
    if article['publication_id'] != DOI or not any(m['locator'] == 'Sec2' for m in article['methods']):
        raise ValueError('Expected the pinned source article and methods section')
    tables = {t['locator']: t for t in article['tables']}
    identities = _identities(identity_payload)
    decisions = []
    for experiment, filename in EXPERIMENTS.items():
        if filename not in tables:
            raise ValueError(f'Missing biochar evidence table: {filename}')
        rows = _rows(tables[filename], experiment)
        native_controls = defaultdict(list)
        if experiment == 1:
            for row in rows:
                if _number(row, 'concmM') == _number(row, 'conc') == 0:
                    native_controls[_key(row)].append(row)
        controls_by_group = {
            key: [r['radlen']['locator'] for r in controls]
            for key, controls in native_controls.items()
            if len(controls) == 3 and {_value(r, 'rep') for r in controls} == {'1', '2', '3'}
            and all(_measured(r) for r in controls)
        }
        for row in rows:
            species = SPECIES.get(_value(row, 'sp').lower())
            if species is None:
                raise ValueError('Unresolved native species label')
            controls = controls_by_group.get(_key(row), []) if experiment == 1 else []
            decision, reason = _decision(row, experiment, controls, identities)
            batch = _value(row, 'batch') if experiment == 1 else 'unassigned'
            chem = _value(row, 'chem')
            availability = 'observed'
            if decision == 'reject':
                availability = 'control_reference'
            elif _number(row, 'germnum') == 0:
                availability = 'unmeasurable_no_germination'
            decisions.append({
                'publication_id': DOI, 'table': filename, 'methods_locator': 'Sec2',
                'response_cell': row['radlen']['locator'],
                'control_cells': controls if decision == 'accept' else [],
                'decision': decision, 'reason': reason,
                'fields': {
                    'source_study_id': 'PMC11111554', 'source_lineage_id': DOI,
                    'assay_id': f'exp{experiment}', 'assay_context_id': f'exp{experiment}:{batch}:{species}',
                    'result_slot': f"{chem}:{_value(row, 'dish')}",
                    'evidence_class': 'measured', 'plant_species': species,
                    'endpoint': 'root_length', 'tissue': 'radicle', 'medium': 'filter paper',
                    'control_basis': 'same experiment, batch, species and chemical series; mean of three water controls',
                    'vehicle': 'deionized water', 'duration_unit': 'd' if experiment == 1 else '',
                    'duration': ('3' if species == SPECIES['radish'] else '7') if experiment == 1 else '',
                    'dose': _value(row, 'concmM'), 'dose_unit': 'mM', 'dose_basis': 'molar',
                    'native_substance': chem, 'origin_status': 'unknown', 'replicate_count': '1',
                    'response_availability': availability,
                    'response_basis': 'treated_control_ratio', 'native_unit': 'mm', 'native_control_unit': 'mm',
                    **identities.get(chem, {}),
                },
            })
    return decisions


def run(acquisition, identity_path, identity_metadata, output, *, reviewed_at):
    date.fromisoformat(reviewed_at)
    manifest, _, articles = load_acquisition(acquisition)
    article = next((row for row in articles if row['publication_id'] == DOI), None)
    if article is None:
        raise ValueError('Biochar literature extraction is unavailable')
    identity_path = Path(identity_path).resolve()
    root = Path(manifest['cache_root']).resolve()
    metadata = json.loads(Path(identity_metadata).read_bytes())
    if not identity_path.is_relative_to(root) or sha256(identity_path) != metadata['sha256']:
        raise ValueError('Identity snapshot missing or hash mismatch')
    rows = adjudicate(article, json.loads(identity_path.read_bytes()))
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    write_json(output, {
        'reviewer': 'literature source review', 'reviewed_at': reviewed_at, 'observations': rows,
        'additional_sources': [
            {'snapshot_id': IDENTITY, 'source_database': 'PubChem', 'release': 'public property response',
             'status': 'retrieved', 'access_status': 'public identity metadata',
             'path': identity_path.relative_to(root).as_posix(), **metadata},
        ],
    })
    return len(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for arg in ('acquisition', 'identity_path', 'identity_metadata', 'output'):
        parser.add_argument(arg, type = Path)
    parser.add_argument('--reviewed-at', required = True)
    args = parser.parse_args()
    print(run(args.acquisition, args.identity_path, args.identity_metadata, args.output,
              reviewed_at = args.reviewed_at))
