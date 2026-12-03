"""Review the vanillic and p-anisic acid root assays in PMC9414375 Tables 5 and 9."""

import argparse
import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

from data_sprint import sha256
from evidence_release import structure

PAPER = 'PMC9414375.1'
DOI = '10.3390/toxins14080561'
SOURCE = Path('provenance/source_xml/PMC9414375.xml')
SOURCE_SHA256 = '6ff09fd4230b7559b9a6408a286d4a3aa0b9497e28c1a415168427c1c11d4240'
TABLES = {
    'toxins-14-00561-t005': 'Digitaria sanguinalis',
    'toxins-14-00561-t009': 'Eleusine indica',
}
COMPOUNDS = {
    'Vanillic acid': ('COc1cc(C(=O)O)ccc1O', 'WKOLLVMJNQIZCI-UHFFFAOYSA-N'),
    'p-Anisic acid': ('COc1ccc(C(=O)O)cc1', 'ZEYHEAKUIGZSGI-UHFFFAOYSA-N'),
}
DOSES = ('0.00', '100', '200', '400', '800', '1600')
CELL = re.compile(r'([0-9.]+)\s*±\s*([0-9.]+)\s*[A-Za-z]+\s*\(([0-9.]+)\)')


def cell_text(element):
    return ' '.join(''.join(element.itertext()).split())


def measurement(text):
    match = CELL.fullmatch(text)
    if match is None:
        raise ValueError(f'Unexpected root-length cell: {text}')
    return match.groups()


def review(snapshot_root, reviewed_at):
    path = snapshot_root / SOURCE
    if sha256(path) != SOURCE_SHA256:
        raise ValueError(f'Source hash mismatch: {PAPER}')
    article = ElementTree.parse(path).getroot()
    source = {
        'snapshot_id': PAPER, 'source_database': 'PMC', 'release': PAPER,
        'retrieved_at': '2026-12-02T23:18:55.429306+00:00', 'status': 'retrieved',
        'path': SOURCE.as_posix(), 'sha256': SOURCE_SHA256,
        'url': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9414375/',
        'access_status': 'CC BY 4.0',
    }
    common = {
        'snapshot_id': PAPER, 'primary_snapshot_id': PAPER, 'primary_citation': f'doi:{DOI}',
        'source_study_id': DOI, 'source_lineage_id': DOI, 'evidence_class': 'measured',
        'endpoint': 'root_length', 'tissue': 'root', 'medium': 'filter paper',
        'vehicle': 'distilled water', 'control_basis': '0 uM distilled water, same species and assay',
        'duration': '7', 'duration_unit': 'd', 'dose_unit': 'uM', 'dose_basis': 'molar',
        'response_availability': 'observed', 'response_basis': 'treated_control_ratio',
        'native_unit': 'cm', 'native_control_unit': 'cm',
        'native_qualifier': '=', 'native_control_qualifier': '=',
        'replicate_count': '4', 'variance_kind': 'standard_error',
        'identity_status': 'exact_tested_form',
        'identity_locator': 'Sections 5.4–5.6 and named single-compound table row',
        'reviewer': 'Codex source review', 'reviewed_at': reviewed_at.isoformat(),
        'review_decision': 'accept',
        'review_decision_reason': ('Verified single-compound treatment, native means and matched '
                                   'water control against the source table and Sections 5.4–5.7.'),
    }
    candidates = []
    for table_id, species in TABLES.items():
        table = article.find(f'.//table-wrap[@id="{table_id}"]/table')
        if table is None or tuple(cell_text(c) for c in table.findall('./thead/tr')[-1]) != DOSES:
            raise ValueError(f'Unexpected dose header: {table_id}')
        rows = {cell_text(row[0]): [cell_text(cell) for cell in row[1:]]
                for row in table.findall('./tbody/tr')}
        for compound, (smiles, key) in COMPOUNDS.items():
            identity = structure(smiles)
            if identity['identity_status'] != 'valid' or identity['full_key'] != key:
                raise ValueError(f'Exact structure mismatch: {compound}')
            control, *treatments = rows[compound]
            control_mean, _, _ = measurement(control)
            control_locator = f'{table_id}, {compound}, 0.00 uM'
            for dose, text in zip(DOSES[1:], treatments, strict=True):
                mean, error, reported_percent = measurement(text)
                inhibition = 100 * (1 - Decimal(mean) / Decimal(control_mean))
                if abs(inhibition - Decimal(reported_percent)) > Decimal('0.02'):
                    raise ValueError(f'Inhibition disagrees with means: {table_id}, {compound}, {dose}')
                locator = f'{table_id}, {compound}, {dose} uM'
                slot = f'{table_id}:{key}:{dose}'
                candidates.append({
                    **common, 'raw_record_id': f'{PAPER}:{slot}', 'result_slot': slot,
                    'assay_id': table_id, 'assay_context_id': table_id, 'plant_species': species,
                    'source_locator': locator, 'primary_locator': locator, 'dose': dose,
                    'native_substance': compound, 'tested_form': f'{compound}, individual commercial standard',
                    'full_key': key, 'connectivity': identity['connectivity'], 'scaffold': identity['scaffold'],
                    'canonical_structure': identity['smiles'], 'native_value': mean,
                    'native_control_value': control_mean, 'native_result_text': text,
                    'native_control_text': control, 'control_locator': control_locator,
                    'reported_variance': error,
                })
    return {'sources': [source], 'candidates': candidates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot_root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--reviewed-at', type=date.fromisoformat, required=True)
    args = parser.parse_args()
    result = review(args.snapshot_root, args.reviewed_at)
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
