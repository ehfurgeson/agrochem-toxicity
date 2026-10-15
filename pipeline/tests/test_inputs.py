"""Query classification and stable identity without chemical synonym inference."""

import json
import os
import re
import subprocess
import sys

import pytest

from agrotox.inputs import classify_query, query_key


@pytest.mark.parametrize(
    "query, expected",
    [
        (" 9750 ", ("cid", "9750")),
        ("009750", ("cid", "9750")),
        ("1", ("cid", "1")),
        ("\t Solanine \n", ("name", "Solanine")),
        ("1,8-cineole", ("name", "1,8-cineole")),
        ("１２３", ("name", "１２３")),
        ("١٢٣", ("name", "١٢٣")),
        ("²", ("name", "²")),
        ("-5", ("name", "-5")),
        ("+5", ("name", "+5")),
        ("1.5", ("name", "1.5")),
    ],
)
def test_classification(query, expected):
    assert classify_query(query) == expected


@pytest.mark.parametrize("query", ["", " ", "\t\n", "0", "000", " 000 "])
def test_invalid_queries(query):
    with pytest.raises(ValueError):
        classify_query(query)
    with pytest.raises(ValueError):
        query_key(query)


@pytest.mark.parametrize(
    "first, equivalent",
    [(" Alpha ", "alpha"), ("Straße", "STRASSE"), ("009750", "9750")],
)
def test_equivalent_queries_share_keys(first, equivalent):
    assert query_key(first) == query_key(equivalent)


@pytest.mark.parametrize(
    "first, distinct",
    [("alpha", "beta"), ("1,8-cineole", "eucalyptol"), ("12", "１２"), ("a b", "a  b")],
)
def test_distinct_queries_keep_distinct_keys(first, distinct):
    assert query_key(first) != query_key(distinct)


def test_classification_preserves_display_spelling_separately_from_key():
    query = "  ALpha  "
    assert classify_query(query) == ("name", "ALpha")
    assert query_key(query) == query_key("alpha")
    assert query == "  ALpha  "


@pytest.mark.parametrize("query", ["../../alpha/beta", "α/β", "9750"])
def test_keys_are_safe_filename_components(query):
    assert re.fullmatch(r"[A-Za-z0-9_-]+", query_key(query))


def test_keys_are_stable_across_processes(tmp_path):
    queries = [" Alpha ", "Straße", "009750", "1,8-cineole"]
    script = (
        "import json; from agrotox.inputs import query_key; "
        f"print(json.dumps([query_key(q) for q in {queries!r}]))"
    )
    expected = [query_key(query) for query in queries]
    for seed in ["1", "98765"]:
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd = tmp_path,
            env = {**os.environ, "PYTHONHASHSEED": seed},
            capture_output = True,
            text = True,
            check = True,
        )
        assert json.loads(result.stdout) == expected
