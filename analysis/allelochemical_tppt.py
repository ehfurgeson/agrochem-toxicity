"""Inventory TPPT exact-form leads; toxicity/occurrence never supplies a label."""

import argparse
import csv
import json
import sqlite3
from collections import Counter
from pathlib import Path

from allelochemical_release import dump, release, table
from structure import structure_features

REQUIRED = {'Phytotoxin_number', 'Phytotoxin_name', 'InChIKey', 'MergedSMILES', 'References'}


def read_updated(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)) or not REQUIRED <= set(fields):
            raise ValueError('Unexpected corrected TPPT CSV schema')
        rows = list(reader)
    ids = [r['Phytotoxin_number'] for r in rows]
    if any(not v for v in ids) or len(ids) != len(set(ids)):
        raise ValueError('Ambiguous TPPT source IDs')
    return rows


def inspect(database, rows, evidence):
    known = {r['full_key'] for r in evidence if r.get('full_key')}
    connectivity = {k.split('-')[0] for k in known}
    with sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro', uri=True) as conn:
        conn.row_factory = sqlite3.Row
        schemas = {r['name']: r['sql'] for r in conn.execute(
                   "SELECT name,sql FROM sqlite_master WHERE type='table'")}
        counts = {name: conn.execute('SELECT COUNT(*) FROM "' + name.replace('"', '""') + '"').fetchone()[0]
                  for name in schemas}
        native = {r['Phytotoxin_number']: dict(r) for r in conn.execute('SELECT * FROM Phytotoxins')}
        plants = {r['Plant_number'] for r in conn.execute('SELECT Plant_number FROM Toxic_plant_species')}
        occurrences = list(conn.execute('SELECT * FROM Phytotoxin_toxic_plant_species_relationships'))
        broken = [dict(r) for r in occurrences if r['Phytotoxin_number'] not in native or r['Plant_number'] not in plants]
        reference_leads = [dict(r) for r in conn.execute('SELECT * FROM Bibliography')
                           if any(term in r['Literature_reference'].casefold() for term in ('allelop', 'phytotoxic'))]
        organisms = dict(conn.execute('SELECT Test_animal,COUNT(*) FROM Toxicity_data GROUP BY Test_animal'))
    inventory, leads = [], []
    for row in rows:
        feature = structure_features(row['MergedSMILES'])
        key = feature.get('structure_inchikey')
        old = native.get(row['Phytotoxin_number'], {})
        item = {'source_record_id': row['Phytotoxin_number'], 'compound_name': row['Phytotoxin_name'],
                'source_inchikey': row['InChIKey'], 'source_smiles': row['MergedSMILES'],
                'structure_status': feature['structure_status'], 'derived_key': key,
                'source_key_agrees': bool(key and key == row['InChIKey']),
                'exact_evidence_overlap': bool(key and key in known),
                'connectivity_evidence_overlap': bool(key and key.split('-')[0] in connectivity),
                'ring_scaffold': feature.get('scaffold'), 'native_sqlite_record_found': bool(old),
                'native_name_agrees': old.get('Phytotoxin_name') == row['Phytotoxin_name'],
                'native_key_changed': bool(old and old.get('InChIKey') != row['InChIKey']),
                'review_status': 'UNREVIEWED_NOT_TRAINING',
                'compound_outcome': 'INSUFFICIENT_EVIDENCE' if key and key == row['InChIKey']
                                    else 'UNRESOLVED_IDENTITY'}
        inventory.append(item)
        for ref in reference_leads:
            # Unstructured reference substring is discovery, never a verified activity join.
            if ref['Abbreviation'] in row['References']:
                leads.append({**item, 'reference_code_lead': ref['Abbreviation'],
                              'reference_text': ref['Literature_reference'],
                              'join_status': 'unstructured_reference_lead',
                              'review_reason': 'May concern whole extracts or different compounds; '
                                               'no compound-specific plant assay established.'})
    return inventory, leads, {'table_counts': counts, 'schemas': schemas,
            'native_broken_occurrence_joins': broken, 'measured_test_organisms': organisms,
            'bibliographic_keyword_leads': reference_leads}


def run(database, corrected_csv, evidence, metadata, output):
    database, corrected_csv, evidence, metadata = map(Path, (database, corrected_csv, evidence, metadata))
    rows = read_updated(corrected_csv)
    inventory, leads, native = inspect(database, rows, json.loads(evidence.read_text()))
    with release(output, [database, corrected_csv, evidence, metadata]) as dest:
        table(dest / 'identity_inventory.csv', inventory)
        table(dest / 'plant_reference_candidates.csv', leads)
        dump(dest / 'native_schema_audit.json', native)
        valid = [r for r in inventory if r['structure_status'] == 'valid']
        dump(dest / 'summary.json', {'source_records': len(rows),
             'structure_status': dict(Counter(r['structure_status'] for r in inventory)),
             'unique_derived_keys': len({r['derived_key'] for r in valid}),
             'source_key_agreement': sum(r['source_key_agrees'] for r in inventory),
             'native_key_changes': sum(r['native_key_changed'] for r in inventory),
             'exact_evidence_overlap': sum(r['exact_evidence_overlap'] for r in valid),
             'connectivity_evidence_overlap': sum(r['connectivity_evidence_overlap'] for r in valid),
             'bibliographic_candidate_links': len(leads),
             'bibliographic_candidate_ids': len({r['source_record_id'] for r in leads}),
             'training_additions': 0, 'verified_eligible_additions': 0,
             'outcome': 'INCONCLUSIVE',
             'scope': 'Occurrence and identity inventory plus unreviewed literature leads. '
                      'Phytotoxin membership, animal toxicity and predicted aquatic ECOSAR values '
                      'are not allelochemical evidence or plant-response labels. No model fit.'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('database', 'corrected_csv', 'evidence', 'metadata', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.database, args.corrected_csv, args.evidence, args.metadata, args.output)
