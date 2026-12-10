"""Discover Duke plant-activity leads without assigning training labels."""

import argparse
import csv
import io
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from allelochemical_labels import build
from allelochemical_reconcile import POLICY, designation_identity_reason, normalize
from allelochemical_release import dump, release, table
from data_sprint import sha256
from structure import structure_features

ACTIVITIES = {'Allelopathic', 'Herbicide', 'Phytotoxic'}
REQUIRED = {
    'ACTIVITIES': {'ACTIVITY', 'DEFINITION'},
    'AGGREGAC': {'AGGNO', 'CHEM', 'ACTIVITY', 'DOSAGE', 'REFERENCE'},
    'CHEMICALS': {'CHEM', 'CHEMID', 'CASNUM'},
    'REFERENCES': {'REFERENCE', 'LONGREF'},
    'FARMACY_NEW': {'CHEM', 'FNFNUM', 'REFERENCE'},
    'FNFTAX': {'FNFNUM', 'TAXON'},
}


def read_tables(path):
    with zipfile.ZipFile(path) as archive:
        if sum(i.file_size for i in archive.infolist()) > 100_000_000:
            raise ValueError('Oversized Duke archive')
        result = {}
        for name, fields in REQUIRED.items():
            with archive.open(name + '.csv') as raw:
                reader = csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig'))
                if not fields <= set(reader.fieldnames or []):
                    raise ValueError(f'Unexpected Duke schema: {name}')
                result[name] = list(reader)
        return result


def unique(rows, key):
    values = [r[key] for r in rows]
    if len(values) != len(set(values)):
        raise ValueError(f'Ambiguous source join key: {key}')
    return {r[key]: r for r in rows}


def extract(tables):
    chemicals = unique(tables['CHEMICALS'], 'CHEM')
    references = unique(tables['REFERENCES'], 'REFERENCE')
    taxa = unique(tables['FNFTAX'], 'FNFNUM')
    unique(tables['AGGREGAC'], 'AGGNO')
    activities = unique(tables['ACTIVITIES'], 'ACTIVITY')
    occurrences = defaultdict(list)
    for index, row in enumerate(tables['FARMACY_NEW'], 2):
        occurrences[row['CHEM']].append((index, row))
    candidates, safeners = [], []
    for index, row in enumerate(tables['AGGREGAC'], 2):
        if row['ACTIVITY'] not in ACTIVITIES | {'Herbicide-Safener'}:
            continue
        chem = chemicals.get(row['CHEM'], {})
        ref = references.get(row['REFERENCE'], {}) if row['REFERENCE'] else {}
        candidate = {'source_record_id': row['AGGNO'], 'source_locator': f'AGGREGAC.csv row {index}',
            'compound_name': row['CHEM'], 'activity': row['ACTIVITY'], 'native_dosage': row['DOSAGE'],
            'source_chemical_id': chem.get('CHEMID'), 'source_cas_native': chem.get('CASNUM'),
            'chemical_join_status': 'exact_source_name' if chem else 'unmatched_source_name',
            'activity_definition': activities.get(row['ACTIVITY'], {}).get('DEFINITION'),
            'reference_code': row['REFERENCE'], 'reference_text': ref.get('LONGREF'),
            'reference_join_status': 'exact_code' if ref else 'missing' if not row['REFERENCE']
                                     else 'unresolved_code',
            'occurrence_rows': len(occurrences[row['CHEM']]),
            'review_status': 'OUT_OF_SCOPE_SAFENER' if row['ACTIVITY'] == 'Herbicide-Safener'
                             else 'CANDIDATE_NOT_TRAINING'}
        (safeners if row['ACTIVITY'] == 'Herbicide-Safener' else candidates).append(candidate)
    names = {r['compound_name'] for r in candidates}
    occurrence_rows = []
    for name in sorted(names):
        for index, row in occurrences[name]:
            taxon = taxa.get(row['FNFNUM'], {})
            ref = references.get(row['REFERENCE'], {}) if row['REFERENCE'] else {}
            occurrence_rows.append({**row, 'source_locator': f'FARMACY_NEW.csv row {index}',
                'source_taxon': taxon.get('TAXON'),
                'taxon_join_status': 'exact_fnfnum' if taxon else 'unmatched_fnfnum',
                'reference_text': ref.get('LONGREF'),
                'evidence_role': 'unreviewed_occurrence_lead_not_test_organism'})
    return candidates, occurrence_rows, safeners


