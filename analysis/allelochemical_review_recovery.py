"""Resolve source-unavailable review holds against existing pinned primary tables."""

import json
import math
import re
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

from allelochemical_release import verify_products
from data_sprint import read_csv, sha256
from evidence_release import structure
from plant_evidence_release import _normalize
from plant_literature_review import _native

DOI = '10.3390/ijms13055406'


def verify_cell(observation, root):
    """Check location, native means/SD, controls, concentration and species."""
    match = re.fullmatch(r'FLAV2012:T([12]):R(\d+):C([1-6])', observation['observation_id'])
    if not match:
        raise ValueError('Invalid flavonoid source-cell identifier')
    table_number, row_number, column = map(int, match.groups())
    table_id = f't{table_number}-ijms-13-05406'
    table = root.find(f".//table-wrap[@id='{table_id}']")
    if table is None:
        raise ValueError('Missing primary table')
    rows = table.findall('.//tbody/tr')
    if not 1 <= row_number < len(rows):
        raise ValueError('Source row outside primary table')
    cells = [' '.join(''.join(c.itertext()).split()) for c in rows[row_number]]
    controls = [' '.join(''.join(c.itertext()).split()) for c in rows[0]]
    # HTML sub/superscript extraction inserts spaces (OCH 3, 2 S);
    # ignoring whitespace preserves all positional and stereo tokens.
    if ''.join(cells[0].split()) != ''.join(observation['source_name'].split()):
        raise ValueError('Primary compound name disagrees with transcription')
    raw, control = cells[column], controls[column]
    value, qualifier, sd = _native(raw, observation['unit'])
    control_value, control_qualifier, control_sd = _native(control, observation['unit'])
    if qualifier != '=' or control_qualifier != '=':
        raise ValueError('Unexpected missing/censored flavonoid primary cell')
    for actual, expected in [(value, observation['mean']), (sd, observation['sd']),
                             (control_value, observation['control_mean']),
                             (control_sd, observation['control_sd'])]:
        if not math.isclose(float(actual), float(expected), abs_tol=1e-9):
            raise ValueError('Primary native mean or SD differs from transcription')
    expected_species = 'Raphanus sativus' if column <= 3 else 'Lepidium sativum'
    expected_dose = (1, 10, 100)[(column - 1) % 3]
    expected_endpoint = 'germinated_seed_count' if table_number == 1 else 'radicle_length'
    if (observation['species'] != expected_species or observation['endpoint'] != expected_endpoint
            or float(observation['concentration_uM']) != expected_dose
            or float(observation['observation_hours']) != 120):
        raise ValueError('Primary assay context differs from transcription')
    # Numeric quantities and source significance must agree despite formatting.
    if raw.count('*') != observation['raw'].count('*'):
        raise ValueError('Primary significance marks differ from transcription')
    germination = expected_endpoint == 'germinated_seed_count'
    scale = Decimal(100) / Decimal(observation['seeds_per_dish']) if germination else Decimal(1)
    error, calculated, _, _ = _normalize({
        'native_value': str(Decimal(value) * scale), 'native_qualifier': '=',
        'native_unit': '%' if germination else observation['unit'],
        'endpoint': 'germination_fraction' if germination else 'root_length',
        'response_basis': 'treated_control_ratio', 'direction': '',
        'native_control_value': str(Decimal(control_value) * scale),
        'native_control_unit': '%' if germination else observation['unit'],
        'native_control_qualifier': '=', 'control_locator': f'{table_id}/control/column[{column}]',
    })
    interpretation_issue = ''
    if germination and (Decimal(value) > Decimal(observation['seeds_per_dish']) or
                        Decimal(control_value) > Decimal(observation['seeds_per_dish'])):
        # The published source itself can exceed its stated seed count. Verify
        # its arithmetic for transcription only; do not admit this as a valid
        # germination measurement or silently cap it at 100%.
        calculated = float(100 * (Decimal(control_value) - Decimal(value)) / Decimal(control_value))
        error = ''
        interpretation_issue = 'Published germination mean exceeds the stated seeds per dish'
    if error or not math.isclose(calculated, float(observation['derived_inhibition_percent']), abs_tol=1e-6):
        raise ValueError('Preserved mean-ratio quantity differs from verified native cells')
    return {'primary_locator': f'{table_id}/tbody/row[{row_number + 1}]/cell[{column + 1}]',
            'native_result_text': raw, 'native_control_text': control,
            'source_name': cells[0], 'native_value': value, 'native_control_value': control_value,
            'reported_sd': sd, 'native_qualifier': qualifier,
            'reported_significance': '*' * raw.count('*'),
            'interpretation_issue': interpretation_issue}


