"""Build the reviewed juglone and phenolic-acid plant evidence release."""

import argparse
import json
import re
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from data_sprint import sha256
from evidence_release import structure
from plant_evidence_release import run as publish
from plant_literature_review import _native, load_acquisition

FOLIAR = Path(__file__).with_name('resources') / 'plant_juglone_foliar_v1.json'
CALLUS_SNAPSHOT = 'c557bd8e3d66b7e66dc84237ebbb3d656e63461ee227c8983fe0cd8aa6c4e6a1'
CALLUS_DOI = '10.3390/plants8070233'
CALLUS_TABLE = 'plants-08-00233-t003'
CALLUS_STRUCTURES = {
    'Salicylic acid': 'O=C(O)c1ccccc1O',
    'Syringic acid': 'COc1cc(C(=O)O)cc(OC)c1O',
    'Vanillic acid': 'COc1cc(C(=O)O)ccc1O',
    'p-Hydroxybenzoic acid': 'O=C(O)c1ccc(O)cc1',
    'Ferulic acid': '',
    'p-Coumaric acid': '',
}


def _identity(compound, smiles, locator, tested_form):
    identity = structure(smiles) if smiles else {}
    return {
        'native_substance': compound, 'tested_form': tested_form, 'identity_locator': locator,
        'identity_status': 'exact_tested_form' if identity else 'stereochemistry_unresolved',
        'origin_status': 'naturally_occurring_compound_tested_as_commercial_standard',
        'canonical_structure': identity.get('smiles', ''),
        **{field: identity.get(field, '') for field in ('full_key', 'connectivity', 'scaffold')},
    }


def _row(snapshot, study, citation, context, locator, methods, reviewed_at):
    return {
        'raw_record_id': f'{snapshot}:{locator}', 'snapshot_id': snapshot,
        'source_locator': locator, 'source_study_id': study, 'source_lineage_id': study,
        'assay_id': context, 'assay_context_id': context, 'result_slot': locator,
        'primary_snapshot_id': snapshot, 'primary_citation': citation,
        'primary_locator': f'{locator} | methods {methods}', 'evidence_class': 'measured',
        'response_availability': 'observed', 'dose_basis': 'molar', 'duration_unit': 'd',
        'reviewer': 'Codex primary-source review', 'reviewed_at': reviewed_at,
    }


def foliar_rows(review):
    methods = 'pp. 261–262, Plant materials / Preparation / Herbicidal treatment'
    identity = _identity('Juglone', 'O=C1C=CC(=O)c2c(O)cccc21', methods, 'Sigma juglone, 95%')
    for species in review['root_increment_cm']:
        prefix = f"p. 265/Table 1/{species['label']}/root length"
        control, control_qualifier, _ = _native(species['control'], 'cm')
        for dose, text in zip(review['doses_mm'], species['treatments'], strict = True):
            locator = f'{prefix}/{dose} mM'
            value, qualifier, spread = _native(text, 'cm')
            if not (value and control):
                raise ValueError(f'Unparseable foliar result or control: {locator}')
            mortality = dose == species.get('mortality_dose_mm')
            yield {
                **_row(review['sha256'], 'topal-juglone-2007', review['citation'],
                       'foliar_turf_root_increment', locator, methods, review['reviewed_at']),
                **identity, 'plant_species': species['species'], 'cultivar': species.get('cultivar', ''),
                'endpoint': 'root_length', 'tissue': 'root', 'medium': 'sterilized_turf',
                'control_basis': 'same_species_vehicle_control', 'vehicle': '0.01% Tween-20 in water',
                'duration': '11', 'dose': dose, 'dose_unit': 'mM', 'native_value': value,
                'native_qualifier': qualifier, 'native_unit': 'cm', 'native_result_text': text,
                'native_control_value': control, 'native_control_qualifier': control_qualifier,
                'native_control_unit': 'cm', 'native_control_text': species['control'],
                'control_locator': f'{prefix}/control', 'response_basis': 'treated_control_ratio',
                'replicate_count': '3', 'reported_variance': spread,
                'variance_kind': 'SE' if spread else '',
                'review_decision': 'quarantine' if mortality else 'accept',
                'review_decision_reason': (
                    'Authors report plants killed; displayed zero is not an independent root increment.'
                    if mortality else 'Reported mean root increments compared within species and vehicle.'
                ),
            }


def _table_number(cell, unit):
    value, qualifier, spread = _native(re.sub(r'\s+[a-z]+$', '', cell['text']), unit)
    if not value or qualifier != '=':
        raise ValueError(f"Expected an exact reported mean at {cell['locator']}")
    return value, spread


