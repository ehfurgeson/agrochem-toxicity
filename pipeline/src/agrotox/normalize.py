"""Conservative extraction of numeric toxicity results and uncertainty."""

import math
import re
from typing import cast

from .contracts import ParsedValue, ValueQualifier

NUMBER = r"(?:(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
MASS = r"(?:mg|ug|[µμ]g|g)"
UNIT = (
    rf"(?:{MASS}\s*(?:/\s*kg|kg\s*-\s*1)(?:\s+(?:bw|body\s*weight))?"
    rf"|{MASS}\s*(?:/\s*l|l\s*-\s*1)|ppm)(?![\w/^%\-])"
)
RESULT = re.compile(
    rf"(?<![\w.,/+\-−‐‑‒–—<>=≤≥])(?P<qualifier>>=|<=|≥|≤|>|<|=)?\s*"
    rf"(?P<lower>{NUMBER})(?:\s*(?:[-–—]|\bto\b)\s*(?P<upper>{NUMBER}))?"
    rf"\s*(?P<unit>{UNIT})",
    re.IGNORECASE,
)
ENDPOINT_LABEL = re.compile(r"\b(?:LD|LC|EC)\s*50\b", re.IGNORECASE)
DURATION_CONTEXT = re.compile(
    rf"(?<![\w.,]){NUMBER}\s*(?:hours?|hrs?|h|days?|d)\b", re.IGNORECASE,
)
UNSUPPORTED_PROSE = re.compile(
    r"[~≈≃≅∼∞±]|\+\s*/\s*-|\b(?:about|approx(?:imately|imate|imation)?|around|"
    r"roughly|estimated?|circa|ca|"
    r"nan|inf(?:inity)?)\b|\b(?:less|greater|more|fewer)\s+than\b|"
    r"\b(?:at\s+(?:least|most)|up\s+to)\b",
    re.IGNORECASE,
)


def _positive_number(token: str) -> float | None:
    value = float(token.replace(",", ""))
    return value if math.isfinite(value) and value > 0 else None


def parse_value(text: str | None) -> ParsedValue | None:
    """Extract one positive finite exact value, inequality threshold, or range.

    Unsupported, approximate, malformed, and ambiguous results return None.
    Endpoint labels and explicit hour/day durations may accompany the result;
    other unconsumed numbers cause rejection. Preserve raw units without conversion.
    """
    if text is None:
        return None
    if not isinstance(text, str):
        raise TypeError("Toxicity result text must be a string or None")
    if UNSUPPORTED_PROSE.search(text):
        return None
    # Preserve positions so unit text still comes directly from the input.
    masked = ENDPOINT_LABEL.sub(lambda match: " " * len(match.group()), text)
    matches = list(RESULT.finditer(masked))
    if len(matches) != 1:
        return None
    match = matches[0]
    prefix = masked[:match.start()].rstrip()
    while prefix.endswith(("(", "[")):
        prefix = prefix[:-1].rstrip()
    if prefix.endswith(tuple("+-−‐‑‒–—<>=≤≥")):
        return None
    if re.search(
        r"\b(?:below|above|under|over|to|or|minus|negative|exceeds?)$", prefix, re.IGNORECASE,
    ):
        return None
    if re.match(r"\s+(?:per|bw|body\s*weight)\b", masked[match.end():], re.IGNORECASE):
        return None
    remainder = masked[:match.start()] + masked[match.end():]
    remainder = DURATION_CONTEXT.sub("", remainder)
    if any(character.isnumeric() for character in remainder) or re.search(r"[<>=≤≥]", remainder):
        return None
    lower = _positive_number(match.group("lower"))
    if lower is None:
        return None
    upper_token = match.group("upper")
    qualifier = match.group("qualifier")
    upper = _positive_number(upper_token) if upper_token is not None else None
    if upper_token is not None:
        if qualifier is not None or upper is None or upper <= lower:
            return None
        return {
            "value_numeric": None, "value_lower": lower, "value_upper": upper,
            "qualifier": "range", "unit_raw": match.group("unit"),
        }
    scalar_qualifier = cast(ValueQualifier, {"≥": ">=", "≤": "<="}.get(qualifier, qualifier or "="))
    return {
        "value_numeric": lower, "value_lower": None, "value_upper": None,
        "qualifier": scalar_qualifier,
        "unit_raw": match.group("unit"),
    }
