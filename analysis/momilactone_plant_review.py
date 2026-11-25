"""Publish the single-compound fixed-window contrasts in Quan et al. Table 3."""

import argparse
import json
from decimal import Decimal
from pathlib import Path

from allelopathy_plant_review import _identity, _row
from data_sprint import sha256
from plant_evidence_release import run as publish
from plant_literature_review import load_acquisition

DOI = '10.3390/plants8060159'
SNAPSHOT = '23ed47e0e19dedfa727c75c97fc72fdc9cb489462ad3a453411ae643726762e6'
TABLE = 'plants-08-00159-t003'
METHODS = '§§4.1–4.3, 4.5 and Figures 1–2'
IDENTITIES = {
    'MA': ('Momilactone A', 'C[C@]1(CC[C@@H]2C(=C[C@@H]3[C@@H]4[C@@]2(CCC(=O)[C@@]4(C(=O)O3)C)C)C1)C=C',
           'PubChem CID 162644', 'MPHXYQVSOFGNEN-JGHPTVLTSA-N'),
    'MB': ('Momilactone B', 'C1C[C@]2(OC[C@]31[C@@]1([H])[C@@](OC(=O)[C@]12C)([H])C=C1C[C@](C)(C=C)CC[C@@]31[H])O',
           'LIPID MAPS LMPR0104080013', 'SONPFFIKLYCKOY-WJMILYJBSA-N'),
    'ME': ('Momilactone E (orizaterpenoid)', '', 'Figure 1', ''),
    '7KS': ('7-Ketostigmasterol', 'CC[C@H](/C=C/[C@@H](C)[C@H]1CC[C@@H]2[C@@]1(CC[C@H]3[C@H]2C(=O)C=C4[C@@]3(CC[C@@H](C4)O)C)C)C(C)C',
            'PubChem CID 12044013', 'UKMCCFHULJHJNS-RVFLFKIDSA-N'),
    'pHA': ('4-Hydroxybenzoic acid', 'O=C(O)c1ccc(O)cc1', 'PubChem CID 135', 'FJKROLUGYXJWQN-UHFFFAOYSA-N'),
}
SPECIES = ('Lactuca sativa', 'Echinochloa crus-galli', 'Solidago altissima')
ENDPOINTS = {'GR': ('germination_fraction', 'seed'), 'RL': ('root_length', 'root'),
             'SL': ('shoot_length', 'shoot')}
DOSES = {'MA': 400, 'MB': 400, 'MAB': 400, 'ME': 1000, '7KS': 1000, 'ME-7KS': 1000, 'pHA': 1000}


def observations(article):
    if article['snapshot_sha256'] != SNAPSHOT:
        raise ValueError('Expected the reviewed Quan et al. snapshot')
    table, = [item for item in article['tables'] if item['locator'] == TABLE]
    header, endpoints, control, *body = [row['cells'] for row in table['rows']]
    if ([c['text'] for c in header] != ['Sample', 'Concentration (µg/mL)', 'L. sativa',
                                      'E. crus-galli', 'S. altissima']
            or tuple(c['text'] for c in endpoints) != ('GR', 'RL', 'SL', 'GR', 'RL', 'SL', 'GR')
            or [c['text'] for c in control[:2]] != ['Methanol', '']
            or [c[0]['text'] for c in body] != list(DOSES)):
        raise ValueError('Unexpected Table 3 treatment or control layout')
    by_column = (SPECIES[0],) * 3 + (SPECIES[1],) * 3 + (SPECIES[2],)
    for label, *cells in body:
        abbreviation = label['text']
        concentration = DOSES[abbreviation]
        if abbreviation in {'MA', 'ME'} and cells.pop(0)['text'] != str(concentration):
            raise ValueError('Unexpected start of a merged concentration cell')
        if abbreviation not in IDENTITIES:
            continue
        name, smiles, registry, key = IDENTITIES[abbreviation]
        tested_form = 'named free-acid positive control' if abbreviation == 'pHA' else 'rice-husk isolate'
        identity = _identity(name, smiles, f'{METHODS}; {registry}', tested_form)
        if identity['full_key'] != key:
            raise ValueError(f'Identity mismatch for {name}')
        if tested_form == 'rice-husk isolate':
            identity['origin_status'] = 'isolated_from_reported_natural_source'
        for species, column, native, baseline in zip(by_column, endpoints, cells, control[2:], strict = True):
            text = native['text']
            if text == 'nd':
                continue
            endpoint, tissue = ENDPOINTS[column['text']]
            lettuce = species == SPECIES[0]
            medium = 'filter paper' if lettuce else 'filter paper on agar'
            context = 'quan_rice_husk_filter_paper' if lettuce else 'quan_rice_husk_agar_backed_filter_paper'
            sign = -1 if text.startswith('+') else 1
            inhibition = sign * Decimal(text)
            if not -100 <= inhibition <= 100:
                raise ValueError(f'Unexpected signed percent: {native["locator"]}')
            yield {
                **_row(SNAPSHOT, DOI, DOI, context, native['locator'], METHODS, '2026-11-25'),
                **identity, 'plant_species': species, 'endpoint': endpoint, 'medium': medium, 'tissue': tissue,
                'control_basis': 'same_species_vehicle_control', 'vehicle': 'evaporated methanol, water rewetting',
                'duration': '8', 'dose': str(Decimal(concentration) * Decimal('0.2')).removesuffix('.0'),
                'dose_unit': 'ug/disc', 'dose_basis': 'mass_per_disc', 'native_unit': '%',
                'native_value': str(inhibition), 'native_qualifier': '=', 'native_result_text': text,
                'native_control_text': baseline['text'], 'control_locator': baseline['locator'],
                'response_basis': 'percent_inhibition',
                'replicate_count': '3', 'review_decision': 'accept' if key else 'quarantine',
                'review_decision_reason': (
                    'Matched within-species vehicle; nominal load from 0.2 mL of stock per disc; '
                    'table reports no row-level dispersion.' if key else 'Exact tested stereochemical form unresolved.'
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
