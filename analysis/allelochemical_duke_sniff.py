"""Accept Duke plant-inhibitory phytochemical categories under source-based policy v4."""

import argparse
import json
from collections import Counter
from pathlib import Path

from allelochemical_duke import extract, read_tables
from allelochemical_source_import import publish
from data_sprint import sha256

SOURCE = 'USDA-DUKE:file-43363335'
URL = 'https://doi.org/10.15482/USDA.ADC/1239279'


def prepare(archive, identities):
    if identities['source_sha256'] != sha256(archive):
        raise ValueError('Duke source snapshot mismatch')
    candidates, _, safeners = extract(read_tables(archive))
    mappings = identities['identities']
    if set(mappings) != {r['compound_name'] for r in candidates}:
        raise ValueError('Duke identity review must account for every candidate name')
    for path, digest in identities.get('snapshots', {}).items():
        if sha256(path) != digest:
            raise ValueError('Duke identity snapshot hash mismatch')
    records, audit = [], []
    for row in candidates:
        mapping = mappings[row['compound_name']]
        if mapping['compound_name'] != row['compound_name'] or not mapping.get('rationale'):
            raise ValueError('Duke identity name or rationale missing')
        if any(identities.get('snapshots', {}).get(p) != h
               for p, h in mapping.get('snapshots', {}).items()):
            raise ValueError('Unpinned Duke mapping snapshot')
        key, smiles = mapping.get('full_key'), mapping.get('canonical_smiles')
        explicit = row['activity'] == 'Allelopathic'
        record = {
            'evidence_id': f'duke:sniff-v4:AGGNO:{row["source_record_id"]}',
            'compound_name': row['compound_name'], 'canonical_smiles': smiles, 'full_key': key,
            'identity_status': 'source_form_mapped' if key else 'unresolved',
            'identity_resolution_rationale': mapping['rationale'], 'identity_mapping': mapping,
            'source_id': SOURCE, 'source_url': URL,
            'source_locator': f'{row["source_locator"]}, AGGNO {row["source_record_id"]}; '
                              f'CHEM={row["compound_name"]}, ACTIVITY={row["activity"]}',
            'source_snapshot': str(Path(archive).resolve()), 'source_sha256': sha256(archive),
            'source_quote': f'{row["compound_name"]} is categorized as {row["activity"]} '
                            'in the USDA phytochemical activity table.',
            'source_quote_kind': 'faithful_paraphrase',
            'evidence_tier': 'S1', 'evidence_route': 'source_based_duke_plant_activity_membership',
            'membership_verified': True, 'membership_group': 'allelochemical',
            'membership_assertion': 'explicit' if explicit else 'inferred',
            'membership_rationale': ('The named chemical has an explicit Allelopathic designation.'
                if explicit else 'A Herbicide or Phytotoxic annotation in this phytochemical '
                'database reasonably implies plant-inhibitory phytochemical membership under '
                'the source-based sniff test; it does not imply commercial use.'),
            'source_activity': row['activity'], 'duke_aggno': row['source_record_id'],
            'source_chemical_id': row['source_chemical_id'],
            'source_cas_native': row['source_cas_native'], 'native_dosage': row['native_dosage'],
            'reference_code': row['reference_code'], 'reference_text': row['reference_text'],
            'reference_join_status': row['reference_join_status'],
            'source_occurrence_rows': row['occurrence_rows'],
            'primary_status': 'reviewed_traceable_secondary', 'protected_source_ids': [SOURCE],
            'source_lineage_id': None, 'lineage_verified': False,
            'original_review_disposition': 'source_membership_review',
            'reviewer': 'Codex source review; not human attestation',
            'review_date': identities['review_date'], 'license': 'CC0 1.0',
            'uncertainty': 'Source-category membership, not independently reviewed natural occurrence '
                           'or pure-compound assay support. Missing/composite references and native '
                           'dosage stay visible. Standard-name mappings do not certify tested lots; '
                           'unresolved names remain accepted membership claims.',
        }
        records.append(record)
        audit.append({'evidence_id': record['evidence_id'], **row,
                      'membership_assertion': record['membership_assertion'],
                      'membership_rationale': record['membership_rationale'],
                      'identity_rationale': mapping['rationale'],
                      'representation_status': 'source_mapped' if key else 'unresolved'})
    return records, audit, safeners


def run(archive, base, identity_review, output):
    identities = json.loads(Path(identity_review).read_text())
    records, audit, safeners = prepare(archive, identities)
    return publish(base, records, audit, output, identities['review_date'],
                   [archive, identity_review, *identities.get('snapshots', {})], {
                       'source_id': SOURCE, 'license': 'USDA ARS/NAL, CC0 1.0',
                       'activity_counts': dict(Counter(r['activity'] for r in audit)),
                       'unique_source_names': len(identities['identities']),
                       'excluded_safener_records': safeners,
                       'membership_inference': 'Herbicide/Phytotoxic categories imply positive-group '
                                               'membership in phytochemical context, not commercial use.',
                   })


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'base', 'identity_review', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive, args.base, args.identity_review, args.output), indent=2))
