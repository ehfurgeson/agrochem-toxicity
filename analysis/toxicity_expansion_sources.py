"""Small source adapters for experimental toxicity expansion."""

import csv
import json
import re
from pathlib import Path
from zipfile import ZipFile

from agrotox.ecotox_inventory import REQUIRED, keyed, members, rows
from agrotox.ecotox_selected import DICTIONARIES, normalize, policies_from, policy_reasons
from agrotox.normalize import normalize_annotation
from agrotox.parsers.pubchem import flatten_sections

from daphnia_transfer import POLICIES, POLICY, _identity
from evidence_release import number, workbook_rows
from sprint_report import compressed_rows
from toxicity_expansion import DAPHNIA, DERMAL, INHALATION, ORAL, identity, observation


def pubchem_rows(folder, mappings=None):
    for path in sorted(Path(folder).glob('*/toxicity.json')):
        payload = json.loads(path.read_text())
        if not isinstance(payload.get('Record'), dict):
            continue  # Cached provider fault/no-data envelopes contain no observations.
        properties = path.with_name('properties.json')
        chemical = json.loads(properties.read_text()) if properties.exists() else {}
        properties = chemical.get('PropertyTable', {}).get('Properties', [{}])[0]
        smiles = properties.get('SMILES') or properties.get('IsomericSMILES') or ''
        for annotation in flatten_sections(payload, cid=int(path.parent.name), raw_file=str(path),
                                           retrieved_at='unknown_cached'):
            row = normalize_annotation(annotation)
            if row['species'] != 'rat':
                continue
            endpoint = {('LD50', 'oral'): ORAL, ('LD50', 'dermal'): DERMAL,
                        ('LC50', 'inhalation'): INHALATION}.get(
                            (row['endpoint'], row['exposure_route']))
            if endpoint is None or (endpoint == INHALATION and row['duration_hours'] != 4):
                continue
            context = ' '.join([annotation['value_raw'], *annotation['section_path']])
            references = '; '.join(s['source_url'] or s['source_name'] or ''
                                   for s in annotation['sources'])
            result = observation(
                endpoint, smiles, row['value_standardized'], row['unit_standardized'],
                'PubChem:cached', f"{path}:{row['annotation_id']}",
                qualifier=row['qualifier'], reference=references,
                original_value=annotation['value_raw'], original_unit=row['unit_raw'],
                conversion='agrotox.normalize.normalize_annotation',
                predicted=bool(re.search(r'\b(?:predict(?:ed|ions?)|QSAR|in silico|computed)\b', context,
                                         re.IGNORECASE)), mixture=row['formulation_flag'],
                cid=int(path.parent.name), original_annotation=annotation)
            if row['parse_status'] != 'complete':
                result.update(status='excluded', reason='incomplete_source_parse')
            yield result


def envirotox_rows(path, mappings=None):
    chemicals = {}
    for _, row in workbook_rows(path, 'substance'):
        chemicals.setdefault(row['CAS'], set()).add(row.get('Canonical SMILES') or '')
    for ordinal, row in workbook_rows(path, 'test'):
        if (row['Latin name'] != 'Daphnia magna' or row['Test statistic'] != 'EC50'
                or number(row['Duration (hours)']) != 48
                or 'immob' not in (row['Effect'] or '').lower()):
            continue
        forms = chemicals.get(row['CAS'], set())
        smiles = next(iter(forms)) if len(forms) == 1 else ''
        if not smiles and not forms and mappings:
            smiles = mappings['cas'].get(row['CAS'], '')
        match = re.fullmatch(r'\s*([<>]=?|=)?\s*(\d*\.?\d+(?:[eE][+-]?\d+)?)\s*',
                             row['Effect value'] or '')
        value = number(match[2]) if match else None
        factor = {'mg/L': 1., 'ug/L': .001, 'µg/L': .001}.get(row['Unit'])
        result = observation(
            DAPHNIA, smiles, value * factor if value is not None and factor else None,
            'mg/L' if factor else row['Unit'], 'EnviroTox:2.0', f'{path}:test!row{ordinal}',
            qualifier=(match[1] or '=') if match else 'unknown', reference=row['Source'],
            study='citation:' + ' '.join((row['Source'] or '').lower().split()), basis='unknown',
            original_value=row['Effect value'], original_unit=row['Unit'],
            conversion='ug/L / 1000' if factor == .001 else 'identity',
            cas=row['CAS'], original_cas=row['original CAS'], effect=row['Effect'],
            exposure='not reported', concentration_basis='not reported')
        if (row['CAS'] != row['original CAS'] or _identity(smiles) is None):
            result.update(status='excluded', reason='tested_form_or_aquatic_identity_unresolved')
        yield result


