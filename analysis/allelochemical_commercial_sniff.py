"""Import all Sukhoverkov Dataset 1 memberships using source-based policy v4."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from allelochemical_commercial import SOURCE, dataset_one, inspect
from allelochemical_source_import import publish
from data_sprint import sha256

REVIEW = Path(__file__).with_name('resources') / 'sukhoverkov_2021_sniff_review.json'


def prepare(workbook, publication, review):
    if sha256(workbook) != review['workbook_sha256'] or sha256(publication) != review['publication_sha256']:
        raise ValueError('Reviewed commercial source hash mismatch')
    root = ET.parse(publication).getroot()
    text = ' '.join(root.itertext())
    if review['commercial_context_excerpt'] not in text:
        raise ValueError('Missing reviewed commercial context')
    if not any(review['license_url'] in ET.tostring(r, encoding='unicode') for r in root.iter('license')):
        raise ValueError('Reviewed source license not found')
    candidates = inspect(dataset_one(workbook), [])
    if len(candidates) != review['expected_rows']:
        raise ValueError('Unexpected source population')
    conflicts = {r['source_row']: r for r in review['unresolved_representations']}
    if not set(conflicts) <= {r['source_row'] for r in candidates}:
        raise ValueError('Unknown reviewed conflict row')
    records, audit = [], []
    for row in candidates:
        conflict = conflicts.get(row['source_row'])
        if conflict and conflict['source_name'] != row['Name']:
            raise ValueError('Conflict review name differs from source')
        unresolved = conflict is not None or not row['full_key']
        reason = (conflict['reason'] if conflict else 'Literal source SMILES retained without salt '
                  'stripping or stereochemical completion. This is a documented source-name '
                  'mapping, not independent re-identification.')
        records.append({
            'evidence_id': f'sukhoverkov:sniff-v4:dataset1:row{row["source_row"]}',
            'compound_name': row['Name'], 'source_compound_name': row['Name'],
            'canonical_smiles': None if unresolved else row['SMILES'],
            'full_key': None if unresolved else row['full_key'],
            'source_id': SOURCE, 'source_url': 'https://doi.org/10.1039/D1RA00914A',
            'source_locator': f'Dataset 1, Data!A{row["source_row"]}:J{row["source_row"]}; '
                              'article Results / Physicochemical properties, first paragraph',
            'source_snapshot': str(Path(workbook).resolve()), 'source_sha256': sha256(workbook),
            'publication_snapshot': str(Path(publication).resolve()),
            'publication_sha256': sha256(publication),
            'source_quote': 'The article compares antimalarial properties with those of 360 '
                            'commercial herbicides and identifies ESI Dataset 1 as that collection.',
            'source_quote_kind': 'faithful_paraphrase',
            'evidence_tier': 'C1', 'evidence_route': 'source_based_commercial_membership',
            'membership_verified': True, 'membership_group': 'commercial_herbicide',
            'membership_assertion': 'explicit',
            'membership_rationale': 'Named member of the article-designated commercial herbicide '
                                    'reference collection; historical commercial status suffices.',
            'identity_status': 'unresolved' if unresolved else 'source_form_mapped',
            'identity_resolution_rationale': reason,
            'source_smiles': row['SMILES'], 'source_full_key': row['full_key'],
            'source_cas_number': row['CAS RN'], 'source_formula': row['Chemical Formula'],
            'source_moa': row['Mode of action'], 'source_iupac_name': row['IUPAC Name'],
            'unassigned_stereo': row['unassigned_stereo'], 'cas_checksum_valid': row['cas_valid'],
            'formula_agrees': row['formula_agrees'],
            'primary_status': 'reviewed_traceable_secondary',
            'source_lineage_id': None, 'lineage_verified': False, 'protected_source_ids': [SOURCE],
            'original_review_disposition': 'source_membership_review',
            'reviewer': 'Codex source review; not human attestation', 'review_date': review['review_date'],
            'license': 'CC BY 3.0',
            'uncertainty': 'Historical reference membership does not certify current registration, '
                           'efficacy, synthetic origin or safety. Source stereochemistry and '
                           'metadata retained as supplied; concrete representation conflicts abstain.',
        })
        audit.append({'evidence_id': records[-1]['evidence_id'], **row,
                      'representation_status': 'unresolved' if unresolved else 'source_mapped',
                      'identity_rationale': reason})
    return records, audit


def run(workbook, publication, base, output, review_path=REVIEW):
    review = json.loads(Path(review_path).read_text())
    records, audit = prepare(workbook, publication, review)
    return publish(base, records, audit, output, review['review_date'],
                   [workbook, publication, review_path], {'source_id': SOURCE,
                    'license': 'CC BY 3.0; Sukhoverkov et al., RSC Advances 2021, 11, 8459–8467',
                    'source_rows_with_unspecified_stereo': sum(r['unassigned_stereo'] for r in audit)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('workbook', 'publication', 'base', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--review', type=Path, default=REVIEW)
    args = parser.parse_args()
    print(json.dumps(run(args.workbook, args.publication, args.base, args.output, args.review), indent=2))