def recover_flavonoids(directory, xml_path, adopted_reviews, occurrence, reviewed_at, reviewer):
    """Preserve old Held decisions and create a separately evidenced resolution."""
    directory, xml_path = Path(directory), Path(xml_path)
    for part in ('transcription-v1', 'analysis-v2'):
        verify_products(directory / part)
    root = ET.fromstring(xml_path.read_bytes())
    if root.findtext(".//article-id[@pub-id-type='doi']") != DOI:
        raise ValueError('Wrong flavonoid primary publication')
    identity_rows = read_csv(directory / 'analysis-v2/compounds.csv')
    identities = {r['compound_id']: structure(r['smiles']) for r in identity_rows}
    observations = read_csv(directory / 'transcription-v1/observations.csv')
    records, native_audit, resolutions = [], [], []
    by_observation = {}
    natural_keys = set(occurrence)
    digest = sha256(xml_path)
    for observation in observations:
        cell = verify_cell(observation, root)
        identity = identities[observation['compound_id']]
        if identity.get('identity_status') != 'valid':
            raise ValueError('Historical flavonoid identity is not a supported exact structure')
        key = identity['full_key']
        # Use the preserved historical mean-ratio quantity only after matching
        # both native cells. No frozen high/low label or 40% threshold is used.
        inhibition = float(observation['derived_inhibition_percent'])
        record = {
            'evidence_id': 'primary-recovered:' + observation['observation_id'],
            'full_key': key, 'canonical_smiles': identity['smiles'],
            'compound_name': observation['source_name'], 'source_id': DOI,
            'source_locator': cell['primary_locator'] + '; methods 3.1–3.3 and 3.5',
            'source_snapshot': str(xml_path.resolve()), 'source_sha256': digest,
            'source_lineage_id': DOI, 'lineage_verified': True,
            'identity_status': 'exact_form_verified', 'primary_status': 'reviewed_primary',
            'reviewer': reviewer, 'review_date': reviewed_at,
            'original_review_disposition': 'Source-unavailable hold resolved for native transcription',
            'scope_admission': 'accepted_scoped_claim',
            'evidence_tier': 'U', 'evidence_route': 'primary_table_transcription_recovered',
            'native_value': observation['mean'], 'native_unit': observation['unit'],
            'native_qualifier': '=', 'native_result_text': cell['native_result_text'],
            'native_control_value': observation['control_mean'],
            'native_control_text': cell['native_control_text'],
            'reported_variance': observation['sd'], 'variance_kind': 'SD',
            'plant_species': observation['species'], 'endpoint': observation['endpoint'],
            'dose': observation['concentration_uM'], 'dose_basis': 'micromolar nominal solution',
            'duration': '120 h', 'control_basis': 'water; 0.5% acetone control checked in source methods',
            'normalized_inhibition': inhibition, 'response_quantity': 'percent_inhibition',
            'replicate_count': observation['n_pet_dishes'], 'source_record_json': observation,
            'uncertainty': 'Native mean/SD and context verified against primary XML. SD is not SE. '
                           'Supplier lot and isolation provenance for each compound are unreported. '
                           'No natural occurrence inferred from generic flavonoid class membership.',
        }
        if key in natural_keys:
            record['natural_occurrence_supported'] = True
            record['natural_occurrence_evidence_ids'] = occurrence[key]
            if inhibition > 0 and cell['reported_significance']:
                record.update(evidence_tier='P2', evidence_route='recovered_primary_significant_inhibition',
                              experimental_inhibition_supported=True,
                              support_rationale='Source Table 2 reports t-test significance versus control; '
                                                'native means, SD and source context verified. No 40% cutoff.')
            elif inhibition <= 20:
                record.update(evidence_tier='N3', evidence_route='recovered_primary_context_specific_low',
                              tested_low_reviewed=True)
            elif inhibition > 0:
                record.update(evidence_tier='P3', evidence_route='recovered_primary_uncertain_decrease',
                              reported_inhibition=True)
        if cell['interpretation_issue']:
            record.update(evidence_tier='U', evidence_route='published_count_context_conflict',
                          disposition_reason=cell['interpretation_issue'] +
                          '; native transcription retained, biological interpretation held')
        records.append(record)
        by_observation[observation['observation_id']] = (record, observation)
        native_audit.append({'observation_id': observation['observation_id'], 'full_key': key,
                             'compound_name': observation['source_name'], **cell,
                             'transcription_status': 'verified_against_primary_table',
                             'classification_route': record['evidence_tier'],
                             'source_sha256': digest})
    for review in adopted_reviews:
        original = json.loads(review['original_record_json'])
        if review['decision'] != 'Held' or original.get('source') != 'Flavonoids2012':
            continue
        item = by_observation.get(original['observation_id'])
        resolution = {'review_id': review['review_id'], 'original_decision': review['decision'],
                      'full_key': review['full_key'], 'observation_id': original['observation_id'],
                      'source_id': DOI, 'source_sha256': digest,
                      'effective_disposition': 'held', 'reason': 'Primary cell could not be matched',
                      'reviewer': reviewer, 'review_date': reviewed_at}
        if item:
            record, observation = item
            matches = (record['full_key'] == original['full_key'] and
                       original['plant_species'] == observation['species'] and
                       original['endpoint'] == observation['endpoint'] and
                       float(original['dose']) == float(observation['concentration_uM']) and
                       math.isclose(float(original['signed_inhibition_percent']),
                                    float(observation['derived_inhibition_percent']), abs_tol=1e-6))
            if matches:
                resolution.update(effective_disposition='accepted_scoped_claim',
                                  evidence_id=record['evidence_id'],
                                  reason='Original missing-source hold resolved: exact native/control '
                                         'primary cells, species, endpoint, dose, duration, full key '
                                         'and preserved mean-ratio quantity agree. This resolves '
                                         'transcription, not unreported isolation or natural occurrence.')
                if record.get('disposition_reason'):
                    resolution.update(effective_disposition='held',
                                      reason='Missing-source issue resolved, but a concrete source-context '
                                             'problem remains: ' + record['disposition_reason'])
            else:
                resolution['reason'] = 'Primary table/transcription and frozen review row disagree'
        resolutions.append(resolution)
    return records, native_audit, resolutions, [
        xml_path, directory / 'transcription-v1/manifest.json', directory / 'analysis-v2/manifest.json',
        directory / 'transcription-v1/observations.csv', directory / 'analysis-v2/compounds.csv']
