import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_plant_literature import JATS

from literature_jats import extract
from literature_sources import article_xml
from plant_evidence_release import curate
from plant_literature_review import prepare


@pytest.mark.parametrize('cell,value,qualifier', [(1, '80', '='), (3, '80', '<'), (4, '', ''), (5, '', '')])
def test_review_preserves_bounds_and_does_not_invent_measurements(cell, value, qualifier):
    article = extract(article_xml(JATS), '10.1234/study', 'raw-digest')
    decision = {'publication_id': article['publication_id'], 'decision': 'accept', 'reason': 'Primary table verified',
                'table': 't1', 'methods_locator': 'm1', 'response_cell': f't1/tbody/row[2]/cell[{cell}]',
                'fields': {'native_unit': '%', 'response_basis': 'percent_control'}}
    candidate, = prepare([article], [decision], reviewer = 'fixture', reviewed_at = '2026-11-22')
    assert candidate['native_value'] == value
    assert candidate['native_qualifier'] == qualifier
    with pytest.raises(ValueError, match = 'methods locator'):
        prepare([article], [{**decision, 'methods_locator': 'absent'}],
                reviewer = 'fixture', reviewed_at = '2026-11-22')


def test_review_uses_existing_response_and_identity_gates():
    article = extract(article_xml(JATS), '10.1234/study', 'digest')
    decision = {'publication_id': article['publication_id'], 'decision': 'accept', 'reason': 'Primary table verified',
                'table': 't1', 'methods_locator': 'm1',
                'fields': {'source_study_id': 'paper', 'source_lineage_id': '10.1234/study',
                           'assay_id': 'm1', 'assay_context_id': 'radish-root', 'result_slot': 'test',
                           'plant_species': 'Raphanus sativus', 'endpoint': 'root_length', 'tissue': 'root',
                           'evidence_class': 'measured', 'response_availability': 'observed',
                           'control_basis': 'explicit percent of matched control', 'dose': '10',
                           'dose_unit': 'uM', 'dose_basis': 'molar', 'duration': '120',
                           'duration_unit': 'h', 'native_unit': '%', 'response_basis': 'percent_control',
                           'direction': 'decrease', 'tested_form': 'standard', 'identity_locator': 'm1',
                           'identity_status': 'exact_tested_form', 'canonical_structure': 'CCO',
                           'full_key': 'LFQSCWFLJHTTHZ-UHFFFAOYSA-N', 'scaffold': 'ACYCLIC',
                           'connectivity': 'LFQSCWFLJHTTHZ'}}
    candidates = prepare([article], [
        {**decision, 'response_cell': 't1/tbody/row[2]/cell[1]'},
        {**decision, 'decision': 'reject', 'response_cell': 't1/tbody/row[2]/cell[2]'},
        {**decision, 'response_cell': 't1/tbody/row[2]/cell[4]'},
    ], reviewer = 'fixture', reviewed_at = '2026-11-22')
    source = {'status': 'retrieved', 'sha256': 'digest', 'path': 'raw.xml',
              'source_database': 'fixture', 'release': '1'}
    admitted, rejected, missing = curate(candidates, {'digest': source}, high = 40, low = 20)
    assert admitted['normalized_inhibition_percent'] == 20 and admitted['derived_band'] == 'low'
    assert rejected['disposition'] == 'rejected'
    assert missing['disposition'] == 'quarantined'
    assert missing['normalized_inhibition_percent'] is None

    with pytest.raises(ValueError, match = 'shared-lineage'):
        prepare([{**article, 'possible_shared_lineage': ['alternate-doi']}], [
            {**decision, 'response_cell': 't1/tbody/row[2]/cell[1]'},
        ], reviewer = 'fixture', reviewed_at = '2026-11-22')
