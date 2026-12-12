import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_labels import build
from allelochemical_reconcile import (
    POLICY,
    ascertain,
    book_designations,
    designation_identity_reason,
    identity_index,
    significance,
)
from allelochemical_review_recovery import verify_cell
from data_sprint import sha256
from evidence_release import structure


def row(tier, **changes):
    return {'evidence_id': tier, 'evidence_tier': tier, 'evidence_route': tier,
            'full_key': structure('CCO')['full_key'], 'canonical_smiles': 'CCO',
            'compound_name': 'Ethanol', 'identity_status': 'exact_form_verified',
            'source_id': 'reviewed source', 'source_locator': 'Table 1',
            'reviewer': 'fixture', 'review_date': '2026-12-02',
            'primary_status': 'reviewed_primary', **changes}






def test_canonical_structure_is_reused_only_by_exact_full_key():
    key = structure('CCO')['full_key']
    assert identity_index([{'full_key': key, 'canonical_structure': 'CCO'}]) == {key: 'CCO'}
    assert identity_index([{'full_key': 'different-key', 'canonical_structure': 'CCO'}]) == {}


def test_repository_ascertainment_preserves_positive_precedence_and_scope(tmp_path):
    source = tmp_path / 'source'
    source.write_text('reviewed corpus')
    records = [row('P1', explicit_allelochemical_designation=True),
               row('N1', commercial_status_supported=True), row('N2', accepted_dietary_membership=True)]
    audit = ascertain(records, '2026-12-02', [source])
    assert len(audit) == 2
    assert all(r['review_outcome'] == 'qualifying_positive_found' for r in audit)
    assert all(r['scope'] == 'repository_only_development' for r in audit)
    assert audit[0]['corpus_sha256'][str(source.resolve())] == sha256(source)
    _, targets = build(records, json.loads(POLICY.read_text()))
    assert targets[0]['model_1_target'] == targets[0]['model_2_target'] == 1
    assert targets[0]['supported_evidence_tiers'] == ['N1', 'N2', 'P1']




@pytest.mark.parametrize('source_format', ['markdown', 'csv'])
def test_secondary_name_matching_requires_actual_compound_in_passage(tmp_path, source_format):
    book, provenance = tmp_path / 'book.md', tmp_path / f'curation.{source_format}'
    book.write_text('\n' * 937 + '| plant | Allelochemical | Methanol | Author 2020 |\n')
    if source_format == 'csv':
        provenance.write_text('group,compound,context,source_locations\n'
                              'natural_product,Ethanol,allelochemical,'
                              'Allelopathy_Potential_for_Green_Agriculture.md L938\n')
    else:
        provenance.write_text('| 1 | Ethanol | alcohol | allelochemical | '
                              'Allelopathy_Potential_for_Green_Agriculture.md L938 |\n')
    selected = [{'chemical_group': 'natural product', 'query': 'Ethanol',
                 'inchikey': structure('CCO')['full_key'], 'canonical_smiles': 'CCO'}]
    records, audit = book_designations(selected, provenance, book, '2026-12-02')
    assert records == []
    assert audit[0]['classification_disposition'] == 'no_designation_admitted'
    book.write_text('\n' * 937 + '| plant | Allelochemical | Ethanol | Author 2020 |\n')
    records, _ = book_designations(selected, provenance, book, '2026-12-02')
    assert len(records) == 1
    assert records[0]['primary_status'] == 'reviewed_traceable_secondary'


def test_source_reference_csv_requires_the_expected_columns(tmp_path):
    book, provenance = tmp_path / 'book.txt', tmp_path / 'references.csv'
    book.write_text('Source')
    provenance.write_text('compound,context\nEthanol,allelochemical\n')
    with pytest.raises(ValueError, match='Source references require'):
        book_designations([], provenance, book, '2026-12-02')


def test_generic_stereo_name_and_reported_significance_are_not_invented():
    assert designation_identity_reason('generic', 'C[C@H](O)CC', 'generic compound') is None
    assert significance({'native_result_text': '8.0 ± 1.0 a',
                         'native_control_text': '10 ± 1.0 a'}) is None
    assert significance({'native_result_text': '8.0 ± 1.0 b',
                         'native_control_text': '10 ± 1.0 a'}) is not None


def observation():
    return {'observation_id': 'FLAV2012:T2:R1:C1', 'source_name': 'Flavone',
            'unit': 'cm', 'mean': '4', 'sd': '1', 'control_mean': '5', 'control_sd': '1',
            'species': 'Raphanus sativus', 'endpoint': 'radicle_length',
            'concentration_uM': '1', 'observation_hours': '120', 'raw': '4 ± 1*',
            'control_raw': '5 ± 1', 'seeds_per_dish': '10', 'derived_inhibition_percent': '20'}


def xml():
    cells = ''.join('<td>5 ± 1</td>' for _ in range(6))
    treated = '<td>4 ± 1*</td>' + ''.join('<td>4 ± 1</td>' for _ in range(5))
    return ET.fromstring(f'<article><table-wrap id="t2-ijms-13-05406"><table><tbody>'
                         f'<tr><td>Control</td>{cells}</tr>'
                         f'<tr><td>Flavone</td>{treated}</tr></tbody></table></table-wrap></article>')


def test_recovered_primary_cells_preserve_sd_and_significance():
    cell = verify_cell(observation(), xml())
    assert cell['reported_sd'] == '1'
    assert cell['reported_significance'] == '*'
    assert cell['native_value'] == '4'


@pytest.mark.parametrize('field,value', [('mean', '3'), ('sd', '4'),
                                        ('concentration_uM', '100'),
                                        ('observation_hours', '24'), ('source_name', 'Other'),
                                        ('derived_inhibition_percent', '60')])
def test_primary_recovery_rejects_actual_cell_or_context_disagreement(field, value):
    with pytest.raises(ValueError):
        verify_cell({**observation(), field: value}, xml())


def test_published_count_above_seed_total_is_preserved_with_interpretation_hold():
    root = xml()
    root.find('.//table-wrap').set('id', 't1-ijms-13-05406')
    root.findall('.//tbody/tr')[1][1].text = '11 ± 1*'
    original = {**observation(), 'observation_id': 'FLAV2012:T1:R1:C1',
                'endpoint': 'germinated_seed_count', 'unit': 'seeds', 'mean': '11',
                'raw': '11 ± 1*', 'derived_inhibition_percent': '-120'}
    cell = verify_cell(original, root)
    assert cell['native_value'] == '11'
    assert 'exceeds' in cell['interpretation_issue']
