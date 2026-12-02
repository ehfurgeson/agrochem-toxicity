import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_inventory import registry, summarize


def row(key, connectivity, scaffold, lineage=()):
    return {'full_key': key, 'connectivity': connectivity, 'scaffold': scaffold,
            'source_lineage_ids': list(lineage), 'model_1_target': None, 'model_2_target': None}


def test_transitive_chemistry_and_source_grouping():
    rows = [row('A', 'a', 'shared'), row('B', 'b', 'shared', ['study']),
            row('C', 'c', 'different', ['study']), row('D', 'd', 'other', ['independent'])]
    groups = registry(rows)
    assert len({r['global_group'] for r in groups[:3]}) == 1
    assert groups[3]['global_group'] != groups[0]['global_group']
    assert not any(r['group_unused_verified'] for r in groups)


def test_missing_scaffolds_and_acyclic_do_not_create_artificial_family():
    rows = [row('A', 'a', 'ACYCLIC'), row('B', 'b', 'ACYCLIC'), row('C', 'c', None)]
    groups = registry(rows)
    assert len({r['global_group'] for r in groups}) == 3
    assert not any(r['independence_verified'] for r in groups)


def test_shared_exposure_protects_both_tasks():
    groups = registry([row('A', 'a', 's', ['paper']), row('B', 'b', 's', ['other'])],
                      {'A': 'previously_evaluated', 'B': 'unused_verified'})
    assert not any(r['group_unused_verified'] for r in groups)


def test_no_classes_reports_no_model_support():
    tasks, _, neighbors = summarize([row('A', 'a', 's')])
    assert tasks['model_1']['status'] == 'INSUFFICIENT_LABEL_SUPPORT'
    assert tasks['model_2']['positives'] == tasks['model_2']['negatives'] == 0
    assert neighbors == []


def test_shared_secondary_review_protects_dependence_without_certifying_original_lineage():
    rows = [row('A', 'a', 'one'), row('B', 'b', 'two')]
    for r in rows:
        r['protected_source_ids'] = ['review-doi']
    groups = registry(rows)
    assert len({r['global_group'] for r in groups}) == 1
    assert not any(r['independence_verified'] for r in groups)
