import json

from evidence_release import structure
from plant_response_benchmarks import SPECIES_POLICY, evaluate, membership, metrics, panel
from plant_task_inventory import POLICY


def test_cross_task_comparison_preserves_protected_axes_and_unsupported_specialist():
    rows = []
    for index, smiles in enumerate(('c1ccccc1', 'c1ccncc1', 'C1CCCCC1', 'C1CCOC1')):
        identity = structure(smiles)
        for species in ('Lepidium sativum', 'Raphanus sativus'):
            for dose, value in [('0.01', -5), ('0.1', 40)]:
                rows.append({
                    **identity, 'canonical_structure': smiles, 'disposition': 'accepted',
                    'evidence_class': 'measured', 'endpoint': 'root_length', 'medium': 'filter paper',
                    'dose_basis': 'molar', 'dose_unit': 'mM', 'dose': dose, 'duration': '5',
                    'duration_unit': 'd', 'normalized_qualifier': '=', 'plant_species': species,
                    'normalized_inhibition_percent': value, 'source_lineage_id': f'paper-{index // 2}',
                    'observation_id': f'{index}-{species}-{dose}', 'tissue': 'radicle',
                })
    policy = json.loads(POLICY.read_text())
    rows = panel(rows, policy, 'filter paper', 'growth')
    assert {(r['axis_dose'], r['hours']) for r in rows} == {(10, 120), (100, 120)}
    assert panel(rows, policy, 'filter paper', 'growth', 'mass_per_volume') == []
    species_policy = json.loads(SPECIES_POLICY.read_text())
    assignments, statuses, counts = membership(rows, 2, species_policy)
    assert membership(list(reversed(rows)), 2, species_policy) == (assignments, statuses, counts)
    assert set(statuses.values()) == {'assigned'}
    for protocol, axes in {'joint': ('source_lineage_id', 'chemical_group'),
                           'leave_species_out': ('plant_species',)}.items():
        members = [r for r in assignments if r['protocol'] == protocol]
        for axis in axes:
            assert {r[axis] for r in members if r['fold'] == 0}.isdisjoint(
                {r[axis] for r in members if r['fold'] == 1},
            )
    predictions = evaluate(rows, assignments)
    assert len(predictions) == 4 * len(rows)
    assert any(r['observed'] == -5 for r in predictions)
    species_out = [r for r in predictions if r['protocol'] == 'leave_species_out']
    assert all(r['specialist'] is None and r['shared_context'] is not None for r in species_out)
    _, deltas = metrics(predictions)
    assert all(r['inference'] == 'specialist_unsupported' for r in deltas
               if r['protocol'] == 'leave_species_out')
    alias = dict(rows[0], observation_id='cultivated-alias',
                 plant_species='Raphanus raphanistrum subsp. sativus')
    reassigned, _, _ = membership([*rows, alias], 2, species_policy)
    held_radishes = [r for r in reassigned if r['protocol'] == 'leave_species_out'
                     and r['plant_species'].startswith('Raphanus')]
    assert len({r['fold'] for r in held_radishes}) == 1