def reviewed_records(candidates, review, archive):
    """A narrow P1 route, with independent reference and exact-form review inputs."""
    if review['source_sha256'] != sha256(archive):
        raise ValueError('Duke source hash mismatch')
    by_id = {r['source_record_id']: r for r in candidates}
    records = review['records']
    for row in records:
        candidate = by_id[row['duke_aggno']]
        if (row['compound_name'] != candidate['compound_name'] or candidate['activity'] != 'Allelopathic'
                or row['evidence_tier'] != 'P1' or row.get('explicit_allelochemical_designation') is not True
                or row['primary_status'] != 'reviewed_traceable_secondary'):
            raise ValueError('Unsupported Duke designation route')
        feature = structure_features(row['canonical_smiles'])
        if (feature['structure_status'] != 'valid' or feature['structure_inchikey'] != row['full_key'] or
                not designation_identity_reason(row['compound_name'], row['canonical_smiles'], '')):
            raise ValueError('Duke exact form unresolved')
        if (not row.get('reference_resolution') or row['reference_resolution']['native_code'] != candidate['reference_code']
                or not row['reference_resolution'].get('verified_doi') or not row.get('identity_rationale')):
            raise ValueError('Record-specific reference and identity review required')
        resolution = row['reference_resolution']
        metadata_path = resolution['metadata_snapshot']
        identity_path = row['identity_crosscheck_snapshot']
        if any(p not in review['snapshots'] for p in (metadata_path, identity_path)):
            raise ValueError('Required review snapshot not pinned')
        metadata = json.loads(Path(metadata_path).read_text())['message']
        title = ' '.join(metadata['title'])
        if (metadata['DOI'].casefold() != resolution['verified_doi'].casefold() or
                normalize(row['compound_name']) not in normalize(title) or 'allelopath' not in title.casefold()):
            raise ValueError('Reference metadata does not verify the compound designation')
        properties = json.loads(Path(identity_path).read_text())['PropertyTable']['Properties']
        if len(properties) != 1 or properties[0]['InChIKey'] != row['full_key']:
            raise ValueError('Independent identity crosscheck disagrees')
        if (row['source_snapshot'] != str(archive) or row['source_sha256'] != review['source_sha256']):
            raise ValueError('Reviewed Duke source locator mismatch')
    return records


def run(archive, dictionary, output, evidence=None, review_path=None):
    archive, dictionary = Path(archive), Path(dictionary)
    tables = read_tables(archive)
    candidates, occurrences, safeners = extract(tables)
    inputs, accepted = [archive, dictionary, POLICY], []
    if bool(evidence) != bool(review_path):
        raise ValueError('Duke review and baseline evidence are required together')
    if review_path:
        inputs.extend([Path(review_path), Path(evidence)])
        review = json.loads(Path(review_path).read_text())
        for snapshot, digest in review['snapshots'].items():
            if sha256(snapshot) != digest:
                raise ValueError('Reviewed Duke supporting snapshot mismatch')
            inputs.append(Path(snapshot))
        accepted = reviewed_records(candidates, review, archive)
        combined = json.loads(Path(evidence).read_text()) + accepted
        # The maintained policy checks record IDs, identities, traces and precedence.
        ledger, _ = build(combined, json.loads(POLICY.read_text()))
        accepted_ids = {r['evidence_id'] for r in accepted}
        if any(r['policy_disposition'] != 'supported' for r in ledger if r['evidence_id'] in accepted_ids):
            raise ValueError('Reviewed Duke claim fails existing policy')
    with release(output, inputs) as dest:
        table(dest / 'activity_candidates.csv', candidates)
        table(dest / 'occurrence_candidates.csv', occurrences)
        table(dest / 'out_of_scope_safeners.csv', safeners)
        table(dest / 'activity_vocabulary.csv', tables['ACTIVITIES'])
        if review_path:
            dump(dest / 'candidate_evidence.json', combined)
            dump(dest / 'reviewed_source_records.json', accepted)
        dump(dest / 'source_schema.json', {name: {'records': len(rows),
             'columns': list(rows[0]) if rows else []} for name, rows in tables.items()})
        dump(dest / 'summary.json', {'activity_records': len(candidates),
             'unique_source_names': len({r['compound_name'] for r in candidates}),
             'activities': dict(Counter(r['activity'] for r in candidates)),
             'reference_joins': dict(Counter(r['reference_join_status'] for r in candidates)),
             'chemical_joins': dict(Counter(r['chemical_join_status'] for r in candidates)),
             'occurrence_rows': len(occurrences), 'excluded_safeners': len(safeners),
             'reviewed_p1_records': len(accepted), 'training_promotion': 'NOT_EVALUATED',
             'policy': 'Discovery only unless explicit reference/identity review is supplied. Independently review exact forms, '
             'plant activity and reference relevance before proposing P1/P2 evidence. '
             'Herbicide annotation does not establish commercial status. '
             'Source-plant occurrences are not activity-test organisms.'})
    return candidates


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'dictionary', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--review', type=Path)
    args = parser.parse_args()
    run(args.archive, args.dictionary, args.output, args.evidence, args.review)
