import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accepted_sprint import aggregate, bound_class, mass_dose
from evidence_release import structure


def test_acceptance_does_not_convert_bounds_or_incompatible_units_to_points():
    assert mass_dose('2', 'g/Kg') == 2000
    assert mass_dose('2', 'mg.kg-1') == 2
    assert mass_dose('nan', 'mg/kg') is None
    assert mass_dose('2', 'mL/kg') is None
    assert mass_dose('2', 'mg/kg-day') is None
    assert bound_class(3400, '>') == 2
    assert bound_class(3400, '>=') is None
    assert bound_class(1080, '<=') == 0
    assert bound_class(2000, '>') is None


def test_frozen_targets_remain_fixed_and_assumptions_define_separate_cohorts():
    eth = structure('CCO')
    met = structure('CO')
    identities = {r['full_key']: r for r in [eth, met]}
    base = {eth['full_key']: eth | {'target_log10_mg_kg': 3., 'ld50_bin': 0}}
    common = {'eligible': True, 'source': 'NPASS', 'source_asserted': False,
              'assumptions': 'oral_route_assumed', 'class_from_interval': 2}
    obs = [common | {'full_key': eth['full_key'], 'value_mg_kg': 10000., 'qualifier': '='},
           common | {'full_key': met['full_key'], 'value_mg_kg': 5000., 'qualifier': '>'}]
    exact, classes, conflicts = aggregate(base, obs, identities, 'all_accepted')
    assert len(exact) == 1 and exact[0]['target_log10_mg_kg'] == 3.
    assert len(classes) == 2
    censored = next(r for r in classes if r['full_key'] == met['full_key'])
    assert censored['ld50_bin'] == 2 and censored['target_log10_mg_kg'] is None
    assert conflicts[0]['status'] == 'exact_vs_source_class_disagreement'
    assert len(aggregate(base, obs, identities, 'source_asserted')[1]) == 1


def test_repeated_source_doses_do_not_reweight_new_structure_medians():
    met = structure('CO')
    common = {'eligible': True, 'source': 'ToxValDB', 'source_asserted': True,
              'assumptions': '', 'class_from_interval': None, 'full_key': met['full_key'],
              'qualifier': '='}
    obs = [common | {'value_mg_kg': v} for v in [10., 10., 10., 1000.]]
    exact, _, _ = aggregate({}, obs, {met['full_key']: met}, 'source_asserted')
    assert round(10 ** exact[0]['target_log10_mg_kg']) == 505
