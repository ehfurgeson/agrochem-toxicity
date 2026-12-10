import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from toxicity_expansion import DERMAL, INHALATION, ORAL, aggregate, deduplicate, observation


def test_exclusions_and_bounds_never_enter_exact_regression():
    exact = observation(ORAL, 'CCO', 100, 'mg/kg', 'a', '1')
    bound = observation(ORAL, 'CCO', 200, 'mg/kg', 'a', '2', qualifier='>')
    predicted = observation(ORAL, 'CCO', 20, 'mg/kg', 'b', '1', predicted=True)
    mixture = observation(DERMAL, 'CCO', 30, 'mg/kg', 'b', '2', mixture=True)
    bad_unit = observation(INHALATION, 'CCO', 1, 'ppm', 'c', '1')
    invalid = observation(ORAL, 'CCO', float('inf'), 'mg/kg', 'c', '2')
    salt = observation(ORAL, 'CCO.[Na+]', 10, 'mg/kg', 'c', '3')
    accepted, audit = deduplicate([exact, bound, predicted, mixture, bad_unit, invalid, salt])
    assert len(accepted) == 1
    assert len(audit) == 6
    assert bound['status'] == 'censored'
    assert aggregate(accepted)[0]['target'] == 2


def test_copied_aggregate_does_not_overweight_original_values():
    rows = [observation(ORAL, 'CCO', v, 'mg/kg', s, str(i), reference=ref)
            for i, (s, v, ref) in enumerate([
                ('NICE', 100, 'study1'), ('NICE', 1000, 'study2'),
                ('TOXRIC:59', 100.00000001, 'aggregator')])]
    accepted, audit = deduplicate(rows)
    assert len(accepted) == 2
    assert audit[0]['status'] == 'duplicate'
    assert aggregate(accepted)[0]['target'] == pytest.approx(2.5)


def test_different_known_studies_and_exact_forms_stay_distinct():
    rows = [observation(ORAL, s, 100, 'mg/kg', 'a', str(i), study=str(i))
            for i, s in enumerate(['CCO', 'CCO', 'CO'])]
    accepted, _ = deduplicate(rows)
    cohort = aggregate(accepted)
    assert len(accepted) == 3
    assert len(cohort) == 2
    assert all(math.isfinite(r['target']) for r in cohort)


def test_new_bridges_cannot_leak_into_frozen_evaluation():
    from toxicity_expansion_models import expand, protected_training

    frozen = [{'endpoint': ORAL, 'full_key': 'a', 'connectivity': 'C1', 'scaffold': 'S1', 'target': 1,
                   'sources': 'frozen'},
              {'endpoint': ORAL, 'full_key': 'b', 'connectivity': 'C2', 'scaffold': 'S2', 'target': 2,
                   'sources': 'frozen'}]
    additions = [{'endpoint': ORAL, 'full_key': 'bridge', 'connectivity': 'C2', 'scaffold': 'S1',
                      'target': 3, 'sources': 'new'},
                 {'endpoint': ORAL, 'full_key': 'safe', 'connectivity': 'C3', 'scaffold': 'S3',
                      'target': 4, 'sources': 'new'},
                 {**frozen[0], 'target': 9, 'sources': 'new'}]
    wider = expand(frozen, additions)
    assert wider[0]['target'] == frozen[0]['target'] == 1
    assert [wider[i]['full_key'] for i in protected_training(frozen, wider, {'a'})] == ['safe']


def test_toxric_uses_negative_log_moles_and_only_rat_routes(tmp_path):
    from zipfile import ZipFile

    from toxicity_expansion import identity, toxric_rows

    path = tmp_path / 'source.zip'
    with ZipFile(path, 'w') as archive:
        archive.writestr(
            'multiple_endpoint_acute_toxicity_dataset/multiple_endpoint_acute_toxicity_dataset.txt',
            'RTECS_ID,SMILES,rat_oral_LD50,rat_skin_LD50,mouse_oral_LD50\n'
            '1,CCO,3,4,8\n')
    rows = list(toxric_rows(path))
    assert {r['endpoint'] for r in rows} == {ORAL, DERMAL}
    assert rows[0]['value'] == pytest.approx(identity('CCO')['molecular_weight'])
    assert rows[1]['value'] == pytest.approx(identity('CCO')['molecular_weight'] / 10)


def test_xia_import_converts_experimental_values_and_preserves_basis(monkeypatch, tmp_path):
    import toxicity_expansion_sources as sources

    def workbook(path, sheet):
        if path.name == 'Table S1.xlsx':
            return iter([(2, {'PTX_code': 'P1', 'CAS': '64175', 'Chemicals': 'Ethanol'})])
        return iter([(2, {'compound_id': 'P1', 'organism': 'Daphnia_magna',
                          'endpoint': 'IMM', 'bmd50': '1000'}),
                     (3, {'compound_id': 'P1', 'organism': 'Fish',
                          'endpoint': 'IMM', 'bmd50': '100'})])

    monkeypatch.setattr(sources, 'workbook_rows', workbook)
    rows = list(sources.xia_rows(tmp_path, {'cas': {'64175': 'CCO'}}))
    assert len(rows) == 1
    assert rows[0]['value'] == pytest.approx(46.069)
    assert rows[0]['basis'] == 'nominal'
    assert rows[0]['original_unit'] == 'uM'
    assert rows[0]['study'] == '10.1093/etojnl/vgag299'


def test_aquatic_series_remain_separate_and_protect_studies():
    from toxicity_expansion import DAPHNIA
    from toxicity_expansion_aquatic import protect

    records = [observation(DAPHNIA, 'CCO', 10, 'mg/L', 'a', str(i),
                           study=study, basis=basis)
               for i, (study, basis) in enumerate([('one', 'nominal'), ('two', 'nominal'),
                                                   ('one', 'measured')])]
    cohort = aggregate(records)
    assert len(cohort) == 3
    test = [{'full_key': 'x', 'connectivity': 'cx', 'scaffold': 'sx',
             'source_lineage_id': 'one'}]
    train = [{'full_key': 'y', 'connectivity': 'cy', 'scaffold': 'sy',
              'source_lineage_id': 'one'},
             {'full_key': 'z', 'connectivity': 'cz', 'scaffold': 'sx',
              'source_lineage_id': 'two'},
             {'full_key': 'w', 'connectivity': 'cw', 'scaffold': 'sw',
              'source_lineage_id': 'three'}]
    assert [r['full_key'] for r in protect(train, test)] == ['w']
