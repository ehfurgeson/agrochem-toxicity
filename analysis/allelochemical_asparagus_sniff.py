"""Accept every compound in the asparagus review's autotoxic-substance table."""

import argparse
import json
from pathlib import Path

from allelochemical_asparagus import DOI, TABLE, inspect_source
from allelochemical_source_import import publish
from data_sprint import sha256

REVIEW = Path(__file__).with_name('resources') / 'asparagus_2026_sniff_identity_review.json'


def prepare(source, identities):
    if identities['source_sha256'] != sha256(source):
        raise ValueError('Asparagus source snapshot mismatch')
    _, candidates = inspect_source(source)
    mappings = identities['identities']
    if set(mappings) != {r['source_record_id'] for r in candidates}:
        raise ValueError('Account for every autotoxic-substance table row')
    for path, digest in identities.get('snapshots', {}).items():
        if sha256(path) != digest:
            raise ValueError('Asparagus identity snapshot mismatch')
    records, audit = [], []
    for row in candidates:
        name = row['source_compound_name']
        mapping = mappings[row['source_record_id']]
        if mapping['compound_name'] != name or not mapping.get('rationale'):
            raise ValueError('Asparagus source name or identity rationale missing')
        if any(identities.get('snapshots', {}).get(p) != h
               for p, h in mapping.get('snapshots', {}).items()):
            raise ValueError('Unpinned asparagus mapping snapshot')
        key = mapping.get('full_key')
        if name == 'trans-Cinnamic acid' and key and key != 'WBYWAXJHAXSJNI-VOTSOKGWSA-N':
            raise ValueError('Explicit trans designation requires the trans standard mapping')
        record = {
            'evidence_id': 'asparagus:sniff-v4:' + row['source_record_id'],
            'compound_name': name, 'source_compound_name': name,
            'full_key': key, 'canonical_smiles': mapping.get('canonical_smiles'),
            'identity_status': 'source_form_mapped' if key else 'unresolved',
            'identity_resolution_rationale': mapping['rationale'], 'identity_mapping': mapping,
            'source_id': 'doi:' + DOI, 'source_url': 'https://doi.org/' + DOI,
            'source_locator': f'Table 1 ({TABLE}), {row["source_record_id"]}; Autotoxic Substance column',
            'source_snapshot': str(Path(source).resolve()), 'source_sha256': sha256(source),
            'source_quote': f'Table 1 lists {name} in its Autotoxic Substance column.',
            'source_quote_kind': 'faithful_paraphrase',
            'evidence_tier': 'S1', 'evidence_route': 'source_based_autotoxic_table_membership',
            'membership_verified': True, 'membership_group': 'allelochemical',
            'membership_assertion': 'explicit',
            'membership_rationale': 'An explicit source autotoxic-substance designation suffices '
                                    'under the one-source membership sniff test.',
            'source_mechanism_native': row['mechanism_native'],
            'source_mechanism_reference_ids': row['mechanism_reference_ids'],
            'primary_status': 'reviewed_traceable_secondary',
            'source_lineage_id': None, 'lineage_verified': False,
            'protected_source_ids': ['doi:' + DOI],
            'original_review_disposition': 'source_membership_review',
            'reviewer': 'Codex source review; not human attestation',
            'review_date': identities['review_date'], 'license': identities['license'],
            'uncertainty': 'Secondary autotoxic membership designation, not a new primary-assay '
                           'or mechanism validation. Source spelling, qualifiers and unspecified '
                           'stereochemistry retained; unresolved forms abstain.',
        }
        records.append(record)
        audit.append({'evidence_id': record['evidence_id'], **row,
                      'identity_rationale': mapping['rationale'],
                      'representation_status': 'source_mapped' if key else 'unresolved'})
    return records, audit


def run(source, base, output, identity_review=REVIEW):
    identities = json.loads(Path(identity_review).read_text())
    records, audit = prepare(source, identities)
    return publish(base, records, audit, output, identities['review_date'],
                   [source, identity_review, *identities.get('snapshots', {})],
                   {'source_id': 'doi:' + DOI, 'source_table': TABLE, 'license': identities['license']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'base', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--identity-review', type=Path, default=REVIEW)
    args = parser.parse_args()
    print(json.dumps(run(args.source, args.base, args.output, args.identity_review), indent=2))
