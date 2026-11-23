from plant_selectivity import compare


def test_compare_allows_a_reviewed_same_species_cultivar_pair_and_holds_incompatible_context():
    reference = {
        'disposition': 'accepted', 'evidence_class': 'measured', 'normalized_qualifier': '=',
        'full_key': 'exact-key', 'tested_form': 'named pure compound', 'source_lineage_id': 'paper',
        'identity_status': 'exact_tested_form', 'assay_id': 'paired', 'endpoint': 'root_length',
        'tissue': 'radicle', 'medium': 'filter paper', 'dose_basis': 'molar', 'dose_unit': 'uM',
        'vehicle': 'water', 'control_basis': 'matched', 'duration_unit': 'd', 'duration': '7',
        'plant_species': 'Oryza sativa', 'dose': '10',
    }
    rows = [dict(reference, observation_id='weed', assay_context_id='weed-landrace',
                 normalized_inhibition_percent=50),
            dict(reference, observation_id='crop', assay_context_id='crop-cultivar', dose='10.0',
                 normalized_inhibition_percent=20)]
    review = {
        'comparison_id': 'one', 'study': 'paper', 'assay_id': 'paired', 'review_locator': 'Methods',
        'weed': {'context': 'weed-landrace', 'species': 'Oryza sativa'},
        'crop': {'context': 'crop-cultivar', 'species': 'Oryza sativa'},
        'protocol_review': 'comparable',
    }
    [result] = compare(rows, [review])
    assert result['status'] == 'matched_descriptive'
    assert result['weed_minus_crop_pp'] == 30
    assert result['hazard_evidence_status'] == 'unreviewed'
    [held] = compare(rows, [dict(review, protocol_review='different_seed_pretreatment')])
    assert held['weed_minus_crop_pp'] is None
    rows[0]['duration'] = '5'
    assert all(r['status'] == 'unmatched_context_or_missing_arm' for r in compare(rows, [review]))
