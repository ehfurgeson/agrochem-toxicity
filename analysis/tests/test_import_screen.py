from import_screen import point_response, structure_profile


def test_control_response_normalizes_only_explicit_dose_points():
    row = {'endpoint': 'NR', 'qualifier': '=', 'concentration': '10',
           'concentration_unit': 'mg/L', 'control_context': 'C',
           'observed_response': '45', 'effect_direction': 'DEC'}
    result = {'effect_pct_comments': '% of control', 'conc1_mean_op': '='}
    assert point_response(row, result) == ('percent_control', 55, 1)
    assert point_response(row | {'endpoint': 'NOEC'}, result) is None
    assert point_response(row, result | {'conc1_mean_op': '>'}) is None
    assert point_response(row | {'control_context': 'NR'}, result) is None


def test_structure_profile_counts_presence_per_structure():
    rows = [
        {'smiles': 'FC(F)Cl', 'molecular_weight': '86', 'tpsa': '0'},
        {'smiles': 'CO', 'molecular_weight': '32', 'tpsa': '20'},
    ]
    profile = structure_profile('reference', rows)
    assert profile['with_F'] == profile['with_Cl'] == profile['with_any'] == 1
    assert profile['structures'] == 2
    assert profile['median_tpsa'] == 10
