import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_labels import build
from evidence_release import structure

POLICY = Path(__file__).resolve().parents[1] / 'resources/allelochemical_classification_policy_v2.json'


def ascertain(records, *args):
    for record in records:
        record['positive_search'] = {'terms': ['fixture'], 'databases': ['reviewed repository'],
            'date': '2026-12-02', 'identifiers': [record['full_key']],
            'review_outcome': 'no_qualifying_positive_found', 'uncertainty': 'conditional'}


def row(tier, **changes):
    return {'evidence_id': tier, 'evidence_tier': tier, 'evidence_route': tier,
            'full_key': structure('CCO')['full_key'], 'canonical_smiles': 'CCO',
            'compound_name': 'Ethanol', 'identity_status': 'exact_form_verified',
            'source_id': 'reviewed source', 'source_locator': 'Table 1',
            'reviewer': 'fixture', 'review_date': '2026-12-02',
            'primary_status': 'reviewed_primary', **changes}


def test_confirmed_scope_is_not_blanket_hold_or_automatic_label():
    policy = json.loads(POLICY.read_text())
    ledger, targets = build([row('U', canonical_smiles=None,
                                identity_status='reviewed_provider_only',
                                scope_admission='accepted_scoped_claim',
                                disposition_reason='Reviewed provider transcription only')], policy)
    assert ledger[0]['policy_disposition'] == 'retained_scope'
    assert targets[0]['model_1_target'] is targets[0]['model_2_target'] is None


def test_original_hold_is_preserved_even_with_scope_admission():
    ledger, targets = build([row('U', original_review_disposition='Held',
                                scope_admission='accepted_scoped_claim')], json.loads(POLICY.read_text()))
    assert ledger[0]['policy_disposition'] == 'held'
    assert ledger[0]['disposition_reason'] == 'historical_hold_or_exclusion'
    assert targets[0]['model_1_target'] is None


def test_salt_identity_label_is_distinct_from_model_feature_support(tmp_path):
    smiles = 'C[N+](C)(C)CCO.[Cl-]'
    key = structure(smiles)['full_key']
    source = tmp_path / 'corpus'
    source.write_text('reviewed')
    records = [row('N1', full_key=key, canonical_smiles=smiles, commercial_status_supported=True)]
    ascertain(records, '2026-12-02', [source])
    _, targets = build(records, json.loads(POLICY.read_text()))
    assert targets[0]['model_1_target'] == 0
    assert targets[0]['feature_status'] == 'multicomponent'
    assert targets[0]['full_key'] == key  # No salt stripping or parent substitution.
