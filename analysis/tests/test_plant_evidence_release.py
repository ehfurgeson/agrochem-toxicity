import json
import sys
from hashlib import sha256
from pathlib import Path

import polars as pl
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plant_evidence_release import run
from sprint_report import verify_bundle


def test_strict_release_requires_acceptance_and_preserves_native_signed_values(tmp_path, reviewed):
    review, draft = reviewed
    empty = run(review, tmp_path, tmp_path / 'strict-empty', strict=True)
    assert empty['accepted_rows'] == 0
    for row in draft['candidates']:
        if row['raw_record_id'] in {'stimulus', 'low'}:
            row.update(review_decision='accept', review_decision_reason='Explicit fixture review')
    review.write_text(json.dumps(draft))
    release = tmp_path / 'strict'
    result = run(review, tmp_path, release, strict=True)
    assert result['policy_version'] == 'plant-evidence-v2-explicit-acceptance'
    accepted = pl.read_parquet(release / 'plant_measurements.parquet').to_dicts()
    assert {r['normalized_inhibition_percent'] for r in accepted} == {0., -10.}
    assert {r['native_value'] for r in accepted} == {'0', '10'}
    assert all(r['review_decision'] == 'accept' for r in accepted)


@pytest.fixture
def reviewed(tmp_path):
    common = {
        'snapshot_id': 'primary', 'source_study_id': 'study', 'source_lineage_id': 'paper',
        'assay_id': 'assay', 'assay_context_id': 'context', 'primary_snapshot_id': 'primary',
        'primary_citation': 'Fixture Paper',
        'primary_locator': 'Table 2', 'evidence_class': 'measured', 'plant_species': 'Raphanus sativus',
        'endpoint': 'root_length', 'tissue': 'root', 'control_basis': 'matched vehicle',
        'duration': '120', 'duration_unit': 'h', 'dose': '10', 'dose_unit': 'uM', 'dose_basis': 'molar',
        'tested_form': 'neat sample', 'full_key': 'LFQSCWFLJHTTHZ-UHFFFAOYSA-N',
        'connectivity': 'LFQSCWFLJHTTHZ', 'scaffold': 'ACYCLIC', 'canonical_structure': 'CCO',
        'identity_status': 'exact_tested_form', 'identity_locator': 'Methods, sample 2',
        'response_availability': 'observed', 'native_qualifier': '=', 'native_unit': '%',
        'response_basis': 'percent_inhibition', 'reviewer': 'fixture', 'reviewed_at': '2026-11-22',
    }
    specimens = {
        'high': {'native_value': '60'}, 'low': {'native_value': '0'},
        'middle': {'native_value': '30'},
        'control': {'native_value': '80', 'response_basis': 'percent_control', 'direction': 'decrease'},
        'stimulus': {'native_value': '10', 'response_basis': 'percent_change', 'direction': 'increase'},
        'bounded': {'native_value': '80', 'native_qualifier': '>=',
                    'response_basis': 'percent_control', 'direction': 'decrease'},
        'missing': {'native_value': 'NEF'},
        'unit': {'native_value': '55', 'dose_unit': 'ppm'},
        'range': {'native_value': '55', 'dose': '1–10'},
        'conflict': {'native_value': '55', 'canonical_structure': 'CCCO'},
        'mixture': {'native_value': '55', 'canonical_structure': 'CCO.O'},
        'no-control': {'native_value': '55', 'control_basis': ''},
        'contradiction': {'native_value': '80', 'response_basis': 'percent_control', 'direction': 'increase'},
        'untested': {'response_availability': 'not_tested'},
        'predicted': {'native_value': '0', 'evidence_class': 'predicted'},
        'mirror': {'native_value': '60', 'duplicate_of': 'high', 'result_slot': 'high'},
        'synthetic': {'native_value': '41', 'origin_status': 'synthetic_derivative'},
        'unavailable': {'snapshot_id': 'failed'},
    }
    records = [{**common, 'raw_record_id': k, 'result_slot': k, 'source_locator': f'row {k}', **v}
               for k, v in specimens.items()]
    source = tmp_path / 'primary.json'
    source.write_text(json.dumps(specimens), encoding = 'utf-8')
    sources = [
        {'snapshot_id': 'primary', 'source_database': 'primary', 'release': 'fixture-v1',
         'retrieved_at': '2026-11-22T00:00:00Z', 'status': 'retrieved', 'path': source.name,
         'sha256': sha256(source.read_bytes()).hexdigest(), 'access_status': 'synthetic fixture'},
        {'snapshot_id': 'failed', 'source_database': 'primary', 'status': 'failed',
         'retrieved_at': '2026-11-22T00:00:00Z', 'failure_reason': 'primary text unavailable'},
    ]
    review = tmp_path / 'review.json'
    draft = {'sources': sources, 'candidates': records}
    review.write_text(json.dumps(draft), encoding = 'utf-8')
    return review, draft


