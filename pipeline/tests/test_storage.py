"""Atomic JSON writes and explicit PubChem storage paths."""

import json
import os
from pathlib import Path

import pytest

from agrotox.inputs import query_key
from agrotox.storage import compound_path, query_path, write_json


def test_json_round_trip_creates_parents_and_preserves_unicode(tmp_path):
    path = tmp_path / "nested" / "data.json"
    payload = {"text": "µg, μg, α", "values": [None, True, 2.5], "nested": {"cid": 101}}
    write_json(path, payload)
    assert json.loads(path.read_text(encoding = "utf-8")) == payload
    assert "µg, μg, α" in path.read_text(encoding = "utf-8")
    assert list(path.parent.iterdir()) == [path]


def test_replacement_publishes_complete_json_using_unique_sibling_files(tmp_path, monkeypatch):
    path = tmp_path / "data.json"
    write_json(path, {"version": 0})
    replace = os.replace
    temporary_paths = []

    def inspect_replace(source, destination):
        source, destination = Path(source), Path(destination)
        assert source.parent == destination.parent == path.parent
        assert source != destination
        assert source not in temporary_paths
        current = len(temporary_paths)
        assert json.loads(destination.read_text()) == {"version": current}
        assert json.loads(source.read_text()) == {"version": current + 1}
        temporary_paths.append(source)
        replace(source, destination)

    monkeypatch.setattr(os, "replace", inspect_replace)
    write_json(path, {"version": 1})
    write_json(path, {"version": 2})
    assert json.loads(path.read_text()) == {"version": 2}
    assert len(temporary_paths) == 2
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("existing", [False, True])
def test_failed_replacement_preserves_destination_and_cleans_temporary_file(
    tmp_path, monkeypatch, existing
):
    path = tmp_path / "data.json"
    if existing:
        write_json(path, {"value": "µg"})
    before = path.read_bytes() if existing else None

    def fail(*args, **kwargs):
        raise OSError("simulated replacement failure")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError, match = "simulated replacement failure"):
        write_json(path, {"value": "new"})
    assert (path.read_bytes() if path.exists() else None) == before
    assert set(tmp_path.iterdir()) == ({path} if existing else set())


@pytest.mark.parametrize("payload, error", [
    ({"bad": object()}, TypeError),
    ({"bad": float("nan")}, ValueError),
    ({"bad": float("inf")}, ValueError),
])
def test_serialization_failure_preserves_existing_file(tmp_path, payload, error):
    path = tmp_path / "data.json"
    write_json(path, {"original": True})
    before = path.read_bytes()
    with pytest.raises(error):
        write_json(path, payload)
    assert path.read_bytes() == before
    assert list(tmp_path.iterdir()) == [path]


def test_paths_use_explicit_root_without_creating_directories(tmp_path, monkeypatch):
    root = tmp_path / "selected-data"
    monkeypatch.chdir(tmp_path)
    assert query_path(root, " Alpha ") == root / "raw/pubchem/queries" / f"{query_key('alpha')}.json"
    for component in ["properties", "toxicity", "metadata"]:
        assert compound_path(root, 101, component) == root / "raw/pubchem/101" / f"{component}.json"
    assert not root.exists()


@pytest.mark.parametrize("cid", [None, 0, -1, True, "101"])
def test_compound_paths_reject_invalid_cids(tmp_path, cid):
    with pytest.raises(ValueError, match = "CID"):
        compound_path(tmp_path, cid, "properties")


def test_compound_paths_reject_unknown_components(tmp_path):
    with pytest.raises(ValueError, match = "component"):
        compound_path(tmp_path, 101, "../escape")


@pytest.mark.parametrize("stage", ["write", "flush"])
def test_io_failure_preserves_existing_file(tmp_path, monkeypatch, stage):
    path = tmp_path / "data.json"
    write_json(path, {"original": True})
    before = path.read_bytes()

    def fail_write(payload, stream, **kwargs):
        stream.write('{"partial":')
        raise OSError("simulated write failure")

    def fail_flush(*args):
        raise OSError("simulated flush failure")

    if stage == "write":
        monkeypatch.setattr(json, "dump", fail_write)
    else:
        monkeypatch.setattr(os, "fsync", fail_flush)
    with pytest.raises(OSError, match = f"simulated {stage} failure"):
        write_json(path, {"value": "new"})
    assert path.read_bytes() == before
    assert list(tmp_path.iterdir()) == [path]
