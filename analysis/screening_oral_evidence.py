"""Link provisional ICE oral records after checking their frozen source cells."""

import json
from pathlib import Path

from data_sprint import read_csv, sha256
from evidence_release import ice_observation, structure, workbook_rows


# Scope verification to the consumed A records, source registry and ICE workbook.
# Unrelated CATMoS/TEST outputs and historical generator code are not replayed.
def load_ice_records(release, full_keys):
    release = Path(release).resolve()
    manifest_path = release / 'manifest.json'
    inputs = {str(manifest_path): sha256(manifest_path)}
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest.get('status') != 'AI_experimental_frozen_separate_A_B':
        raise ValueError('A frozen separate A/B release is required')
    for name in ('A_observations.csv', 'sources.csv'):
        path = release / name
        if sha256(path) != manifest['outputs'].get(name):
            raise ValueError(f'Oral release product hash mismatch: {name}')
        inputs[str(path)] = sha256(path)
    workbooks = [(Path(path).resolve(), digest) for path, digest in manifest['inputs'].items()
                 if Path(path).name == 'ice-acute-oral.xlsx']
    if len(workbooks) != 1:
        raise ValueError('Exactly one frozen ICE acute-oral workbook is required')
    workbook, digest = workbooks[0]
    if sha256(workbook) != digest:
        raise ValueError('ICE workbook hash mismatch')
    inputs[str(workbook)] = digest
    sources = [r for r in read_csv(release / 'sources.csv')
               if r['provider'] == 'NIH ICE' and r['product_file'] == workbook.name]
    if len(sources) != 1 or sources[0]['raw_sha256'] != digest:
        raise ValueError('ICE source registry does not identify the frozen workbook')
    candidates = [r for r in read_csv(release / 'A_observations.csv')
                  if r['full_key'] in full_keys and r['source'] == 'NIH_ICE_4.1'
                  and r['status'] in {'exact', 'censored'} and r['evidence_class'] == 'experimental']
    locators = [r['source_locator'] for r in candidates]
    if len(set(locators)) != len(locators):
        raise ValueError('Duplicate source cells in oral release')
    native = {f'Data!row{line}': raw for line, raw in workbook_rows(workbook, 'Data')
              if f'Data!row{line}' in set(locators)}
    records = []
    for row in sorted(candidates, key=lambda r: r['source_locator']):
        raw = native.get(row['source_locator'])
        if raw is None or raw != json.loads(row['source_record_json']):
            raise ValueError('Frozen oral record disagrees with its native source cells')
        identity = structure(raw.get('SMILES'))
        parsed = ice_observation(raw, row['source_locator'].removeprefix('Data!row'), identity)
        fields = ('source_record_id', 'full_key', 'qualifier', 'reference', 'status', 'evidence_class')
        if (any(str(parsed[k]) != row[k] for k in fields)
                or parsed['status'] not in {'exact', 'censored'}
                or parsed['value_mg_kg'] != float(row['value_mg_kg'])):
            raise ValueError('Frozen oral record fails current identity or endpoint checks')
        records.append({
            'full_key': row['full_key'], 'endpoint_id': 'rat_acute_oral_ld50',
            'organism': 'Rattus norvegicus', 'route': 'oral', 'statistic': 'LD50',
            'unit': 'mg/kg', 'value': row['value_mg_kg'], 'qualifier': row['qualifier'],
            'sex': row['sex'], 'acute_context': raw['Assay'], 'observation_window': 'unknown',
            'source': row['source'], 'source_record_id': row['source_record_id'],
            'source_locator': row['source_locator'], 'provider_reference': row['reference'],
            'source_url': sources[0]['official_url'], 'snapshot_sha256': digest,
            'source_record_json': raw, 'native_source_cells_verified': True,
            'original_study_lineage': 'unresolved', 'tested_form_review': 'required',
            'primary_study_review': 'required', 'disposition': 'provider_record_review_required',
        })
    if any(sha256(path) != expected for path, expected in inputs.items()):
        raise ValueError('Oral evidence input changed during source verification')
    return records, inputs
