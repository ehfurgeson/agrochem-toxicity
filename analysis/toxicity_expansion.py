"""Build versioned experimental regression cohorts without changing frozen results."""

import argparse
import csv
import io
import json
import math
import re
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from statistics import median
from zipfile import ZipFile

from data_sprint import read_csv, sha256, write_csv
from evidence_release import FEATURES, number, structure, workbook_rows

ORAL = 'rat_oral_ld50'
DERMAL = 'rat_dermal_ld50'
INHALATION = 'rat_inhalation_lc50_4h'
LLNA = 'mouse_llna_ec3'
DAPHNIA = 'daphnia_immobilization_ec50_48h'
UNITS = {ORAL: 'mg/kg', DERMAL: 'mg/kg', INHALATION: 'mg/L', LLNA: '%',
         'rat_fetal_malformation_loel': 'mg/kg/day',
         'rabbit_fetal_malformation_loel': 'mg/kg/day', DAPHNIA: 'mg/L'}


@cache
def identity(smiles):
    """Reuse the repository exact-form, single-component identity and descriptors."""
    return structure(smiles)


def observation(endpoint, smiles, value, unit, source, locator, *, qualifier='=',
                reference='', study='', basis='', original_value=None, original_unit=None,
                conversion='identity', predicted=False, mixture=False, **context):
    chemical = identity(smiles or '')
    value = number(value)
    reasons = []
    for condition, reason in [
        (endpoint in UNITS, 'incompatible_endpoint'),
        (unit == UNITS.get(endpoint), 'unsupported_unit'),
        (value is not None and value > 0, 'invalid_value'),
        (chemical.get('identity_status') == 'valid', 'unresolved_identity'),
        (not predicted, 'explicit_prediction'), (not mixture, 'mixture'),
        (qualifier in {'=', '>', '<', '>=', '<='}, 'unresolved_qualifier'),
        (endpoint != LLNA or value is None or value <= 100, 'invalid_percent'),
    ]:
        if not condition:
            reasons.append(reason)
    return {**chemical, 'endpoint': endpoint, 'value': value, 'unit': unit,
            'target': math.log10(value) if value is not None and value > 0 else None,
            'source': source, 'source_locator': locator, 'reference': reference,
            'study': study, 'basis': basis, 'qualifier': qualifier,
            'original_value': original_value if original_value is not None else value,
            'original_unit': original_unit or unit, 'conversion': conversion,
            'context_json': json.dumps(context, sort_keys=True),
            'status': 'excluded' if reasons else 'exact' if qualifier == '=' else 'censored',
            'reason': ';'.join(reasons)}


def nice_rows(folder):
    for filename, sheet in [('acute_inhalation', 'Data'), ('acute_dermal', 'Data'),
                            ('acute_oral', 'Data'), ('skin_sensitization', 'Data_invivo'),
                            ('dart', 'Data')]:
        path = Path(folder) / (filename + '.xlsx')
        for ordinal, row in workbook_rows(path, sheet):
            endpoint = None
            factor, unit = 1., row.get('Response_Unit')
            if filename == 'acute_inhalation':
                if (row.get('Assay'), row.get('Endpoint'), row.get('Duration')) != (
                        'Rat Acute Inhalation Toxicity', 'LC50', '4 hr'):
                    continue
                endpoint = INHALATION
                if unit in {'mg/L air', 'mg/L air (analytical)', 'mg/L air (nominal)'}:
                    unit = 'mg/L'
                elif unit == 'mg/m3':
                    unit, factor = 'mg/L', .001
            elif filename in {'acute_oral', 'acute_dermal'}:
                route = 'Oral' if filename == 'acute_oral' else 'Dermal'
                if (row.get('Species'), row.get('Assay'), row.get('Endpoint')) != (
                        'Rat', f'Rat Acute {route} Toxicity', 'LD50'):
                    continue
                endpoint = ORAL if route == 'Oral' else DERMAL
            elif filename == 'skin_sensitization':
                if (row.get('Species'), row.get('Assay'), row.get('Endpoint')) != (
                        'Mouse', 'LLNA', 'EC3'):
                    continue
                endpoint = LLNA
            elif (row.get('Species') in {'Rat', 'Rabbit'} and row.get('Route') == 'Oral'
                  and row.get('Life_Stage') == 'Fetal'
                  and row.get('Assay') == 'DART, Developmental malformation'
                  and row.get('Critical_Effect') == 'Yes' and row.get('Endpoint') == 'LOEL'):
                endpoint = row['Species'].lower() + '_fetal_malformation_loel'
            if endpoint is None:
                continue
            value = number(row.get('Response'))
            yield observation(
                endpoint, row.get('SMILES'), value * factor if value is not None else None,
                unit, 'NICE:' + filename, f'{path}:{sheet}!row{ordinal}',
                qualifier=row.get('Response_Modifier') or '=',
                reference=row.get('Reference') or row.get('URL') or '',
                study=row.get('Study_ID') or '', original_value=row.get('Response'),
                original_unit=row.get('Response_Unit'),
                conversion='mg/m3 / 1000' if factor == .001 else 'identity',
                predicted=row.get('Data_Type') == 'In Silico',
                mixture=row.get('Mixture') not in {None, 'Chemical'},
                record_id=row.get('Record_ID'), cas=row.get('CASRN'), dtxsid=row.get('DTXSID'),
                duration=row.get('Duration'), measurement_type=row.get('Data_Type'))


