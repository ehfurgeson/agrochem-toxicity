"""Cache bounded exact-form CAS lookups using the existing PubChem client."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import requests
from agrotox.sources.pubchem import PubChemClient

from data_sprint import read_csv, sha256
from evidence_release import workbook_rows


def cas_number(raw):
    raw = str(raw).replace('-', '').lstrip('0')
    return raw[:-3] + '-' + raw[-3:-1] + '-' + raw[-1:] if len(raw) >= 5 else raw


def run(table, cache, *, evidence=(), catalog=None, seed=None):
    cache = Path(cache)
    data = json.loads(cache.read_text()) if cache.exists() else {'cas': {}, 'dtxsid': {}}
    if seed and not cache.exists():
        data = json.loads(Path(seed).read_text())
    candidates = {'cas': defaultdict(dict), 'dtxsid': defaultdict(dict)}
    for path in evidence:
        for row in read_csv(path):
            if row.get('identity_status') != 'valid' or 'mixture' in row.get('reason', ''):
                continue
            context = json.loads(row['context_json'])
            for namespace, field in [('cas', 'cas'), ('dtxsid', 'dtxsid')]:
                key = context.get(field)
                if key:
                    key = key.replace('-', '').lstrip('0') if namespace == 'cas' else key
                    candidates[namespace][key][row['full_key']] = row['smiles']
    if catalog:
        with Path(catalog).open() as stream:
            for row in csv.DictReader(stream):
                if row['source'] != 'OPERA_CATMoS_bulk' or not row['original_smiles']:
                    continue
                raw = json.loads(row['source_record_json'])
                cas = raw.get('CASRN', '').replace('-', '').lstrip('0')
                for namespace, key in [('cas', cas), ('dtxsid', row['dtxsid'])]:
                    if key and key not in data[namespace]:
                        candidates[namespace][key][row['full_key']] = row['original_smiles']
    for namespace, records in candidates.items():
        for key, forms in records.items():
            if len(forms) == 1 and key not in data[namespace]:
                data[namespace][key] = next(iter(forms.values()))
    inputs = [*evidence, *([catalog] if catalog else []), *([seed] if seed else [])]
    data.setdefault('inputs', {}).update({str(p): sha256(p) for p in inputs})
    failures = data.setdefault('failed_cas', {})
    client = PubChemClient(interval=.3, retries=0)
    for _, row in workbook_rows(table, 'Sheet1') if table else []:
        cas = row['CAS'].replace('-', '').lstrip('0')
        if cas in data['cas'] or cas in failures:
            continue
        try:
            cid = client.resolve(cas_number(cas))
            properties = client.properties(cid)
            # Validated properties are the existing adapter's envelope.
            values = properties['PropertyTable']['Properties'][0]
            smiles = values.get('SMILES') or values.get('CanonicalSMILES')
            if not smiles:
                raise ValueError('No exact-form structure in properties')
            data['cas'][cas] = smiles
            data.setdefault('pubchem', {})[cas] = {'cid': cid, 'properties': values}
            print(cas, 'resolved', flush=True)
        except (requests.RequestException, ValueError, LookupError) as exc:
            failures[cas] = type(exc).__name__
            print(cas, 'unresolved', flush=True)
        cache.write_text(json.dumps(data, indent=2) + '\n')
    cache.write_text(json.dumps(data, indent=2) + '\n')
    return {'cas': len(data['cas']), 'failed': len(failures)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--table', type=Path)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, action='append', default=[])
    parser.add_argument('--catalog', type=Path)
    parser.add_argument('--seed', type=Path)
    print(run(**vars(parser.parse_args())))
