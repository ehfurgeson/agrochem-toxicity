import json
import sys
from pathlib import Path

import pytest
from agrotox.ecotox_inventory import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from daphnia_natural_probe import REVIEW, fingerprint_probe, holdout_series
from daphnia_transfer import _identity


def test_review_rejects_wrong_pdf_and_nonmatching_key(tmp_path):
    pdf = tmp_path / 'source.pdf'
    pdf.write_bytes(b'fixture')
    review = json.loads(REVIEW.read_bytes())
    with pytest.raises(ValueError, match = 'reviewed Yammine'):
        holdout_series(review, pdf)
    review['source']['sha256'] = digest(pdf)
    results = holdout_series(review, pdf)
    assert {row['ec50_mg_l'] for row in results} == {19.81, 19.18}
    review['results'][0]['full_key'] = review['results'][1]['full_key']
    with pytest.raises(ValueError, match = 'full-key'):
        holdout_series(review, pdf)


def test_dissimilar_fingerprint_decays_to_training_mean():
    train = [{**_identity('CC'), 'target': 1.0}, {**_identity('CCC'), 'target': 3.0}]
    holdout = {**_identity('Oc1ccccc1'), 'target': 99.0, 'source_lineage_id': 'external',
               'observation_id': 'test'}
    prediction, = fingerprint_probe(train, [holdout])
    assert prediction['max_training_tanimoto'] == 0
    assert prediction['predicted'] == pytest.approx(2)