def test_versioned_release_reconciles_all_rows_without_promoting_unknowns(tmp_path, reviewed):
    review, _ = reviewed
    output = tmp_path / 'release'
    result = run(review, tmp_path, output)
    assert result['candidate_rows'] == 18
    assert result['dispositions'] == {'accepted': 7, 'rejected': 2, 'quarantined': 9}
    assert result['accepted_bands'] == {'high': 2, 'low': 4, 'intermediate': 1}
    assert (result['accepted_structure_count'], result['accepted_lineage_count']) == (1, 1)
    assert verify_bundle(output) == result

    accepted = {r['raw_record_id']: r for r in pl.read_parquet(output / 'plant_measurements.parquet').to_dicts()}
    assert accepted['low']['normalized_inhibition_percent'] == 0
    assert accepted['middle']['derived_band'] == 'intermediate'
    assert accepted['control']['normalized_inhibition_percent'] == 20
    assert accepted['bounded']['normalized_qualifier'] == '<='
    assert accepted['stimulus']['normalized_inhibition_percent'] == -10
    assert accepted['synthetic']['origin_status'] == 'synthetic_derivative'
    assert len({r['observation_id'] for r in accepted.values()}) == len(accepted)
    ledger = pl.read_csv(output / 'plant_evidence_decisions.csv')
    assert ledger.height == pl.read_csv(output / 'plant_measurements.audit.csv').height == 18
    assert pl.read_csv(output / 'plant_studies.csv').height == 1
    assert ledger.filter(pl.col('raw_record_id') == 'mirror')['duplicate_of'].item() == 'high'
    with pytest.raises(FileExistsError):
        run(review, tmp_path, output)
    assert verify_bundle(output) == result


@pytest.mark.parametrize('problem,match', [
    ('unlinked', 'Duplicate primary observation slot'), ('wrong_lineage', 'Invalid mirror link'),
    ('tampered', 'Snapshot missing or hash mismatch'),
])
def test_invalid_provenance_fails_before_writing_products(tmp_path, reviewed, problem, match):
    review, draft = reviewed
    mirror = next(row for row in draft['candidates'] if row['raw_record_id'] == 'mirror')
    if problem == 'unlinked':
        del mirror['duplicate_of']
    elif problem == 'wrong_lineage':
        mirror['source_lineage_id'] = 'another paper'
    else:
        (tmp_path / 'primary.json').write_text('{}', encoding = 'utf-8')
    review.write_text(json.dumps(draft), encoding = 'utf-8')
    output = tmp_path / 'release'
    with pytest.raises(ValueError, match = match):
        run(review, tmp_path, output)
    assert not output.exists()


def test_native_root_lengths_require_explicit_comparable_control_means(tmp_path, reviewed):
    review, draft = reviewed
    base = next(row for row in draft['candidates'] if row['raw_record_id'] == 'high')
    base.update(response_basis = 'treated_control_ratio', native_unit = 'cm',
                native_control_value = '2.0', native_control_unit = 'cm',
                native_control_qualifier = '=', control_locator = 'Table 2; control row')
    specimens = {
        'stimulated': {'native_value': '2.4'},
        'bounded': {'native_value': '1.6', 'native_qualifier': '>='},
        'no-control-locator': {'native_value': '1.4', 'control_locator': ''},
        'zero-control': {'native_value': '1.4', 'native_control_value': '0'},
        'mismatched-unit': {'native_value': '1.4', 'native_control_unit': 'mm'},
    }
    draft['candidates'] = [{**base, 'raw_record_id': name, 'result_slot': name,
                            'source_locator': f'Table 2; {name}', **fields}
                           for name, fields in specimens.items()]
    review.write_text(json.dumps(draft), encoding = 'utf-8')
    output = tmp_path / 'root-length-release'
    result = run(review, tmp_path, output)
    assert result['dispositions'] == {'accepted': 2, 'quarantined': 3}
    rows = {r['raw_record_id']: r for r in pl.read_parquet(output / 'plant_measurements.parquet').to_dicts()}
    assert rows['stimulated']['normalized_inhibition_percent'] == pytest.approx(-20)
    assert rows['stimulated']['native_control_value'] == '2.0'
    assert rows['bounded']['normalized_inhibition_percent'] == pytest.approx(20)
    assert rows['bounded']['normalized_qualifier'] == '<='
    assert rows['bounded']['derived_band'] == 'low'