def toxric_rows(path):
    member = 'multiple_endpoint_acute_toxicity_dataset/multiple_endpoint_acute_toxicity_dataset.txt'
    with ZipFile(path) as archive, archive.open(member) as stream:
        for ordinal, row in enumerate(csv.DictReader(io.TextIOWrapper(stream)), 2):
            for column, endpoint in [('rat_oral_LD50', ORAL), ('rat_skin_LD50', DERMAL)]:
                if not row.get(column):
                    continue
                chem = identity(row['SMILES'])
                x, mw = number(row[column]), chem.get('molecular_weight')
                value = None
                if x is not None and mw:
                    try:
                        value = 10 ** (-x) * mw * 1000
                    except OverflowError:
                        pass
                yield observation(endpoint, row['SMILES'], value, 'mg/kg', 'TOXRIC:59',
                                  f'{path}:{member}:{ordinal}:{column}',
                                  reference='https://doi.org/10.6084/m9.figshare.27195339',
                                  original_value=row[column], original_unit='-log10(mol/kg)',
                                  conversion='10**(-x) * RDKit_MolWt_g_mol * 1000',
                                  rtecs_id=row['RTECS_ID'], provider_aggregate=True)


def fingerprint(row):
    """Suppress copies with equivalent converted labels, keeping lineage on audit rows."""
    return (row['endpoint'], row['full_key'], row.get('basis', ''), row['qualifier'],
            row.get('study', '') if row['endpoint'] == DAPHNIA else '', format(float(row['value']), '.6g'))


def deduplicate(rows):
    seen_ids, seen_values, physical_values = set(), {}, set()
    accepted, audit = [], []
    for source in rows:
        row = dict(source)
        if row['status'] != 'exact':
            audit.append(row)
            continue
        toxref = re.search(r'ToxRefDB.*?ID\s*=\s*(\d+)', row.get('reference', ''), re.IGNORECASE)
        if toxref:
            row['study'] = 'toxref:' + toxref[1]
        record = (row['source'], row['source_locator'])
        token = fingerprint(row)
        physical = (row['endpoint'], row['full_key'], row['qualifier'],
                    format(float(row['value']), '.6g'))
        # Unknown lineage + identical numerical value is retained once, never claimed
        # as another independent study. Known distinct study IDs remain distinguishable.
        lineage = row.get('study') or row.get('reference') or ''
        previous = seen_values.get(token, [])
        duplicate = record in seen_ids or any(
            not lineage or not prior or lineage == prior or row['source'].startswith('TOXRIC')
            or prior_source.startswith('TOXRIC') for prior, prior_source in previous)
        secondary_overlap = row['source'].startswith('EnviroTox') and physical in physical_values
        seen_ids.add(record)
        if duplicate or secondary_overlap:
            audit.append({**row, 'status': 'duplicate', 'reason':
                          'unresolved_secondary_overlap_same_value' if secondary_overlap else
                          'copied_record_or_value'})
        else:
            seen_values.setdefault(token, []).append((lineage, row['source']))
            physical_values.add(physical)
            accepted.append(row)
    return accepted, audit


