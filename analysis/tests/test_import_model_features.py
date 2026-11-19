from io import BytesIO
from zipfile import ZipFile

from nice_assay_model import assay_calls
from npass_label_model import source_links


def test_nice_keeps_inactive_distinct_from_omitted_and_interfering_calls():
    assay_data = (
        'DTXSID\tAssay\tEndpoint\tResponse\n'
        'one\tgood\tCall\tInactive\n'
        'one\tomit\tCall\tQC-Omit\n'
        'one\tomit\tAC50\t1.2\n'
        'one\tflagged\tCall\tActive\n'
        'one\tconflict\tCall\tActive\n'
        'two\tconflict\tCall\tInactive\n'
    )
    flags = ('DTXSID\tAssay\tInterference Flags\n'
             'one\tflagged\tblue (experimental)\n')
    package = BytesIO()
    with ZipFile(package, 'w') as archive:
        for name, data in (('cHTS_InterferenceFlags.zip', flags), ('cHTS_DataDownload.zip', assay_data)):
            member = BytesIO()
            with ZipFile(member, 'w') as nested:
                nested.writestr('data.tsv', data)
            archive.writestr(name, member.getvalue())
    with ZipFile(package) as archive:
        calls, counts = assay_calls(archive, {'one': 'structure', 'two': 'structure'})
    assert calls == {('structure', 'good'): 0}
    assert counts['interference_omitted_rows'] == 1
    assert counts['omitted_structure_assay_pairs'] == 2


def test_npass_join_preserves_censoring_and_normalizes_mass_units():
    npass = {'endpoint': 'LD50', 'test_species': 'Rattus norvegicus', 'full_inchikey': 'key',
             'unit': 'g/Kg', 'value': '5', 'qualifier': '>', 'source_record_id': 'n',
             'citation': 'Database:ToxVal'}
    epa = {'full_inchikey': 'key', 'value': '5000', 'qualifier': '=',
           'source_record_id': 'e', 'source_chemical_name': 'example', 'source_table': 'EPA',
           'status': 'endpoint_eligible_exact', 'source_study_id': 's', 'citation': '',
           'source_url': '', 'tested_form': ''}
    bound = {**epa, 'qualifier': '>', 'status': 'endpoint_eligible_censored',
             'source_record_id': 'bound'}
    leads, matches, exact = source_links([npass], [epa, bound], set())
    assert leads[0]['normalized_mg_kg'] == 5000
    assert [r['epa_record'] for r in matches] == ['bound']
    assert exact['key'] == {5000}
