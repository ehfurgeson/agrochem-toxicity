import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accepted_screen import pareto_front


def test_pareto_front_preserves_ties_and_different_tradeoffs():
    assert pareto_front([[1, 3], [2, 2], [3, 1], [1, 1], [2, 2]]) == [True, True, True, False, True]
    assert pareto_front([[1, 1], [1, 2]]) == [False, True]
    with pytest.raises(ValueError, match = 'finite'):
        pareto_front([[float('nan'), 1]])