def aggregate(rows):
    grouped = defaultdict(list)
    for row in rows:
        if row['status'] == 'exact':
            grouped[row['endpoint'], row['full_key'], row.get('basis', ''),
                    row.get('study', '') if row['endpoint'] == DAPHNIA else ''].append(row)
    cohorts = []
    for (endpoint, key, basis, study), records in sorted(grouped.items()):
        chem = {k: records[0][k] for k in ['smiles', 'connectivity', 'scaffold', *FEATURES]}
        values = {float(r['value']) for r in records}
        cohorts.append({**chem, 'endpoint': endpoint, 'full_key': key, 'basis': basis,
                        'study': study, 'unit': UNITS[endpoint], 'target': median(map(math.log10, values)),
                        'observations': len(records), 'distinct_values': len(values),
                        'sources': ';'.join(sorted({r['source'] for r in records}))})
    return cohorts


def run(output, *, nice=None, toxric=None, evidence=(), xia=None, toxref_pod=None,
        toxval=(), ecotox=None, envirotox=None, pubchem_cache=None, identity_cache=None):
    inputs, rows = [], []
    from toxicity_expansion_sources import (
        ecotox_rows,
        envirotox_rows,
        pubchem_rows,
        toxref_rows,
        toxval_rows,
        xia_rows,
    )

    mappings = json.loads(Path(identity_cache).read_text()) if identity_cache else None
    if identity_cache:
        inputs.append(Path(identity_cache))
    for source, reader, required in [(xia, xia_rows, True), (toxref_pod, toxref_rows, True),
                                      (ecotox, ecotox_rows, True), (envirotox, envirotox_rows, False),
                                      (pubchem_cache, pubchem_rows, False),
                                      *((p, toxval_rows, True) for p in toxval)]:
        if not source:
            continue
        if required and mappings is None:
            raise ValueError("Provide --identity-cache for identifier-based sources")
        source = Path(source)
        inputs.extend([source / n for n in ["Table S1.xlsx", "Table S2.xlsx"]]
                      if reader == xia_rows else [source / "toxval_observations_all.csv.gz"]
                      if reader == toxval_rows else [source])
        if reader == pubchem_rows:
            inputs.pop()
            inputs.extend(sorted(source.glob("*/toxicity.json")))
            inputs.extend(sorted(source.glob("*/properties.json")))
        rows.extend(reader(source, mappings))
    if nice:
        inputs.extend(Path(nice) / (n + '.xlsx') for n in [
            'acute_oral', 'acute_inhalation', 'acute_dermal', 'skin_sensitization', 'dart'])
        rows.extend(nice_rows(nice))
    if toxric:
        inputs.append(Path(toxric))
        rows.extend(toxric_rows(toxric))
    for path in evidence:
        inputs.append(Path(path))
        rows.extend(read_csv(path))
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    accepted, audit = deduplicate(rows)
    cohorts = aggregate(accepted)
    fields = list(dict.fromkeys(k for r in [*accepted, *audit] for k in r))
    write_csv(output / 'observations.csv', accepted, fields)
    write_csv(output / 'audit.csv', audit, fields)
    write_csv(output / 'cohorts.csv', cohorts, list(cohorts[0]) if cohorts else ['endpoint'])
    result = {'inputs': {str(p): sha256(p) for p in inputs},
              'raw_compatible_rows': len(rows), 'accepted_records': len(accepted),
              'audit_status': dict(Counter(r['status'] for r in audit)),
              'models': {e: {'compounds': len({r['full_key'] for r in cohorts if r['endpoint'] == e}),
                             'training_rows': sum(r['endpoint'] == e for r in cohorts),
                             'observations': sum(r['endpoint'] == e for r in accepted),
                             'connectivity_groups': len({r['connectivity'] for r in cohorts
                                                         if r['endpoint'] == e})}
                         for e in sorted({r['endpoint'] for r in cohorts})},
              'policy': 'Exact experimental values; median of distinct log10 physical values. '
                        'Censored and excluded evidence remains in audit.csv. No performance gate. '
                        'Frozen cohorts and model artifacts are never overwritten.',
              'products': {p.name: sha256(p) for p in output.iterdir()}}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--nice', type=Path)
    parser.add_argument('--toxric', type=Path)
    parser.add_argument('--evidence', type=Path, action='append', default=[])
    parser.add_argument('--xia', type=Path)
    parser.add_argument('--toxref-pod', type=Path)
    parser.add_argument('--toxval', type=Path, action='append', default=[])
    parser.add_argument('--ecotox', type=Path)
    parser.add_argument('--pubchem-cache', type=Path)
    parser.add_argument('--envirotox', type=Path)
    parser.add_argument('--identity-cache', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), indent=2))
