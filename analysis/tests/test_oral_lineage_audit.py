import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_screening_oral_evidence import oral_release

from data_sprint import sha256, write_csv
from oral_lineage_audit import describe, run
from screening_oral_evidence import load_ice_records
from sprint_report import verify_bundle


def test_several_provider_labels_and_bounds_do_not_become_independent_studies(tmp_path):
    source, _, key = oral_release(tmp_path)
    records, _ = load_ice_records(source, {key})
    records.append({**records[0], 'source_locator': 'Data!row3', 'source_record_id': 'b',
                    'provider_reference': 'another provider catalogue', 'qualifier': '>',
                    'value': '2000'})
    cohort = [{'full_key': key, 'target_log10_mg_kg': '2.99', 'source_record_ids': '["a"]'}]
    cells, compounds, refs, _, summary = describe(cohort, records)
    assert summary['verified_source_cells'] == 2
    assert summary['exact_cells'] == 1
    assert summary['censored_cells'] == 1
    assert len(refs) == 2
    assert summary['verified_primary_studies'] == 0
    assert summary['independent_study_count'] is None
    assert summary['structures_with_multiple_provider_labels'] == 1
    assert compounds[0]['exact_max_mg_kg'] == 980
    assert compounds[0]['independent_study_count'] is None
    assert cells[1]['qualifier'] == '>'


def test_charged_source_structure_remains_a_form_review_not_an_automatic_exclusion(tmp_path):
    source, _, key = oral_release(tmp_path, SMILES='C[N+](C)(C)C')
    records, _ = load_ice_records(source, {key})
    cohort = [{'full_key': key, 'target_log10_mg_kg': '2.99', 'source_record_ids': '["a"]'}]
    cases = [{'full_key': key, 'both_models_high_ld50': True, 'observed_bin': 0}]
    selected = [{'full_key': key, 'observed_bin': 0, 'policy': 'forest'}]
    _, compounds, _, queue, summary = describe(cohort, records, cases, selected)
    assert compounds[0]['charged_source_structure'] is True
    assert summary['frozen_structures'] == 1
    assert summary['source_review_compounds'] == 1
    assert 'both_models_high_observed_low' in queue[0]['review_reasons']
    assert queue[0]['queue_status'] == 'source_verification_only_not_screening_nomination'


def test_duplicate_cells_or_missing_frozen_support_fail(tmp_path):
    source, _, key = oral_release(tmp_path)
    records, _ = load_ice_records(source, {key})
    cohort = [{'full_key': key, 'target_log10_mg_kg': '2.99', 'source_record_ids': '["a"]'}]
    with pytest.raises(ValueError, match='Duplicate native source'):
        describe(cohort, [*records, *records])
    with pytest.raises(ValueError, match='exact provider'):
        describe(cohort, [])
    cohort[0]['source_record_ids'] = '["unmapped-record"]'
    with pytest.raises(ValueError, match='record IDs are missing'):
        describe(cohort, records)


def test_workflow_binds_original_workbook_and_rejects_changed_outcomes(tmp_path):
    source, _, key = oral_release(tmp_path)
    cohort_release, agreement = tmp_path / 'cohort', tmp_path / 'agreement'
    observed = math.log10(980)
    cohort = [{'full_key': key, 'target_log10_mg_kg': observed, 'source_record_ids': '["a"]'}]
    cases = [{'full_key': key, 'observed_log10_mg_kg': observed,
              'both_models_high_ld50': True, 'observed_bin': 0}]
    selections = [{'full_key': key, 'observed_bin': 0, 'policy': 'forest'}]
    for folder, products in [(cohort_release, {'frozen_A_compounds.csv': cohort}),
                             (agreement, {'cases.csv': cases, 'selected_review.csv': selections})]:
        folder.mkdir()
        for name, rows in products.items():
            write_csv(folder / name, rows, list(rows[0]))
        (folder / 'manifest.json').write_text(json.dumps({
            'status': 'oral_only_exploratory', 'inputs': {},
            'products': {name: sha256(folder / name) for name in products},
        }))
    output = tmp_path / 'output'
    assert run(cohort_release, source, agreement, output)['source_review_compounds'] == 1
    assert verify_bundle(output)['independent_study_count'] is None
    with pytest.raises(FileExistsError):
        run(cohort_release, source, agreement, output)
    cases[0]['observed_log10_mg_kg'] = 9
    path = agreement / 'cases.csv'
    write_csv(path, cases, list(cases[0]))
    manifest_path = agreement / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    manifest['products']['cases.csv'] = sha256(path)
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='outcomes differ'):
        run(cohort_release, source, agreement, tmp_path / 'other-output')
