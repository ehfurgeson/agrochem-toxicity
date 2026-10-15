"""Shared fixtures and network blocking for offline tests."""

import json
from pathlib import Path

import pytest
import requests

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse = True)
def no_network(monkeypatch):
    def blocked(*args, **kwargs):
        raise AssertionError("Pipeline tests must not use the network")

    monkeypatch.setattr(requests.sessions.Session, "request", blocked)


@pytest.fixture
def synthetic_record(request):
    """Load a fresh synthetic PUG-View payload for each parameterized case."""
    return json.loads((FIXTURES / f"{request.param}.json").read_text(encoding = "utf-8"))
