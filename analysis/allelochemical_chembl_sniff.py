"""Admit reviewed ChEMBL source memberships without filtering on assay magnitude."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from rdkit import Chem

from allelochemical_source_import import publish
from data_sprint import sha256


def prepare(review):
    """Account for complete cached assays and deduplicate publication/molecule claims."""
    grouped, context, inputs = defaultdict(list), [], []
    seen, documents, molecules = set(), set(), set()
    for snapshot in review.get('context_snapshots', []):
        path = Path(snapshot['path']).resolve()
        if sha256(path) != snapshot['sha256']:
            raise ValueError('ChEMBL supplementary context hash mismatch')
        inputs.append(path)
    for snapshot in review['assays']:
        path = Path(snapshot['path']).resolve()
        if sha256(path) != snapshot['sha256']:
            raise ValueError('ChEMBL snapshot hash mismatch')
        inputs.append(path)
        data = json.loads(path.read_text())
        assay, document = data['assay'], data['document']
        aid, did = assay['assay_chembl_id'], document['document_chembl_id']
        if (aid != snapshot['assay_id'] or did != assay['document_chembl_id'] or
                data['status']['chembl_db_version'] != review['version']):
            raise ValueError('ChEMBL assay/document/version mismatch')
        decision = review['documents'][did]
        if document['doi'] != decision['doi'] or not decision.get('context_rationale'):
            raise ValueError('ChEMBL publication review mismatch')
        documents.add(did)
        pages = data['activity_pages']
        rows = [row for page in pages for row in page['activities']]
        if (not pages or pages[-1]['page_meta']['next'] is not None or
                len(rows) != data['activity_count'] or
                any(page['page_meta']['total_count'] != len(rows) for page in pages)):
            raise ValueError('Incomplete ChEMBL activity pagination')
        offset = 0
        for page in pages:
            if page['page_meta']['offset'] != offset:
                raise ValueError('Discontinuous ChEMBL activity pagination')
            offset += len(page['activities'])
        for row in rows:
            activity, molecule = row['activity_id'], row['molecule_chembl_id']
            if activity in seen or row['assay_chembl_id'] != aid or row['document_chembl_id'] != did:
                raise ValueError('Duplicate activity or broken ChEMBL foreign key')
            seen.add(activity)
            molecules.add(molecule)
            selected = molecule in decision['accepted_molecules']
            context.append({'source_snapshot': str(path), 'source_sha256': snapshot['sha256'],
                            'membership_selected': selected, 'document_id': did,
                            'context_rationale': decision['context_rationale'], 'native_activity': row})
            if selected:
                grouped[(did, molecule)].append((path, row, assay))
    if documents != set(review['documents']) or len(seen) != review['activity_count']:
        raise ValueError('ChEMBL review does not account for complete source scope')
    expected = {(did, mid) for did, doc in review['documents'].items()
                for mid in doc['accepted_molecules']}
    if set(grouped) != expected:
        raise ValueError('Reviewed ChEMBL membership missing from source')
    records, audit = [], []
    for (did, mid), entries in sorted(grouped.items()):
        decision = review['documents'][did]
        if (decision.get('assertion') not in {'explicit', 'inferred'} or
                not all(decision.get(k) for k in ('supporting_paraphrase', 'membership_rationale',
                                                 'source_qualifiers'))):
            raise ValueError('Missing ChEMBL group support')
        identities, unresolved = {}, False
        for _, row, _ in entries:
            smiles = row.get('canonical_smiles')
            mol = Chem.MolFromSmiles(smiles) if smiles else None
            key = Chem.MolToInchiKey(mol) if mol is not None else None
            if key:
                identities[key] = smiles
            else:
                unresolved = True
        resolved = len(identities) == 1 and not unresolved
        key, smiles = next(iter(identities.items())) if resolved else (None, None)
        path, first, _ = entries[0]
        activities = sorted(row['activity_id'] for _, row, _ in entries)
        assays = sorted({row['assay_chembl_id'] for _, row, _ in entries})
        name = first.get('molecule_pref_name') or mid
        rationale = ('Native ChEMBL molecule graph; full key derived without choosing an '
                     'isomer, parent or constituent. No tested-lot identity certification.' if resolved else
                     'Accepted source membership; missing, invalid or conflicting native graphs '
                     'retain an unresolved representation without selecting a replacement.')
        record = {
            'evidence_id': f'chembl:sniff-v1:{did}:{mid}', 'compound_name': name,
            'canonical_smiles': smiles, 'full_key': key,
            'identity_status': 'source_form_mapped' if resolved else 'unresolved',
            'identity_resolution_rationale': rationale,
            'source_id': 'ChEMBL:' + review['version'],
            'source_url': 'https://doi.org/' + decision['doi'],
            'source_locator': f'{did} abstract; molecule {mid}; assays {assays}; activities {activities}',
            'source_snapshot': str(path), 'source_sha256': sha256(path),
            'source_quote': decision['supporting_paraphrase'],
            'source_quote_kind': 'faithful_paraphrase',
            'source_lineage_id': 'doi:' + decision['doi'].lower(), 'lineage_verified': True,
            'lineage_verification_scope': 'Native assay/activity/document/DOI metadata join; '
                                          'not independent primary full-text review.',
            'primary_status': 'reviewed_traceable_secondary',
            'protected_source_ids': ['ChEMBL:' + review['version']],
            'evidence_tier': 'S1', 'evidence_route': 'source_based_chembl_membership',
            'membership_verified': True, 'membership_group': 'allelochemical',
            'membership_assertion': decision['assertion'],
            'membership_rationale': decision['membership_rationale'],
            'source_qualifiers': decision['source_qualifiers'],
            'supporting_context': decision.get('supporting_context', []),
            'source_molecule_id': mid, 'source_document_id': did,
            'source_assay_ids': assays, 'source_activity_ids': activities,
            'source_activities': [row for _, row, _ in entries],
            'source_input_sha256': {str(p): sha256(p) for p, _, _ in entries},
            'original_review_disposition': 'source_membership_review',
            'reviewer': 'Codex source review; not human attestation',
            'review_date': review['review_date'], 'license': review['license'],
            'attribution': review['attribution'],
            'uncertainty': 'Source-designated or inferred membership, not strict P1/P2 evidence. '
                           'Natural/synthetic qualifiers remain explicit; native endpoints and values '
                           'are not normalized into a new efficacy claim. Missing or low responses '
                           'do not filter membership. ChEMBL may contain curation or identity errors.',
        }
        records.append(record)
        audit.append({'evidence_id': record['evidence_id'], 'compound_name': name,
                      'document_id': did, 'doi': decision['doi'], 'molecule_id': mid,
                      'activity_ids': activities, 'assay_ids': assays,
                      'membership_assertion': decision['assertion'],
                      'source_qualifiers': decision['source_qualifiers']})
    return records, audit, inputs, {
        'source_version': review['version'], 'assays_reviewed': len(review['assays']),
        'documents_reviewed': len(documents), 'activities_reviewed': len(seen),
        'source_molecule_ids_reviewed': len(molecules),
        'source_activity_review': context, 'license': review['license'],
        'attribution': review['attribution'],
    }


def run(base, identity_review, output):
    review = json.loads(Path(identity_review).read_text())
    records, audit, inputs, summary = prepare(review)
    return publish(base, records, audit, output, review['review_date'],
                   [identity_review, *inputs], summary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'identity_review', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = run(args.base, args.identity_review, args.output)
    print(json.dumps({k: v for k, v in result.items() if k != 'source_activity_review'}, indent=2))
