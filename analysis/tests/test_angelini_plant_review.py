import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from angelini_plant_review import REVIEW, observations
from plant_evidence_release import curate


def test_angelini_review_distinguishes_germination_zeros_from_missing_growth():
    review = json.loads(REVIEW.read_bytes())
    snapshot = review['sha256']
    source = {'status': 'retrieved', 'sha256': snapshot, 'path': 'article.pdf',
              'source_database': 'fixture', 'release': '1'}
    candidates = list(observations(review))
    audit = curate(candidates, {snapshot: source}, high = 40, low = 20)
    assert len(audit) == 24
    assert sum(row['disposition'] == 'accepted' for row in audit) == 18
    assert {row['endpoint'] for row in audit} == {'germination_fraction'}
    by_panel = {(row['plant_species'], row['native_substance']): row for row in audit}
    stimulated = by_panel['Raphanus sativus', 'thymol']
    assert stimulated['normalized_inhibition_percent'] == pytest.approx(-400 / 62.7)
    assert stimulated['transformation_id'] == 'germination_ratio_of_reported_percentages'
    assert by_panel['Echinochloa crus-galli', 'carvacrol']['normalized_inhibition_percent'] == 100
    assert by_panel['Raphanus sativus', 'borneol']['disposition'] == 'quarantined'
    assert by_panel['Lactuca sativa', 'thymol']['assay_context_id'] != stimulated['assay_context_id']


@pytest.mark.parametrize('invalid', [
    {'native_value': '100.1'}, {'native_value': '-1'}, {'native_control_value': '0'},
    {'native_control_value': '101'}, {'native_control_unit': 'fraction'}, {'control_locator': ''},
    {'endpoint': 'emergence_fraction'},
])
def test_germination_ratio_rejects_unphysical_or_mismatched_values(invalid):
    review = json.loads(REVIEW.read_bytes())
    row = {**next(observations(review)), **invalid}
    key = review['sha256']
    source = {'status': 'retrieved', 'sha256': key, 'path': 'article.pdf',
              'source_database': 'fixture', 'release': '1'}
    audited, = curate([row], {key: source}, high = 40, low = 20)
    assert audited['disposition'] == 'quarantined'
    assert audited['normalized_inhibition_percent'] is None
