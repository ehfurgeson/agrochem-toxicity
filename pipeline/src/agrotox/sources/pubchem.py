"""PubChem transport and response validation, without storage or interpretation."""

from typing import Any, Protocol
from urllib.parse import quote

import requests

from ..inputs import classify_query
from .pubchem_payloads import validate_properties, validate_toxicity

PUG = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
PUG_VIEW = "https://pubchem.ncbi.nlm.nih.gov/rest/pug_view"
PROPERTIES = (
    "Title,MolecularFormula,MolecularWeight,SMILES,ConnectivitySMILES,InChI,InChIKey,IUPACName"
)


class HTTPResponse(Protocol):
    """Response operations used by the adapter."""

    status_code: int

    def raise_for_status(self) -> None: ...

    def json(self) -> Any: ...


class HTTPClient(Protocol):
    """Minimal transport boundary for sessions and offline fakes."""

    def get(
        self, url: str, *, params: dict[str, str] | None,
        timeout: tuple[int, int], allow_redirects: bool,
    ) -> HTTPResponse: ...


class PubChemClient:
    """Resolve queries and return validated envelopes using an injectable transport.

    Construction performs no requests. Each operation uses one HTTP attempt;
    pacing and retry policies are not yet implemented.
    """

    def __init__(self, http: HTTPClient | None = None) -> None:
        self.http = http if http is not None else requests.Session()

    def _get(
        self, url: str, params: dict[str, str] | None = None, *, missing_ok: bool = False
    ) -> dict[str, Any] | None:
        response = self.http.get(
            url, params = params, timeout = (10, 40), allow_redirects = False,
        )
        if missing_ok and response.status_code == 404:
            return None
        response.raise_for_status()
        if response.status_code != 200:
            raise requests.HTTPError(
                f"Unexpected PubChem HTTP {response.status_code}", response = response,
            )
        payload = response.json()
        if not isinstance(payload, dict):
            # Malformed response data is a ValueError at the source boundary.
            raise ValueError("Expected a PubChem JSON object")  # noqa: TRY004
        return payload

    def resolve(self, query: str) -> int:
        """Return a positive CID, requiring exactly one match for a name."""
        kind, value = classify_query(query)
        if kind == "cid":
            return int(value)
        payload = self._get(f"{PUG}/compound/name/{quote(value, safe = '')}/cids/JSON")
        identifiers = payload.get("IdentifierList")
        cids = identifiers.get("CID") if isinstance(identifiers, dict) else None
        if not isinstance(cids, list) or any(type(cid) is not int or cid <= 0 for cid in cids):
            raise ValueError(f"Invalid PubChem CID list for {query!r}")
        if not cids:
            raise LookupError(f"No PubChem CID found for {query!r}")
        if len(cids) != 1:
            raise ValueError(f"Ambiguous PubChem name {query!r}: {cids!r}; use an explicit CID")
        return cids[0]

    def properties(self, cid: int) -> dict[str, Any]:
        """Retrieve and validate the original identity/structure envelope."""
        self._validate_cid(cid)
        payload = self._get(f"{PUG}/compound/cid/{cid}/property/{PROPERTIES}/JSON")
        validate_properties(payload, cid)
        return payload

    def toxicity(self, cid: int) -> dict[str, Any] | None:
        """Retrieve the Toxicity section; only its 404 response means missing."""
        self._validate_cid(cid)
        payload = self._get(
            f"{PUG_VIEW}/data/compound/{cid}/JSON", {"heading": "Toxicity"}, missing_ok = True,
        )
        if payload is not None:
            validate_toxicity(payload, cid)
        return payload

    @staticmethod
    def _validate_cid(cid: int) -> None:
        if type(cid) is not int or cid <= 0:
            raise ValueError("PubChem CID must be a positive integer")
