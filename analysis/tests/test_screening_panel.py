import json
import sys
from pathlib import Path

import polars as pl
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_sprint import sha256
from screening_panel import audit_panel, load_panel_releases, run
from screening_protocol import load_protocol
from sprint_report import verify_bundle


def evidence(groups=1):
    plant = load_protocol()['plant']
    rows, reviews = [], []
    for i in range(groups):
        reviews.append({'comparison_id': f'pair{i}', 'study': f'study{i}',
                        'assay_id': 'paired', 'protocol_review': 'comparable',
                        'review_locator': 'Methods and Table 1',
                        'weed': plant['weed'], 'crop': plant['crop']})
        for j, response in enumerate([10., 30., 90.]):
            for role in ('weed', 'crop'):
                rows.append({**{k: v for k, v in plant.items() if isinstance(v, str)},
                             'observation_id': f'{i}:{j}:{role}', 'full_key': f'key{i}:{j}',
                             'connectivity': f'conn{i}:{j}', 'scaffold': f'scaffold{i}:{j}',
                             'source_lineage_id': f'study{i}', 'assay_id': 'paired',
                             'plant_species': plant[role]['species'],
                             'assay_context_id': plant[role]['context'],
                             'dose': '250', 'duration': '15', 'duration_unit': 'd',
                             'tested_form': 'pure compound', 'identity_status': 'exact_tested_form',
                             'disposition': 'accepted', 'evidence_class': 'measured',
                             'normalized_qualifier': '=', 'normalized_inhibition_percent': response,
                             'replicate_count': '5'})
    return rows, reviews


def test_one_study_does_not_become_independent_support_through_multiple_chemicals():
    rows, reviews = evidence()
    audit, contrasts, support, split, summary = audit_panel(rows, reviews, load_protocol())
    assert summary['matched_observations'] == 6
    assert summary['matched_contrasts'] == 3
    assert summary['joint_groups'] == 1
    assert summary['model_comparison_support'] == 'insufficient'
    assert summary['screening_decision'] == 'held'
    assert split['status']['joint'] == 'INFEASIBLE_SPLIT'
    assert all(r['panel_status'] == 'matched_development' for r in audit)
    assert len(contrasts) == 3
    assert support[0]['intermediate'] == 1


@pytest.mark.parametrize('changes,reason', [
    ({'dose_unit': 'uM'}, 'context_mismatch:dose_unit'),
    ({'normalized_qualifier': '>'}, 'not_exact_finite_response'),
    ({'duration': '14'}, 'duration_mismatch'),
    ({'vehicle': 'water'}, 'context_mismatch:vehicle'),
    ({'identity_status': 'unresolved'}, 'unresolved_tested_form'),
    ({'dose': 'NaN'}, 'outside_dose_range'),
])
def test_incompatible_arm_cannot_support_a_matched_contrast(changes, reason):
    rows, reviews = evidence()
    rows[0].update(changes)
    audit, _, _, _, summary = audit_panel(rows, reviews, load_protocol())
    by_id = {r['observation_id']: r for r in audit}
    assert reason in by_id['0:0:weed']['panel_reasons']
    assert by_id['0:0:crop']['panel_status'] == 'held'
    assert summary['matched_contrasts'] == 2


def test_reviewed_protocol_incompatibility_and_duplicates_are_not_silently_accepted():
    rows, reviews = evidence()
    reviews[0]['protocol_review'] = 'different_seed_pretreatment'
    assert audit_panel(rows, reviews, load_protocol())[-1]['matched_observations'] == 0
    with pytest.raises(ValueError, match='Duplicate observations'):
        audit_panel([*rows, rows[0]], reviews, load_protocol())


def test_joint_assignments_ignore_responses_and_keep_bridged_studies_together():
    rows, reviews = evidence(10)
    # Connect studies 0 and 1 through one repeated structure.
    for row in rows:
        if row['source_lineage_id'] == 'study1' and row['full_key'] == 'key1:0':
            row.update(full_key='key0:0', connectivity='conn0:0', scaffold='scaffold0:0')
    _, _, _, split, summary = audit_panel(rows, reviews, load_protocol())
    assert summary['joint_groups'] == 9
    joint = [r for r in split['assignments'] if r['protocol'] == 'joint']
    assert len({r['fold'] for r in joint if r['source_lineage_id'] in {'study0', 'study1'}}) == 1
    changed = [{**r, 'normalized_inhibition_percent': -50.} for r in reversed(rows)]
    other = audit_panel(changed, reviews, load_protocol())[3]
    assert other['split_sha256'] == split['split_sha256']
    assert other['assignments'] == split['assignments']


def test_group_support_is_not_permission_to_advance_or_claim_an_untouched_test():
    rows, reviews = evidence(10)
    summary = audit_panel(rows, reviews, load_protocol())[-1]
    assert summary['model_comparison_support'] == 'supported_development_only'
    assert summary['screening_decision'] == 'held'
    assert 'no_untouched_independent_test' in summary['advancement_holds']


def release_fixture(tmp_path):
    rows, reviews = evidence()
    release = tmp_path / 'release'
    release.mkdir()
    product = release / 'plant_measurements.parquet'
    pl.DataFrame(rows).write_parquet(product)
    source = tmp_path / 'source.txt'
    source.write_text('primary source snapshot')
    generator = Path(__file__).resolve().parents[1] / 'plant_evidence_release.py'
    (release / 'manifest.json').write_text(json.dumps({
        'schema_version': 1, 'inputs': {str(source): sha256(source), str(generator): 'old-code'},
        'products': {product.name: sha256(product)},
    }))
    review_path = tmp_path / 'reviews.json'
    review_path.write_text(json.dumps(reviews))
    return release, source, review_path


def test_workflow_verifies_bytes_records_code_drift_and_refuses_overwrite(tmp_path):
    release, source, reviews = release_fixture(tmp_path)
    output = tmp_path / 'panel'
    summary = run([release], reviews, output)
    assert len(summary['historical_generator_drift']) == 1
    assert verify_bundle(output)['matched_contrasts'] == 3
    assert pl.read_csv(output / 'observation_audit.csv').height == 6
    with pytest.raises(FileExistsError):
        run([release], reviews, output)
    source.write_text('changed science')
    with pytest.raises(ValueError, match='Upstream input hash mismatch'):
        load_panel_releases([release])


def test_changed_release_products_are_rejected(tmp_path):
    release, _, _ = release_fixture(tmp_path)
    product = release / 'plant_measurements.parquet'
    product.write_bytes(product.read_bytes() + b'changed')
    with pytest.raises(ValueError, match='Product hash mismatch'):
        load_panel_releases([release])