def xia_rows(folder, mappings):
    folder = Path(folder)
    chemicals = {r['PTX_code']: r for _, r in workbook_rows(folder / 'Table S1.xlsx', 'Sheet1')}
    for ordinal, row in workbook_rows(folder / 'Table S2.xlsx', 'Sheet1'):
        if (row['organism'], row['endpoint']) != ('Daphnia_magna', 'IMM'):
            continue
        chemical = chemicals[row['compound_id']]
        cas = chemical['CAS'].replace('-', '').lstrip('0')
        smiles = mappings['cas'].get(cas, '')
        chem, value = identity(smiles), number(row['bmd50'])
        value = value * chem['molecular_weight'] / 1000 if value is not None and (
            'molecular_weight' in chem) else None
        result = observation(DAPHNIA, smiles, value, 'mg/L', 'Xia2026',
                             f'{folder}/Table S2.xlsx:Sheet1!row{ordinal}',
                             reference='https://doi.org/10.1093/etojnl/vgag299',
                             study='10.1093/etojnl/vgag299', basis='nominal',
                             original_value=row['bmd50'], original_unit='uM',
                             conversion='uM * RDKit_MolWt_g_mol / 1000',
                             cas=cas, ptx_id=row['compound_id'], chemical_name=chemical['Chemicals'],
                             duration_hours=48, effect='immobilization', species='Daphnia magna',
                             exposure='static', age='4-day juveniles', strain='LRV_01')
        # Preserve the existing aquatic single-organic-structure/stereochemistry policy.
        if result['status'] == 'exact' and _identity(smiles) is None:
            result.update(status='excluded', reason='aquatic_identity_policy')
        yield result


def toxref_rows(path, mappings):
    with Path(path).open() as stream:
        for ordinal, row in enumerate(csv.DictReader(stream), 2):
            if (row['study_type'] != 'DEV' or row['species'] not in {'rat', 'rabbit'}
                    or row['admin_route'] != 'Oral' or row['calc_pod_type'] not in {'LEL', 'LOAEL'}
                    or 'malformation' not in row['toxval_effect_list'].lower()
                    or '_Fetal_' not in row['toxval_study_source_id']):
                continue
            endpoint = row['species'] + '_fetal_malformation_loel'
            yield observation(endpoint, mappings['dtxsid'].get(row['dsstox_substance_id'], ''),
                              row['mg_kg_day_value'], 'mg/kg/day', 'ToxRefDB:3.0',
                              f'{path}:row{ordinal}', qualifier=row['qualifier'],
                              reference=row['study_citation'], study='toxref:' + row['study_id'],
                              effect=row['toxval_effect_list'], dtxsid=row['dsstox_substance_id'],
                              provider_endpoint=row['calc_pod_type'],
                              original_record_id=row['toxval_study_source_id'])


def toxval_rows(folder, mappings):
    csv.field_size_limit(16 * 1024 * 1024)
    path = Path(folder) / 'toxval_observations_all.csv.gz'
    for row in compressed_rows(path):
        if row['test_species'].lower() != 'rat' or row['endpoint'] not in {'LD50', 'LC50'}:
            continue
        endpoint = {('oral', 'LD50'): ORAL, ('dermal', 'LD50'): DERMAL,
                    ('inhalation', 'LC50'): INHALATION}.get(
                        (row['test_route'].lower(), row['endpoint']))
        if endpoint is None:
            continue
        raw = json.loads(row['source_record_json'])['toxval']
        if 'acute' not in str(raw.get('STUDY_TYPE', '')).lower():
            continue
        value, unit = number(row['value']), row['unit']
        factor = 1.
        if endpoint == INHALATION:
            duration = number(row['exposure_duration'])
            if duration != 4 or row['exposure_duration_unit'].lower() not in {
                    'h', 'hr', 'hrs', 'hour', 'hours'}:
                continue
            if unit in {'mg/m3', 'mg/m^3'}:
                unit, factor = 'mg/L', .001
        result = observation(
            endpoint, mappings['dtxsid'].get(row['original_compound_id'], ''),
            value * factor if value is not None else None, unit,
            'ToxValDB:9.7.0:' + row['source_table'], row['source_locator'],
            qualifier=row['qualifier'], reference=row['citation'] or row['source_url'],
            study=row['source_study_id'], original_value=row['value'], original_unit=row['unit'],
            conversion='mg/m3 / 1000' if factor == .001 else 'identity',
            predicted=row['measurement_type'] not in {'experimental', 'undetermined'},
            dtxsid=row['original_compound_id'], source_record_id=row['source_record_id'],
            experimental_status=row['measurement_type'], raw=raw)
        if raw.get('QC_STATUS') == 'fail':
            result.update(status='excluded', reason='source_qc_fail')
        yield result


