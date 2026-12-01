"""Protect exact-form/scoped summaries and immutable scientific-input boundaries."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goal_week import Inputs, digest, relative_path, response_group, toxicity_coverage, verify


def test_response_bands_keep_unknown_and_stimulation_separate():
    assert response_group(None) == response_group('') == response_group(float('nan')) == 'unknown'
    assert response_group(-33.3) == response_group(20) == 'tested_low_response'
    assert response_group(20.01) == 'intermediate'
    assert response_group(40) == 'measured_active'


def test_coverage_preserves_bounds_and_missing_group_denominators():
    stratum = 'Angelini_barnyardgrass_radish_250mgL_15d'
    members = [{'stratum': stratum, 'group': 'measured_active', 'full_key': key, 'name': key}
               for key in ('exact', 'bound', 'unknown')]
    evidence = [{'stratum': stratum, 'full_key': key, 'endpoint': 'rat_acute_oral_ld50',
                 'value': value, 'qualifier': qualifier} for key, value, qualifier in
                [('exact', '100', '='), ('exact', '300', '='), ('exact', '9000', '>'),
                 ('bound', '5000', '>')]]
    evidence.append({'stratum': 'another_task', 'full_key': 'unknown',
                     'endpoint': 'rat_acute_oral_ld50', 'value': '4', 'qualifier': '='})
    coverage, values = toxicity_coverage(members, evidence)
    active = next(r for r in coverage if r['group'] == 'measured_active' and r['bin'] == 'low')
    assert (active['group_compounds'], active['exact_compounds'],
            active['censored_only_compounds'], active['no_oral_evidence']) == (3, 1, 1, 1)
    assert values[0]['provider_median_mg_kg'] == 200
    assert values[0]['provider_max_mg_kg'] == 300
    assert values[0]['censored_records'] == 1
    empty = next(r for r in coverage if r['group'] == 'tested_low_response')
    assert empty['group_compounds'] == 0 and empty['proportion_of_exact'] == ''


def test_changed_scientific_upstream_rejected_and_legacy_code_recorded(tmp_path):
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    (bundle / 'data.csv').write_text('a\n1\n')
    (tmp_path / 'generator.py').write_text('current')
    (tmp_path / 'source.json').write_text('{}')
    manifest = {'products': {'data.csv': digest(bundle / 'data.csv')},
                'inputs': {'generator.py': 'old', 'source.json': digest(tmp_path / 'source.json')}}
    (bundle / 'manifest.json').write_text(json.dumps(manifest))
    audit = Inputs(tmp_path)
    audit.bundle('synthetic', 'bundle')
    assert len(audit.drift) == 1
    (tmp_path / 'source.json').write_text('{"changed":true}')
    with pytest.raises(ValueError, match='Frozen source changed'):
        Inputs(tmp_path).bundle('synthetic', 'bundle')


def test_changed_product_rejected(tmp_path):
    (tmp_path / 'table.csv').write_text('original')
    manifest = {'status': 'test', 'products': {'table.csv': digest(tmp_path / 'table.csv')}}
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest))
    assert verify(tmp_path)['verified_products'] == 1
    (tmp_path / 'table.csv').write_text('changed')
    with pytest.raises(ValueError, match='Delivery product changed'):
        verify(tmp_path)


def test_input_change_during_build_rejected(tmp_path):
    (tmp_path / 'source.csv').write_text('original')
    inputs = Inputs(tmp_path)
    inputs.path('source.csv')
    (tmp_path / 'source.csv').write_text('changed')
    with pytest.raises(ValueError, match='Input changed before completion'):
        inputs.recheck()


def test_historical_paths_rebase_but_external_and_traversal_rejected():
    assert str(relative_path('/old/location/agrochem-toxicity/experiments/data.csv')) == 'experiments/data.csv'
    for bad in ('../outside', '/elsewhere/private.txt'):
        with pytest.raises(ValueError):
            relative_path(bad)


def test_verifier_rejects_paths_outside_package(tmp_path):
    manifest = {'products': {'../outside.csv': 'unused'}}
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='Unsafe delivery product path'):
        verify(tmp_path)
