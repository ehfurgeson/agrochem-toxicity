"""Publish the pure-carvacrol germination arm of Jouini et al. Table 2."""

import argparse
import json
from decimal import Decimal
from pathlib import Path

from allelopathy_plant_review import _identity, _row, _table_number
from data_sprint import sha256
from plant_evidence_release import run as publish
from plant_literature_review import load_acquisition

DOI = '10.3390/molecules25122832'
SNAPSHOT = '42d45bc3610275decc10c5b6867e57f6d10027cb6732b5fb804767918c7265ba'
TABLE = 'molecules-25-02832-t002'
DOSES = ('0.125', '0.250', '0.5', '1')
SPECIES = ('Portulaca oleracea', 'Erigeron canadensis')


def observations(article):
    if article['snapshot_sha256'] != SNAPSHOT:
        raise ValueError('Review the exact version of Jouini et al. before admitting Table 2')
    table = next(item for item in article['tables'] if item['locator'] == TABLE)
    header = tuple(cell['text'] for cell in table['rows'][1]['cells'])
    if header != ('', 'Concentration µL/mL', SPECIES[0], 'Conyza canadensis'):
        raise ValueError('Unexpected germination columns')
    body = [row['cells'] for row in table['rows'] if row['group'] == 'tbody']
    control_index, = [index for index, cells in enumerate(body) if cells[0]['text'] == 'Carvacrol']
    control_row, *treated_rows = body[control_index:]
    if (control_row[1]['text'] != '0 (control)'
            or tuple(cells[0]['text'] for cells in treated_rows) != DOSES):
        raise ValueError('Unexpected treatment or control design')
    methods = 'sec3dot1dot2 and sec3dot2dot2-molecules-25-02832, Petri dish Experiment 1 (2009)'
    identity = _identity('Carvacrol', 'Cc1ccc(C(C)C)cc1O', methods, 'Sigma-Aldrich carvacrol')
    context = 'carvacrol_sealed_wet_filter_paper_25C'
    for cells in treated_rows:
        dose = cells[0]['text']
        for species, native, control in zip(SPECIES, cells[1:], control_row[2:], strict = True):
            value, spread = _table_number(native, '%')
            control_value, _ = _table_number(control, '%')
            if not Decimal(control_value) > 0:
                raise ValueError('Positive same-arm control required')
            yield {
                **_row(SNAPSHOT, DOI, DOI, context, native['locator'], methods, '2026-11-25'),
                **identity, 'plant_species': species, 'endpoint': 'germination_fraction',
                'medium': 'filter paper', 'tissue': 'seed', 'control_basis': 'same_species_water_control',
                'vehicle': 'distilled water in sealed dish', 'duration': '14',
                'dose': dose, 'dose_unit': 'uL/mL', 'dose_basis': 'volume_per_volume',
                'native_value': value, 'native_unit': '%', 'native_qualifier': '=',
                'native_result_text': native['text'], 'native_control_value': control_value,
                'native_control_unit': '%', 'native_control_qualifier': '=',
                'native_control_text': control['text'], 'control_locator': control['locator'],
                'response_basis': 'treated_control_ratio', 'replicate_count': '5',
                'reported_variance': spread, 'variance_kind': 'SE', 'review_decision': 'accept',
                'review_decision_reason': (
                    'Pure standard only; dose is applied volume per nominal water volume, '
                    'not measured aqueous or headspace concentration.'
                ),
            }


def run(acquisition, review_file, output):
    manifest, sources, extracted = load_acquisition(acquisition)
    source, = [row for row in sources if row['snapshot_id'] == SNAPSHOT]
    article, = [row for row in extracted if row['publication_id'] == DOI]
    draft = {
        'sources': [source], 'candidates': list(observations(article)),
        'review_inputs': {'extract_sha256': manifest['products']['extracted_evidence.jsonl'],
                          'builder_sha256': sha256(__file__)},
    }
    with review_file.open('x', encoding = 'utf-8') as stream:
        json.dump(draft, stream, ensure_ascii = False, indent = 2)
        stream.write('\n')
    return publish(review_file, Path(manifest['cache_root']), output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('acquisition', 'review_file', 'output'):
        parser.add_argument(name, type = Path)
    args = parser.parse_args()
    print(json.dumps(run(args.acquisition, args.review_file, args.output), indent = 2))
