"""Shared standard units for supported normalized comparison endpoints."""

from types import MappingProxyType

ENDPOINT_UNITS = MappingProxyType({
    "LD50": "mg/kg",
    "LC50": "mg/L",
    "EC50": "mg/L",
})
