"""Classify chemical queries and derive deterministic filesystem-safe keys."""

import hashlib
from typing import Literal


def classify_query(query: str) -> tuple[Literal["cid", "name"], str]:
    """Return a query kind and trimmed name or canonical positive ASCII CID.

    Only strings consisting entirely of ASCII digits are interpreted as CIDs.
    Names retain their spelling and internal whitespace. Blank queries and
    all-zero CIDs raise ValueError.
    """
    value = query.strip()
    if not value:
        raise ValueError("Chemical query must not be blank")
    if value.isascii() and value.isdecimal():
        canonical = value.lstrip("0")
        if not canonical:
            raise ValueError("PubChem CID must be positive")
        return "cid", canonical
    return "name", value


def query_key(query: str) -> str:
    """Hash kind and canonical text into a stable, filename-safe SHA-256 key.

    Name equivalence uses casefolding only; chemical synonyms are not inferred.
    Keep the input spelling in the Query record rather than replacing it with
    this key or its casefolded text.
    """
    kind, value = classify_query(query)
    identity = f"{kind}:{value.casefold()}"
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()
