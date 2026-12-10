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


def test_toxref_never_substitutes_maternal_or_no_effect_levels(tmp_path):
    import csv

    from toxicity_expansion_sources import toxref_rows

    common = {'study_type': 'DEV', 'species': 'rat', 'admin_route': 'Oral',
              'calc_pod_type': 'LOAEL', 'toxval_effect_list': 'developmental malformation-bone',
              'toxval_study_source_id': 'studyid1_Fetal_Fetal_MF_developmental',
              'dsstox_substance_id': 'D1', 'mg_kg_day_value': '10', 'qualifier': '=',
              'study_citation': 'study', 'study_id': '1'}
    rows = [common, {**common, 'calc_pod_type': 'NOAEL'},
            {**common, 'toxval_study_source_id': 'studyid1_Adult_F0_F'},
            {**common, 'toxval_effect_list': 'fetal body weight decrease'},
            {**common, 'species': 'rabbit', 'qualifier': '>'}]
    path = tmp_path / 'pod.csv'
    with path.open('w') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(common))
        writer.writeheader()
        writer.writerows(rows)
    result = list(toxref_rows(path, {'dtxsid': {'D1': 'CCO'}}))
    assert len(result) == 2
    assert result[0]['endpoint'] == 'rat_fetal_malformation_loel'
    assert result[1]['endpoint'] == 'rabbit_fetal_malformation_loel'
    assert result[1]['status'] == 'censored'


def test_toxval_respects_four_hour_duration_and_mass_concentration(tmp_path):
    import csv
    import gzip
    import json

    from toxicity_expansion_sources import toxval_rows

    raw = {'STUDY_TYPE': 'acute', 'QC_STATUS': 'pass'}
    row = {'test_species': 'Rat', 'endpoint': 'LC50', 'test_route': 'inhalation',
           'source_record_json': json.dumps({'toxval': raw}), 'value': '100', 'unit': 'mg/m3',
           'exposure_duration': '4', 'exposure_duration_unit': 'hours',
           'original_compound_id': 'D1', 'source_table': 'test', 'source_locator': '1',
           'qualifier': '=', 'citation': 'study', 'source_url': '', 'source_study_id': 's1',
           'measurement_type': 'experimental', 'source_record_id': '1'}
    with gzip.open(tmp_path / 'toxval_observations_all.csv.gz', 'wt') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(row))
        writer.writeheader()
        writer.writerows([row, {**row, 'exposure_duration': '1'},
                          {**row, 'measurement_type': 'predicted'}])
    result = list(toxval_rows(tmp_path, {'dtxsid': {'D1': 'CCO'}}))
    assert len(result) == 2
    assert result[0]['value'] == pytest.approx(.1)
    assert result[0]['status'] == 'exact'
    assert result[1]['status'] == 'excluded'


def test_envirotox_requires_immobilization_and_does_not_desalt_or_guess_basis(monkeypatch):
    import toxicity_expansion_sources as sources

    def workbook(path, sheet):
        if sheet == 'substance':
            return iter([(2, {'CAS': '1', 'Canonical SMILES': 'CCO'})])
        common = {'CAS': '1', 'original CAS': '1', 'Latin name': 'Daphnia magna',
                  'Test statistic': 'EC50', 'Duration (hours)': '48', 'Effect': 'Immobile',
                  'Effect value': '>100', 'Unit': 'ug/L', 'Source': 'original study'}
        return iter(enumerate([common, {**common, 'Effect': 'Mortality'},
                               {**common, 'original CAS': 'different salt'}], 2))

    monkeypatch.setattr(sources, 'workbook_rows', workbook)
    result = list(sources.envirotox_rows('source.xlsx'))
    assert len(result) == 2
    assert result[0]['value'] == pytest.approx(.1)
    assert result[0]['status'] == 'censored'
    assert result[0]['basis'] == 'unknown'
    assert result[1]['status'] == 'excluded'


def test_pubchem_cache_retains_experimental_annotations_and_excludes_predictions(tmp_path):
    import json

    from toxicity_expansion_sources import pubchem_rows

    folder = tmp_path / '702'
    folder.mkdir()
    (folder / 'properties.json').write_text(json.dumps({
        'PropertyTable': {'Properties': [{'SMILES': 'CCO'}]}}))
    information = [{'Value': {'StringWithMarkup': [{'String': text}]}} for text in [
        'LD50 Rat oral 100 mg/kg', 'Predicted LD50 Rat oral 10 mg/kg',
        'LD50 Mouse oral 50 mg/kg']]
    (folder / 'toxicity.json').write_text(json.dumps({
        'Record': {'RecordTitle': 'Ethanol', 'Section': [
            {'TOCHeading': 'Toxicity', 'Information': information}]}}))
    rows = list(pubchem_rows(tmp_path))
    assert len(rows) == 2
    assert rows[0]['status'] == 'exact'
    assert rows[0]['value'] == 100
    assert rows[1]['status'] == 'excluded'


def test_known_toxref_copies_and_unresolved_secondary_overlap_do_not_add_votes():
    from toxicity_expansion import DAPHNIA

    nice = observation('rat_fetal_malformation_loel', 'CCO', 10, 'mg/kg/day', 'NICE:dart', '1',
                       reference='ToxRefDB v2 , ID =  10')
    toxref = observation('rat_fetal_malformation_loel', 'CCO', 10, 'mg/kg/day', 'ToxRefDB:3.0', '2',
                         study='toxref:10', reference='Full original citation')
    primary = observation(DAPHNIA, 'CO', 1, 'mg/L', 'ECOTOX', '3',
                          study='original', basis='nominal')
    secondary = observation(DAPHNIA, 'CO', 1, 'mg/L', 'EnviroTox:2.0', '4',
                            study='unmatched citation', basis='unknown')
    accepted, audit = deduplicate([nice, toxref, primary, secondary])
    assert len(accepted) == 2
    assert len(audit) == 2
    assert audit[1]['reason'] == 'unresolved_secondary_overlap_same_value'
