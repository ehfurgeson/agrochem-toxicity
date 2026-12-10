"""Inspect Sukhoverkov Dataset 1 and integrate explicitly reviewed exact forms."""

import argparse
import copy
import json
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

from allelochemical_labels import build
from allelochemical_reconcile import POLICY, ascertain
from allelochemical_release import dump, release, table
from data_sprint import sha256
from evidence_release import structure
from structure import structure_features

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
SOURCE = 'doi:10.1039/D1RA00914A:dataset-1'
HEADERS = {'A': 'Name', 'B': 'Mode of action', 'E': 'CAS RN', 'H': 'SMILES',
           'I': 'IUPAC Name', 'J': 'Chemical Formula'}


def cas_valid(value):
    if not re.fullmatch(r'\d{2,7}-\d{2}-\d', value):
        return False
    digits = value.replace('-', '')
    return sum(i * int(c) for i, c in enumerate(reversed(digits[:-1]), 1)) % 10 == int(digits[-1])


def dataset_one(path):
    """Read only literal identity fields from Data, never descriptor formulas.

    The workbook has repeated descriptor headers, summary rows, charts, cached
    formulas and embedded structure images. None are chemical identity inputs.
    """
    with zipfile.ZipFile(path) as archive:
        if sum(i.file_size for i in archive.infolist()) > 60_000_000:
            raise ValueError('Oversized source workbook')
        shared = [''.join(t.text or '' for t in item.iter(f"{{{NS['m']}}}t")) for item in
                  ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('m:si', NS)]
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        sheets = [s for s in book.findall('m:sheets/m:sheet', NS) if s.get('name') == 'Data']
        if len(sheets) != 1:
            raise ValueError('Dataset 1 Data sheet required')
        rid = sheets[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        rels = {r.get('Id'): r.get('Target') for r in
                ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        target = rels[rid]
        member = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/' + target)
        if not member.startswith('xl/') or '..' in member.split('/'):
            raise ValueError('Unsafe source worksheet relationship')
        rows, headers = [], {}
        for row in ET.fromstring(archive.read(member)).findall('m:sheetData/m:row', NS):
            number, values = int(row.get('r')), {}
            for cell in row.findall('m:c', NS):
                column = re.sub(r'\d', '', cell.get('r'))
                if column not in HEADERS:
                    continue
                if cell.find('m:f', NS) is not None or cell.get('t') == 'e':
                    raise ValueError('Identity fields must be literal, error-free source values')
                value = cell.find('m:v', NS)
                text = value.text or '' if value is not None else ''
                if cell.get('t') == 's':
                    text = shared[int(text)]
                elif cell.get('t') == 'inlineStr':
                    text = ''.join(t.text or '' for t in cell.findall('.//m:t', NS))
                if text:
                    values[column] = text.strip()
            if number == 2:
                headers = values
            if number >= 6 and values:
                rows.append({'source_row': number, **{HEADERS[k]: values.get(k, '') for k in HEADERS}})
        if headers != HEADERS:
            raise ValueError('Unexpected Dataset 1 identity headers')
        if len({r['source_row'] for r in rows}) != len(rows):
            raise ValueError('Duplicate source rows')
        return rows


def inspect(rows, baseline):
    _, targets = build(baseline, json.loads(POLICY.read_text()))
    existing = {r['full_key']: r for r in targets}
    result = []
    for row in rows:
        mol = Chem.MolFromSmiles(row['SMILES']) if row['SMILES'] else None
        identity = structure(row['SMILES'])
        feature = structure_features(row['SMILES'])
        key = identity.get('full_key')
        result.append({**row, 'full_key': key, 'identity_status': identity.get('identity_status'),
                       'feature_status': feature['structure_status'],
                       'cas_valid': cas_valid(row['CAS RN']),
                       'formula_agrees': mol is not None and rdMolDescriptors.CalcMolFormula(mol) == row['Chemical Formula'],
                       'unassigned_stereo': mol is not None and any(str(s.specified) == 'Unspecified'
                                                                  for s in Chem.FindPotentialStereo(mol)),
                       'baseline_model_1_target': existing.get(key, {}).get('model_1_target'),
                       'existing_evidence_identity': key in existing,
                       'connectivity_overlap': bool(key) and any(k[:14] == key[:14] for k in existing),
                       'scaffold': feature['scaffold'],
                       'review_status': 'CANDIDATE_NOT_TRAINING'})
    return result


def integrate(candidates, baseline, review, workbook, reviewed_at, corpus):
    if review['source_sha256'] != sha256(workbook) or review['source_id'] != SOURCE:
        raise ValueError('Reviewed source snapshot mismatch')
    by_row = {r['source_row']: r for r in candidates}
    decisions = review['compounds']
    if len({r['source_row'] for r in decisions}) != len(decisions):
        raise ValueError('Duplicate reviewed source rows')
    additions, audit = [], []
    for decision in decisions:
        row = by_row[decision['source_row']]
        if any(row[field] != decision[field] for field in ('Name', 'CAS RN', 'SMILES', 'full_key')):
            raise ValueError('Reviewed identity differs from literal source')
        if not all(decision.get(k) for k in ('identity_rationale', 'commercial_rationale')):
            raise ValueError('Record-specific scientific review required')
        if (not row['formula_agrees'] or not row['cas_valid'] or row['unassigned_stereo'] or
                row['feature_status'] != 'valid'):
            raise ValueError('Reviewed candidate fails identity/feature gate')
        key = row['full_key']
        check = decision['identity_crosscheck']
        snapshot = Path(check['snapshot'])
        if sha256(snapshot) != check['sha256']:
            raise ValueError('Identity crosscheck hash mismatch')
        properties = json.loads(snapshot.read_text())['PropertyTable']['Properties']
        if (len(properties) != 1 or properties[0]['CID'] != check['pubchem_cid'] or
                properties[0]['InChIKey'] != key or
                properties[0]['MolecularFormula'] != row['Chemical Formula']):
            raise ValueError('CAS crosscheck disagrees with exact source form')
        additions.append({'evidence_id': f'sukhoverkov:dataset1:row{row["source_row"]}',
            'compound_name': row['Name'], 'canonical_smiles': row['SMILES'], 'full_key': key,
            'source_id': SOURCE, 'source_locator': f'Dataset 1, Data!A{row["source_row"]}:J{row["source_row"]}',
            'source_snapshot': str(Path(workbook).resolve()), 'source_sha256': sha256(workbook),
            'source_cas_number': row['CAS RN'], 'source_formula': row['Chemical Formula'],
            'identity_crosscheck': check,
            'source_moa': row['Mode of action'], 'source_lineage_id': None,
            'lineage_verified': False, 'protected_source_ids': [SOURCE],
            'evidence_tier': 'N1', 'evidence_route': 'reviewed_commercial_reference_exact_form',
            'primary_status': 'reviewed_traceable_secondary', 'identity_status': 'exact_form_verified',
            'commercial_status_supported': True, 'original_review_disposition': 'source-reviewed',
            'reviewer': 'Codex source review; not a human attestation', 'review_date': reviewed_at,
            'identity_rationale': decision['identity_rationale'],
            'commercial_rationale': decision['commercial_rationale'],
            'uncertainty': 'Published historical commercial-reference status, not current registration, '
                           'synthetic origin, plant efficacy or safety. Source depictions are not '
                           'independent spectral re-identification.'})
        audit.append({'source_row': row['source_row'], 'full_key': key, 'compound_name': row['Name'],
                      'disposition': 'EXISTING_COMPOUND_NEW_EVIDENCE' if row['existing_evidence_identity']
                                     else 'NEW_ELIGIBLE_COMPOUND'})
    ids = [r['evidence_id'] for r in baseline + additions]
    if len(ids) != len(set(ids)):
        raise ValueError('Evidence already integrated or duplicate evidence IDs')
    # Ascertain new comparators against the combined corpus without rewriting old reviews.
    working = copy.deepcopy(baseline + additions)
    ascertain(working, reviewed_at, corpus)
    new_ids = {r['evidence_id'] for r in additions}
    return baseline + [r for r in working if r['evidence_id'] in new_ids], audit


def run(workbook, evidence, output, review_path=None, reviewed_at=None):
    workbook, evidence = Path(workbook), Path(evidence)
    baseline = json.loads(evidence.read_text())
    candidates = inspect(dataset_one(workbook), baseline)
    inputs = [workbook, evidence, POLICY]
    accepted, audit = baseline, []
    if review_path:
        inputs.append(Path(review_path))
        if not reviewed_at:
            raise ValueError('Review date required')
        review = json.loads(Path(review_path).read_text())
        if review.get('publication_snapshot'):
            publication = Path(review['publication_snapshot'])
            if sha256(publication) != review['publication_sha256']:
                raise ValueError('Commercial publication hash mismatch')
            inputs.append(publication)
        inputs.extend(Path(r['identity_crosscheck']['snapshot']) for r in review['compounds'])
        accepted, audit = integrate(candidates, baseline, review,
                                    workbook, reviewed_at, inputs)
    with release(output, inputs) as dest:
        table(dest / 'commercial_candidates.csv', candidates)
        table(dest / 'review_audit.csv', audit, ['source_row', 'full_key', 'compound_name', 'disposition'])
        dump(dest / 'candidate_evidence.json', accepted)
        dump(dest / 'source_summary.json', {
            'source_id': SOURCE, 'raw_records': len(candidates),
            'unique_names': len({r['Name'] for r in candidates}),
            'unique_full_keys': len({r['full_key'] for r in candidates if r['full_key']}),
            'feature_status': dict(Counter(r['feature_status'] for r in candidates)),
            'reviewed_records': len(audit), 'new_evidence_identities': sum(
                r['disposition'] == 'NEW_ELIGIBLE_COMPOUND' for r in audit),
            'license': 'CC BY 3.0; Sukhoverkov et al., RSC Advances 2021, DOI 10.1039/D1RA00914A',
            'training_membership_policy': 'ALL_SCIENTIFICALLY_ELIGIBLE_RECORDS_REGARDLESS_OF_MODEL_SCORES',
            'model_qualification': 'SEPARATE_FROM_DATA_ACCEPTANCE_NOT_EVALUATED_HERE'})
    return candidates


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('workbook', 'evidence', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--reviewed-at')
    args = parser.parse_args()
    run(args.workbook, args.evidence, args.output, args.review, args.reviewed_at)
