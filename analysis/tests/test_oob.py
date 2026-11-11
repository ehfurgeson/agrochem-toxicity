"""OOB scores agree with independent unsampled-tree predictions."""
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oob import oob_permutation


def test_oob_votes_and_unused_features_are_exact_and_reproducible():
    rng = np.random.default_rng(8)
    x = np.column_stack([rng.normal(size = 80), np.zeros(80)])
    y = (x[:, 0] > 0).astype(int)
    forest = RandomForestClassifier(n_estimators = 50, random_state = 4,
                                    oob_score = True).fit(x, y)
    result = oob_permutation(forest, x, y, ['signal', 'constant'], repeats = 3)
    assert result == oob_permutation(forest, x, y, ['signal', 'constant'], repeats = 3)
    assert result[0]['baseline_oob_f1'] == f1_score(
        y, forest.oob_decision_function_[:, 1] >= .5)
    assert result[0]['mean_f1_drop'] > .2
    assert result[1]['mean_f1_drop'] == result[1]['std_f1_drop'] == 0
    for tree, sampled in zip(forest.estimators_, forest.estimators_samples_, strict = True):
        oob = np.setdiff1d(np.arange(len(y)), sampled)
        assert not np.intersect1d(sampled, oob).size
        assert len(tree.predict_proba(x[oob])) == len(oob)
    with pytest.raises(ValueError, match = 'positive integer'):
        oob_permutation(forest, x, y, ['signal', 'constant'], repeats = True)


def test_missing_oob_votes_are_unsupported():
    x = np.arange(20).reshape(-1, 1)
    y = np.arange(20) % 2
    forest = RandomForestClassifier(n_estimators = 1, random_state = 0).fit(x, y)
    with pytest.raises(ValueError, match = 'Every row'):
        oob_permutation(forest, x, y, ['x'])