def ecotox_rows(path, mappings):
    rule = policies_from(POLICIES)[POLICY]
    with ZipFile(path) as archive:
        mapping = members(archive)
        species = keyed(archive, mapping['validation/species.txt'],
                        REQUIRED['validation/species.txt'], 'species_number')
        chemicals = keyed(archive, mapping['validation/chemicals.txt'],
                          REQUIRED['validation/chemicals.txt'], 'cas_number')
        refs = keyed(archive, mapping['validation/references.txt'],
                     REQUIRED['validation/references.txt'], 'reference_number')
        prefix = mapping['tests.txt'].rsplit('/', 1)[0]
        dictionaries = {name: {r['code'].strip(): r['description'] for _, r in rows(
            archive, f'{prefix}/validation/{name}_codes.txt', {'code', 'description'})}
                        for name in DICTIONARIES}
        tests = {r['test_id']: r for _, r in rows(archive, mapping['tests.txt'], REQUIRED['tests.txt'])
                 if species[r['species_number']]['latin_name'].lower() == 'daphnia magna'}
        for ordinal, result in rows(archive, mapping['results.txt'], REQUIRED['results.txt']):
            if result['test_id'] not in tests or (result['endpoint'], result['effect'],
                                                 result['measurement']) != ('EC50', 'ITX', 'IMBL'):
                continue
            test = tests[result['test_id']]
            native = {'source_result_id': 'ecotox:' + result['result_id'],
                      'source_chemical_id': test['test_cas'],
                      'result_json': json.dumps(result), 'test_json': json.dumps(test),
                      'species_json': json.dumps(species[test['species_number']])}
            ref = refs[test['reference_number']]
            chem = chemicals[test['test_cas']]
            cas = test['test_cas'].replace('-', '').lstrip('0')
            smiles = mappings['cas'].get(cas) or mappings['dtxsid'].get(chem['dtxsid'], '')
            for slot in normalize(native, dictionaries):
                # Keep original freshwater, formulation and static aqueous model context.
                # Missing analytical basis is retained explicitly, never assigned nominal.
                reasons = [r for r in policy_reasons(slot, rule) if r != 'exposure_analysis']
                if test['test_formulation'] in {'', '--', 'NR', 'NC', 'UKN'}:
                    reasons = [r for r in reasons if r != 'formulation']
                if slot['concentration_type'] in {'', '--', 'NR', 'NC', 'UKN'}:
                    reasons = [r for r in reasons if r != 'concentration_basis']
                if (test['exposure_type'] != 'S' or slot['concentration_type'] not in {
                        'A', '', '--', 'NR', 'NC', 'UKN'}
                        or slot['exposure_hours'] not in {None, 48}):
                    reasons.append('incompatible_exposure_context')
                basis = {'M': 'measured', 'U': 'nominal'}.get(slot['chemical_analysis'], 'unknown')
                row = observation(
                    DAPHNIA, smiles, slot['value'], slot['unit_standardized'], 'ECOTOX:2026-09-15',
                    f"{path}:{mapping['results.txt']}:{ordinal}:conc{slot['slot']}",
                    qualifier=slot['qualifier'], reference=ref['doi'] or ref['title'],
                    study=ref['doi'].lower() if ref['doi'].startswith('10.') else (
                        'ecotox:reference:' + test['reference_number']), basis=basis,
                    original_value=result.get(f"conc{slot['slot']}_mean"),
                    original_unit=slot['unit_raw'], conversion='agrotox.ecotox_selected.normalize',
                    cas=cas, dtxsid=chem['dtxsid'], result_id=result['result_id'],
                    test_id=test['test_id'], reference_number=test['reference_number'],
                    formulation=test['test_formulation'], concentration_type=slot['concentration_type'],
                    raw=result)
                if _identity(smiles) is None:
                    reasons.append('aquatic_identity_policy')
                if reasons:
                    row.update(status='excluded', reason=';'.join(sorted(set(reasons))))
                yield row
