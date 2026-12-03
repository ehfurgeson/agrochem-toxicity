import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_additions import grounded, identity_reason, prepare, support, verify_bundle
from allelochemical_labels import build
from allelochemical_reconcile import POLICY, words
from data_sprint import sha256
from structure import structure_features


def fixture(tier='B_primary_origin_plant_effect'):
    origin = {'claim_id': 'G1', 'paper_id': 'PMC1', 'in_scope': True, 'evidence_level': 'primary',
              'quote': 'Ethanol was detected in the plant.', 'source_locator': 'p1'}
    effect = {'paper_id': 'PMC1', 'observation_id': 'O1', 'preparation_type': 'pure_compound',
              'recipient_species': 'Lactuca sativa', 'effect_direction': 'inhibition',
              'endpoint': 'root IC50', 'native_value': '1.00 ± 0.02', 'unit': 'mM',
              'quote': 'Ethanol inhibited root growth.', 'source_locator': 'p2', 'dose': '',
              'duration': '24h', 'vehicle': '', 'control': '', 'qualifier': '=',
              'replication': '3', 'uncertainty': 'SD', 'notes': ''}
    compound = {'name': 'ethanol', 'tier': tier, 'identity': {'entity_kind': 'individual_compound',
                'pubchem': {'name': 'ethanol', 'smiles': 'CCO',
                            'inchikey': structure_features('CCO')['structure_inchikey']}},
                'origins': [origin], 'effects': [effect]}
    root = ET.fromstring('<article><p>Ethanol was detected in the plant.</p>'
                         '<p>Ethanol inhibited root growth.</p></article>')
    source = {'article_type': 'research-article', 'root': root,
              'text': words(' '.join(root.itertext())), 'doi': '10.fixture/study',
              'snapshot': Path('/does/not/exist'), 'source_xml_sha256': 'fixture'}
    return compound, {'PMC1': source}


def test_tier_b_can_supply_positive_potency_without_percent_conversion(tmp_path):
    compound, sources = fixture()
    source = tmp_path / 'source.xml'
    source.write_text(ET.tostring(sources['PMC1']['root'], encoding='unicode'))
    sources['PMC1'].update(snapshot=source, source_xml_sha256=sha256(source))
    records, audit = prepare([compound], sources, '2026-12-02')
    assert records[1]['evidence_tier'] == 'P2'
    assert records[1]['response_quantity'] == 'inhibitory_potency'
    assert records[1]['native_value'] == '1.00 ± 0.02'
    assert 'normalized_inhibition' not in records[1]
    assert records[1]['source_lineage_id'] == records[0]['source_lineage_id']
    _, targets = build(records, json.loads(POLICY.read_text()))
    assert targets[0]['model_1_target'] == targets[0]['model_2_target'] == 1
    assert audit[0]['primary_origin_claims'] == 1


def test_null_effect_is_not_negative_and_still_protects_original_study():
    compound, sources = fixture()
    compound['effects'][0].update(effect_direction='null', native_value='')
    records, _ = prepare([compound], sources, '2026-12-02')
    assert records[1]['evidence_tier'] == 'U'
    assert records[1]['lineage_verified']
    assert not any(r.get('tested_low_reviewed') for r in records)


def test_missing_or_ambiguous_identity_is_held_even_for_tier_a():
    compound, sources = fixture('A_primary_origin_plant_inhibition')
    compound['identity']['pubchem'] = None
    assert identity_reason(compound)[1] == 'missing_exact_structure'
    records, _ = prepare([compound], sources, '2026-12-02')
    assert all(r.get('policy_hold_reason') == 'missing_exact_structure' for r in records)
    assert all(r['scope_admission'] != 'accepted_scoped_claim' for r in records)
    compound['name'] = 'camphor'
    smiles = 'CC1(C2CCC1(C(=O)C2)C)C'
    compound['identity']['pubchem'] = {'name': 'camphor', 'smiles': smiles,
                                      'inchikey': structure_features(smiles)['structure_inchikey']}
    assert identity_reason(compound)[1] == 'unresolved_source_stereochemistry'


def test_nonplant_and_conflicting_evidence_cannot_create_positive():
    compound, _ = fixture()
    effect = compound['effects'][0]
    effect['recipient_species'] = 'Fusarium solani'
    assert support(effect)[0] is None
    effect['recipient_species'] = 'Lactuca sativa'
    effect['notes'] = 'Conflicts with another statement in the source.'
    assert support(effect)[0] is None


def test_table_quote_can_retain_nonadjacent_headers_but_not_unmentioned_values():
    root = ET.fromstring('<article><table-wrap id="T1"><table><tr><th>Roots (AMR)</th></tr>'
                        '<tr><td>1-Hexanol</td><td>8.23</td></tr></table></table-wrap></article>')
    source = {'root': root, 'text': words(' '.join(root.itertext()))}
    assert grounded({'quote': '1-Hexanol 8.23 | Roots (AMR)', 'source_locator': 'T1/row[2]'}, source)
    assert not grounded({'quote': '1-Hexanol 99.99 | Roots (AMR)', 'source_locator': 'T1/row[2]'}, source)


def test_hash_mismatch_fails_before_any_adoption(tmp_path):
    (tmp_path / 'provenance').mkdir()
    (tmp_path / 'record').write_text('changed')
    (tmp_path / 'provenance/hashes.json').write_text(json.dumps({'files': [
        {'path': 'record', 'sha256': 'wrong'}]}))
    with pytest.raises(ValueError, match='hash mismatch'):
        verify_bundle(tmp_path)


def test_missing_extracted_duration_does_not_discard_supported_controlled_inhibition():
    compound, _ = fixture()
    effect = compound['effects'][0]
    effect.update(endpoint='root length', native_value='8.32', unit='cm', dose='8 mg/L',
                  duration='', control='1% DMSO control', uncertainty='SE; n=5',
                  quote='Root length was inhibited relative to the control.')
    tier, rationale = support(effect)
    assert tier == 'P2'
    assert 'missing duration remains unknown' in rationale
    assert effect['duration'] == ''
