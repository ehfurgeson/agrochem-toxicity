"""Publish fixed-duration germination means from Angelini et al. (2003)."""

import argparse
import json
import re
from datetime import UTC, datetime
from pathlib import Path

from allelopathy_plant_review import _identity, _row
from data_sprint import sha256
from plant_evidence_release import run as publish

REVIEW = Path(__file__).with_name('resources') / 'plant_angelini_germination_v1.json'
ASSAY = 'angelini-pure-monoterpene-germination'


def _parse(text):
    match = re.fullmatch(r'(\d+(?:\.\d+)?)(?: [a-z]+)? \((\d+(?:\.\d+)?)\)', text)
    if not match:
        raise ValueError(f'Unexpected native mean and SE: {text}')
    return match.groups()


def observations(review):
    methods = 'p. 6159, Weed and Crop Germination Bioassays; p. 6162 Table 5/6 footnote a'
    doi, snapshot = review['doi'], review['sha256']
    for panel in review['panels']:
        species = panel['species']
        prefix = f"p. 6162/Table {panel['table']}/{species}/Germination (%)"
        control, _ = _parse(panel['control'])
        context = 'lettuce-constant-20C' if species == 'Lactuca sativa' else 'alternating-20-30C'
        for (compound, smiles), text in zip(review['compounds'].items(), panel['germination'],
                                            strict = True):
            locator = f'{prefix}/{compound}'
            value, spread = _parse(text)
            yield {
                **_row(snapshot, doi, doi, context, locator, methods, review['reviewed_at']),
                **_identity(compound, smiles, methods, 'single pure compound'),
                'assay_id': ASSAY, 'plant_species': species,
                'endpoint': 'germination_fraction', 'tissue': 'seed', 'medium': 'filter paper',
                'dose_basis': 'mass_per_volume', 'dose': '250', 'dose_unit': 'mg/L',
                'duration': '15', 'vehicle': 'Tween 20 100 mg/L in water',
                'control_basis': 'same_species_vehicle_control', 'response_basis': 'treated_control_ratio',
                'native_value': value, 'native_unit': '%', 'native_qualifier': '=',
                'native_result_text': text, 'native_control_value': control, 'native_control_unit': '%',
                'native_control_qualifier': '=', 'native_control_text': panel['control'],
                'control_locator': f'{prefix}/Tween 20', 'reported_variance': spread,
                'variance_kind': 'SE', 'replicate_count': '5',
                'review_decision': 'accept' if smiles else 'quarantine',
                'review_decision_reason': ('Germination excludes abnormal seedlings; 15-day window.'
                                           if smiles else 'The paper does not resolve borneol stereochemistry.'),
            }


def run(pdf, review_file, output):
    pdf = pdf.resolve()
    review = json.loads(REVIEW.read_bytes())
    if sha256(pdf) != review['sha256']:
        raise ValueError('Expected Angelini PDF matching the reviewed transcription')
    snapshot = {
        'snapshot_id': review['sha256'], 'source_database': 'university_public_copy',
        'release': 'J. Agric. Food Chem. 51(21) 6158–6164', 'status': 'retrieved',
        'path': pdf.name, 'sha256': review['sha256'], 'url': review['url'],
        'retrieved_at': datetime.fromtimestamp(pdf.stat().st_mtime, UTC).isoformat(),
        'access_status': 'public_university_copy',
    }
    draft = {
        'sources': [snapshot], 'candidates': list(observations(review)),
        'review_inputs': {'transcription_sha256': sha256(REVIEW), 'builder_sha256': sha256(__file__)},
    }
    with review_file.open('x', encoding = 'utf-8') as stream:
        json.dump(draft, stream, ensure_ascii = False, indent = 2)
        stream.write('\n')
    return publish(review_file, pdf.parent, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('pdf', 'review_file', 'output'):
        parser.add_argument(name, type = Path)
    args = parser.parse_args()
    print(json.dumps(run(args.pdf, args.review_file, args.output), indent = 2))
