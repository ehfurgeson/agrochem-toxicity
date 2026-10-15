"""PubChem source behavior with fake HTTP; no live requests."""

import json

import pytest
import requests

from agrotox.sources.pubchem import PubChemClient


class Response:
    def __init__(self, payload = None, status = 200, error = None):
        self.payload = payload
        self.status_code = status
        self.error = error

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}", response = self)

    def json(self):
        if self.error is not None:
            raise self.error
        return self.payload


class FakeHTTP:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


def test_names_are_trimmed_and_encoded_as_one_path_segment():
    http = FakeHTTP(Response({"IdentifierList": {"CID": [101]}}))
    client = PubChemClient(http)
    assert http.calls == []
    assert client.resolve(" α/b ?#% ") == 101
    url, options = http.calls[0]
    assert url == (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        "%CE%B1%2Fb%20%3F%23%25/cids/JSON"
    )
    assert options["timeout"] == (10, 40)


@pytest.mark.parametrize("query", ["101", " 00101 "])
def test_numeric_queries_bypass_http(query):
    http = FakeHTTP()
    assert PubChemClient(http).resolve(query) == 101
    assert http.calls == []


@pytest.mark.parametrize("query", ["", " ", "0", "000"])
def test_invalid_queries_fail_before_http(query):
    http = FakeHTTP()
    with pytest.raises(ValueError):
        PubChemClient(http).resolve(query)
    assert http.calls == []


@pytest.mark.parametrize("payload, error", [
    ({"IdentifierList": {"CID": []}}, LookupError),
    ({"IdentifierList": {"CID": [101, 102]}}, ValueError),
    ({"IdentifierList": {"CID": [101, 101]}}, ValueError),
    ({}, ValueError), ({"IdentifierList": None}, ValueError),
    ({"IdentifierList": {"CID": "101"}}, ValueError),
    ({"IdentifierList": {"CID": [True]}}, ValueError),
    ({"IdentifierList": {"CID": [0]}}, ValueError),
    ({"IdentifierList": {"CID": ["101"]}}, ValueError),
])
def test_name_resolution_requires_one_valid_cid(payload, error):
    with pytest.raises(error):
        PubChemClient(FakeHTTP(Response(payload))).resolve("alpha")


def test_properties_request_and_response_envelope():
    payload = {"PropertyTable": {"Properties": [{"CID": 101, "SMILES": "C"}]}}
    http = FakeHTTP(Response(payload))
    assert PubChemClient(http).properties(101) == payload
    url, options = http.calls[0]
    base, properties = url.split("/property/")
    assert base == "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/101"
    assert properties.endswith("/JSON")
    assert set(properties.removesuffix("/JSON").split(",")) == {
        "Title", "MolecularFormula", "MolecularWeight", "SMILES", "ConnectivitySMILES",
        "InChI", "InChIKey", "IUPACName",
    }
    assert options["timeout"] == (10, 40)


@pytest.mark.parametrize("payload", [
    {}, {"PropertyTable": None}, {"PropertyTable": {"Properties": []}},
    {"PropertyTable": {"Properties": [{"CID": 102}]}},
    {"PropertyTable": {"Properties": [{"CID": 101}, {"CID": 102}]}},
    {"PropertyTable": {"Properties": [{"CID": True}]}},
])
def test_invalid_properties_remain_errors(payload):
    with pytest.raises(ValueError):
        PubChemClient(FakeHTTP(Response(payload))).properties(101)


def test_toxicity_request_and_validated_response():
    payload = {"Record": {"RecordNumber": 101, "RecordType": "CID", "Section": []}}
    http = FakeHTTP(Response(payload))
    assert PubChemClient(http).toxicity(101) == payload
    url, options = http.calls[0]
    assert url == "https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/101/JSON"
    assert options["params"] == {"heading": "Toxicity"}
    assert options["timeout"] == (10, 40)


@pytest.mark.parametrize("payload", [
    {}, {"Record": {}}, {"missing_section": "Toxicity"},
    {"Record": {"RecordNumber": 102, "RecordType": "CID", "Section": []}},
    {"Record": {"RecordNumber": 101, "RecordType": "SID", "Section": []}},
    {"Record": {"RecordNumber": 101, "RecordType": "CID", "Section": "invalid"}},
])
def test_invalid_toxicity_is_never_absence(payload):
    with pytest.raises(ValueError):
        PubChemClient(FakeHTTP(Response(payload))).toxicity(101)


def test_only_toxicity_404_is_missing_without_parsing_error_body():
    http = FakeHTTP(Response(status = 404, error = AssertionError("must not parse body")))
    assert PubChemClient(http).toxicity(101) is None


@pytest.mark.parametrize("method, argument", [("resolve", "alpha"), ("properties", 101)])
def test_identity_404_remains_an_error(method, argument):
    client = PubChemClient(FakeHTTP(Response(status = 404)))
    with pytest.raises(requests.HTTPError):
        getattr(client, method)(argument)


@pytest.mark.parametrize("method, argument", [
    ("resolve", "alpha"), ("properties", 101), ("toxicity", 101),
])
@pytest.mark.parametrize("payload", [[], None, "not an object"])
def test_json_responses_require_objects(method, argument, payload):
    client = PubChemClient(FakeHTTP(Response(payload)))
    with pytest.raises(ValueError):
        getattr(client, method)(argument)


def test_malformed_json_propagates():
    response = Response(error = json.JSONDecodeError("invalid", "{", 1))
    with pytest.raises(ValueError):
        PubChemClient(FakeHTTP(response)).properties(101)


@pytest.mark.parametrize("failure", [requests.Timeout("timeout"), requests.ConnectionError("offline")])
def test_transport_failure_propagates_without_retry(failure):
    http = FakeHTTP(failure)
    with pytest.raises(type(failure)):
        PubChemClient(http).properties(101)
    assert len(http.calls) == 1


@pytest.mark.parametrize("method", ["properties", "toxicity"])
@pytest.mark.parametrize("cid", [None, 0, -1, True, "101"])
def test_invalid_cids_fail_before_http(method, cid):
    http = FakeHTTP()
    with pytest.raises(ValueError):
        getattr(PubChemClient(http), method)(cid)
    assert http.calls == []


@pytest.mark.parametrize("status", [400, 403, 429, 500, 503])
def test_other_http_errors_are_not_missing(status):
    http = FakeHTTP(Response(status = status))
    with pytest.raises(requests.HTTPError):
        PubChemClient(http).toxicity(101)
    assert len(http.calls) == 1


@pytest.mark.parametrize("status", [202, 301, 302])
def test_nonterminal_http_responses_are_not_treated_as_results(status):
    http = FakeHTTP(Response(status = status))
    with pytest.raises(requests.HTTPError):
        PubChemClient(http).toxicity(101)
    assert http.calls[0][1]["allow_redirects"] is False


def test_null_sections_are_valid_source_content():
    payload = {"Record": {"RecordNumber": 101, "RecordType": "CID", "Section": None}}
    assert PubChemClient(FakeHTTP(Response(payload))).toxicity(101) == payload


def test_default_transport_construction_and_numeric_lookup_are_offline():
    client = PubChemClient()
    assert client.resolve("00101") == 101
