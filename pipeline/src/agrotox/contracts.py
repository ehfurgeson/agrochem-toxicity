"""Shared input record types."""

from typing import NotRequired, TypedDict


class Query(TypedDict):
    """Curated input retaining its trimmed display spelling apart from identity.

    When equivalent inputs are combined, retain the first query spelling.
    Canonical keys are derived separately with ``inputs.query_key``.
    """

    query: str
    chemical_group: NotRequired[str]
    subgroup: NotRequired[str]
    hrac_group: NotRequired[str]
    source_note: NotRequired[str]