def callus_rows(article, reviewed_at):
    if article['snapshot_sha256'] != CALLUS_SNAPSHOT:
        raise ValueError('The callus paper changed; re-review the native table before publishing')
    table = next(table for table in article['tables'] if table['locator'] == CALLUS_TABLE)
    header, _, *body, control_row = [row['cells'] for row in table['rows']]
    species = [cell['text'] for cell in header[2:]]
    if species != ['Portulaca oleracea', 'Chenopodium album', 'Pinellia ternata'] or (
        len(body) != 18 or control_row[0]['text'] != 'Control'
    ):
        raise ValueError('Unexpected Table 3 grid')
    controls = control_row[2::2]
    methods = 'sec4-plants-08-00233 §§4.1, 4.5'
    for position, cells in enumerate(body):
        if position % 3 == 0:
            compound = cells[0]['text']
            cells = cells[1:]
        dose = {'10−5': '0.00001', '10−3': '0.001', '10−2': '0.01'}[cells[0]['text']]
        identity = _identity(compound, CALLUS_STRUCTURES[compound], methods,
                             'named free-acid phenolic standard')
        for name, control, absolute, percent in zip(
            species, controls, cells[1::2], cells[2::2], strict = True,
        ):
            value, spread = _table_number(percent, '%')
            native_mean, _ = _table_number(absolute, 'mg')
            control_mean, _ = _table_number(control, 'mg')
            percent_from_means = 100 * Decimal(native_mean) / Decimal(control_mean)
            reported = Decimal(value)
            holds = []
            if not identity['canonical_structure']:
                holds.append('Tested alkene stereochemistry is not specified.')
            if abs(reported - percent_from_means) > Decimal('0.5'):
                holds.append('Printed percent differs from the paired fresh-weight means by >0.5 pp.')
            yield {
                **_row(CALLUS_SNAPSHOT, CALLUS_DOI, CALLUS_DOI, 'callus_ms_agar_fresh_weight',
                       percent['locator'], f"{methods} | reported mg {absolute['locator']}", reviewed_at),
                **identity, 'plant_species': name, 'endpoint': 'fresh_biomass', 'tissue': 'callus',
                'medium': 'murashige_skoog_agar', 'control_basis': 'same_species_unsupplemented_control',
                'vehicle': 'MS medium with 1 mg/L 2,4-D in all groups', 'duration': '40', 'dose': dose,
                'dose_unit': 'M', 'native_value': value, 'native_qualifier': '=', 'native_unit': '%',
                'native_result_text': percent['text'], 'native_control_value': control_mean,
                'native_control_qualifier': '=', 'native_control_unit': 'mg',
                'native_control_text': control['text'], 'control_locator': control['locator'],
                'response_basis': 'percent_control', 'replicate_count': '3', 'reported_variance': spread,
                'variance_kind': 'SD',
                'direction': (
                    'decrease' if reported < 100 else 'increase' if reported > 100 else 'unchanged'
                ),
                'review_decision': 'quarantine' if holds else 'accept',
                'review_decision_reason': ' '.join(holds) or 'Table 3 percent of same-species callus control.',
            }


def run(acquisition, pdf, review_file, output):
    acquisition, pdf, review_file, output = (Path(path).resolve() for path in (
        acquisition, pdf, review_file, output,
    ))
    manifest, sources, extracted = load_acquisition(acquisition)
    foliar = json.loads(FOLIAR.read_bytes())
    if sha256(pdf) != foliar['sha256']:
        raise ValueError('Juglone PDF does not match the reviewed transcription')
    root = pdf.parent
    cached_source = next(source for source in sources if source['snapshot_id'] == CALLUS_SNAPSHOT)
    cache = Path(manifest['cache_root'])
    sources = [
        {**cached_source, 'path': (cache / cached_source['path']).relative_to(root).as_posix()},
        {
            'snapshot_id': foliar['sha256'], 'source_database': 'institutional_repository',
            'release': 'Phyton 46(2), 2007', 'status': 'retrieved', 'path': pdf.name,
            'sha256': foliar['sha256'], 'url': foliar['source_url'],
            'retrieved_at': datetime.fromtimestamp(pdf.stat().st_mtime, UTC).isoformat(),
            'access_status': 'public_repository_pdf',
        },
    ]
    article = next(article for article in extracted if article['publication_id'] == CALLUS_DOI)
    candidates = [*foliar_rows(foliar), *callus_rows(article, foliar['reviewed_at'])]
    with review_file.open('x', encoding = 'utf-8') as stream:
        json.dump({
            'sources': sources, 'candidates': candidates,
            'review_inputs': {
                'extracted_evidence_sha256': manifest['products']['extracted_evidence.jsonl'],
                'foliar_transcription_sha256': sha256(FOLIAR),
                'builder_sha256': sha256(Path(__file__)),
            },
        }, stream, ensure_ascii = False, indent = 2)
        stream.write('\n')
    return publish(review_file, root, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for argument in ('acquisition', 'pdf', 'review_file', 'output'):
        parser.add_argument(argument, type = Path)
    args = parser.parse_args()
    print(json.dumps(run(args.acquisition, args.pdf, args.review_file, args.output), indent = 2))
