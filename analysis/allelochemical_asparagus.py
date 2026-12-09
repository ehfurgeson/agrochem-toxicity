"""Review exact-form P1 designations in the pinned asparagus review XML."""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from allelochemical_labels import build
from allelochemical_reconcile import POLICY, designation_identity_reason
from allelochemical_release import dump, release, table
from data_sprint import sha256
from structure import structure_features

DOI = '10.3390/biology15070537'
TABLE = 'biology-15-00537-t001'


def text(element):
    return ' '.join(''.join(element.itertext()).split())


def inspect_source(path):
    root = ET.parse(path).getroot()
    doi = root.find('front/article-meta/article-id[@pub-id-type="doi"]')
    if doi is None or doi.text != DOI:
        raise ValueError('Unexpected review DOI')
    tables = root.findall(f'.//table-wrap[@id="{TABLE}"]')
    if len(tables) != 1:
        raise ValueError('Missing or ambiguous designation table')
    source_table = tables[0]
    headers = [text(x) for x in source_table.findall('.//thead/tr/th')]
    if headers != ['Autotoxic Substance', 'Mechanism of Action', 'Reference']:
        raise ValueError('Unexpected designation table headers')
    candidates = []
    for i, row in enumerate(source_table.findall('.//tbody/tr'), 1):
        cells = row.findall('td')
        if len(cells) != 3:
            raise ValueError('Unexpected designation table row')
        candidates.append({'source_record_id': f'{TABLE}:row-{i}',
            'source_compound_name': text(cells[0]), 'mechanism_native': text(cells[1]),
            'mechanism_reference_ids': [x.get('rid') for x in cells[2].iter('xref')],
            'review_status': 'CANDIDATE_NOT_TRAINING'})
    return root, candidates


def reviewed_records(root, candidates, review, source):
    if review['source_sha256'] != sha256(source):
        raise ValueError('Review source hash mismatch')
    by_id = {r['source_record_id']: r for r in candidates}
    for row in review['records']:
        candidate = by_id[row['source_record_id']]
        if (candidate['source_compound_name'] != row['source_compound_name'] or
                row['evidence_tier'] != 'P1' or
                row.get('explicit_allelochemical_designation') is not True or
                row['primary_status'] != 'reviewed_traceable_secondary'):
            raise ValueError('Unsupported exact source designation')
        sections = root.findall(f'.//sec[@id="{row["designation_section_id"]}"]')
        if len(sections) != 1:
            raise ValueError('Missing or ambiguous reviewed section')
        passage = text(sections[0])
        feature = structure_features(row['canonical_smiles'])
        if (feature['structure_status'] != 'valid' or
                feature['structure_inchikey'] != row['full_key'] or
                not designation_identity_reason(row['compound_name'], row['canonical_smiles'], passage)):
            raise ValueError('Unresolved exact source identity')
        ref_id = row['primary_reference_id']
        refs = root.findall(f'.//ref[@id="{ref_id}"]')
        linked = {x.get('rid') for x in sections[0].iter('xref')}
        if (len(refs) != 1 or ref_id not in linked or
                refs[0].findtext('.//pub-id[@pub-id-type="doi"]') != row['primary_reference_doi']):
            raise ValueError('Unverified primary reference lineage')
        identity_path = row['identity_crosscheck_snapshot']
        if identity_path not in review['snapshots']:
            raise ValueError('Unpinned identity snapshot')
        properties = json.loads(Path(identity_path).read_text())['PropertyTable']['Properties']
        if len(properties) != 1 or properties[0]['InChIKey'] != row['full_key']:
            raise ValueError('Independent exact identity disagreement')
        if (row['source_snapshot'] != str(source) or row['source_sha256'] != review['source_sha256'] or
                row['source_lineage_id'] != 'doi:' + row['primary_reference_doi'] or
                not row.get('identity_rationale') or not row.get('designation_rationale')):
            raise ValueError('Incomplete reviewed provenance')
    return review['records']


def run(source, evidence, review_path, output):
    source, evidence, review_path = map(Path, (source, evidence, review_path))
    review = json.loads(review_path.read_text())
    inputs = [source, evidence, review_path, POLICY]
    for snapshot, digest in review['snapshots'].items():
        if sha256(snapshot) != digest:
            raise ValueError('Supporting snapshot hash mismatch')
        inputs.append(Path(snapshot))
    root, candidates = inspect_source(source)
    accepted = reviewed_records(root, candidates, review, source)
    combined = json.loads(evidence.read_text()) + accepted
    ledger, _ = build(combined, json.loads(POLICY.read_text()))
    accepted_ids = {r['evidence_id'] for r in accepted}
    if any(r['policy_disposition'] != 'supported' for r in ledger if r['evidence_id'] in accepted_ids):
        raise ValueError('New designation fails existing policy')
    with release(output, inputs) as dest:
        table(dest / 'designation_candidates.csv', candidates)
        dump(dest / 'reviewed_source_records.json', accepted)
        dump(dest / 'candidate_evidence.json', combined)
        dump(dest / 'summary.json', {'designation_candidates': len(candidates),
             'reviewed_p1_records': len(accepted), 'training_promotion': 'NOT_EVALUATED',
             'scope': 'Exact reviewed P1 designation only; no new primary experimental/P2 claim. '
                      'Old evidence and identity holds preserved without modification.'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'evidence', 'review', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.source, args.evidence, args.review, args.output)
