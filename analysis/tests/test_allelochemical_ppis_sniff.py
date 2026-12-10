import copy
import json
import sys
import zipfile
from pathlib import Path

import pytest
from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_allelochemical_labels import evidence
from test_allelochemical_ppis import archive, product

from allelochemical_labels import build
from allelochemical_ppis import run as inventory_run
from allelochemical_ppis_sniff import POLICY, candidates, prepare, run
from allelochemical_release import dump, release, verify_products
from allelochemical_source_import import publish
from data_sprint import read_csv, sha256


def fixture(tmp_path):
    formula, cas, names, xml = [tmp_path / f'{s}.zip' for s in ('formula', 'cas', 'names', 'xml')]
    archive(formula, 'formula.txt', ''.join(reg + pc + '0400000\n' for reg, pc in [
        ('00000100001', '000001'), ('00000200002', '000002'),
        ('00000100003', '000003'), ('00000100003', '000004')]))
    archive(cas, 'chemcas.txt', '0000010007782505\n')
    archive(names, 'chemname.txt', ''.join(pc + 'Other Common'.ljust(20) + name.ljust(270) + 'Y\n'
        for pc, name in [('000001', 'Chlorine'), ('000002', 'Plant oil mixture'),
                         ('000003', 'Coingredient A'), ('000004', 'Coingredient B')]))
    with zipfile.ZipFile(xml, 'w') as stream:
        stream.writestr('PPIS-SEC3-ACTIVE-12-07-2026.xml', '<EPAPRODUCTIONINFORMATION>' +
                        ''.join(product(reg) for reg in ['1-1', '2-2', '1-3']) +
                        '</EPAPRODUCTIONINFORMATION>')
    inventory = tmp_path / 'inventory'
    inventory_run(xml, formula, cas, names, inventory)
    key = Chem.MolToInchiKey(Chem.MolFromSmiles('ClCl'))
    review = {'inventory_manifest_sha256': sha256(inventory / 'manifest.json'),
              'xml_basename': xml.name, 'review_date': '2026-12-09', 'snapshots': {},
              'identities': {
                  '000001': {'compound_name': 'Chlorine', 'canonical_smiles': 'ClCl',
                             'full_key': key, 'rationale': 'Synthetic standard chlorine mapping'},
                  '000002': {'compound_name': 'Plant oil mixture', 'scope': 'reference_preparation_only',
                             'canonical_smiles': None, 'full_key': None,
                             'rationale': 'Whole oil mixture does not specify a constituent'},
              }}
    review_path = tmp_path / 'review.json'
    dump(review_path, review)
    return inventory, review, review_path


def test_regulatory_inference_preserves_preparations_and_defers_multi_ingredient_roles(tmp_path):
    inventory, review, _ = fixture(tmp_path)
    rows, _ = candidates(inventory)
    assert {r['pc_code'] for r in rows} == {'000001', '000002'}
    records, audit, context, _ = prepare(inventory, review)
    assert len(records) == len(audit) == len(context) == 1
    assert records[0]['membership_assertion'] == 'inferred'
    assert 'sole listed ingredient' in records[0]['membership_rationale'].lower()
    assert 'pure-compound' in records[0]['membership_rationale']
    assert records[0]['source_registration']['registration'] == '1-1'
    assert context[0]['compound_name'] == 'Plant oil mixture'
    assert not any(r['compound_name'].startswith('Coingredient') for r in records)


def test_known_inorganic_members_keep_targets_with_feature_abstention_only_in_v5(tmp_path):
    inventory, _, review_path = fixture(tmp_path)
    base = tmp_path / 'base'
    prior = [evidence('P1', smiles='CC(=O)O'), evidence('N1', smiles='CCCC')]
    with release(base, []) as dest:
        dump(dest / 'candidate_evidence.json', prior)
    output = tmp_path / 'output'
    result = run(inventory, base, review_path, output)
    verify_products(output)
    assert result['sole_ingredient_pc_codes_reviewed'] == 2
    assert result['accepted_membership_rows'] == 1
    assert result['feature_abstentions'] == result['new_model_1_identities'] == 1
    assert result['training_structures'] == 2 and not result['model_2_changed']
    rows = json.loads((output / 'candidate_evidence.json').read_text())
    assert rows[:len(prior)] == prior
    labels = read_csv(output / 'compound_labels.csv')
    chlorine = next(r for r in labels if r['canonical_smiles'] == 'ClCl')
    assert chlorine['model_1_target'] == '0' and chlorine['feature_status'] == 'unsupported_chemistry'
    metadata = json.loads((output / 'model_1_raw_development_candidate.json').read_text())
    assert chlorine['full_key'] in metadata['feature_abstention_keys']
    assert chlorine['full_key'] not in metadata['training_keys']
    old_policy = json.loads((POLICY.parent / 'allelochemical_classification_policy_v4.json').read_text())
    _, old_labels = build(rows, old_policy)
    assert next(r for r in old_labels if r['full_key'] == chlorine['full_key'])['model_1_target'] is None
    repeat = run(inventory, output, review_path, tmp_path / 'repeat')
    assert repeat['new_evidence_records'] == repeat['new_model_1_identities'] == 0
    # A later source using the generic publisher must retain accepted v5 forms.
    inherited = publish(output, [], [], tmp_path / 'inherited', '2026-12-09', [], {})
    assert inherited['policy_id'] == result['policy_id']
    assert inherited['model_1_classes'] == result['model_1_classes']
    with pytest.raises(ValueError, match='Cannot downgrade'):
        publish(output, [], [], tmp_path / 'downgraded', '2026-12-09', [], {},
                policy_path=POLICY.parent / 'allelochemical_classification_policy_v4.json')


def test_source_revisions_missing_rows_and_constituent_substitution_fail(tmp_path):
    inventory, review, _ = fixture(tmp_path)
    changed = copy.deepcopy(review)
    changed['identities'].pop('000002')
    with pytest.raises(ValueError, match='every sole-ingredient'):
        prepare(inventory, changed)
    changed = copy.deepcopy(review)
    changed['identities']['000002'].update(canonical_smiles='CCO', full_key='invented constituent')
    with pytest.raises(ValueError, match='constituent'):
        prepare(inventory, changed)
    manifest = json.loads((inventory / 'manifest.json').read_text())
    Path(next(iter(manifest['inputs']))).write_bytes(b'altered source')
    with pytest.raises(ValueError, match='raw source hash'):
        prepare(inventory, review)
