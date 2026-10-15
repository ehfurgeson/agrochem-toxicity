"""Explicit raw storage paths and atomic JSON replacement."""

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Literal

from .identity import compound_key
from .inputs import query_key


def query_path(root: Path, query: str) -> Path:
    """Locate a query alias under the caller's data root without creating it."""
    return root / "raw" / "pubchem" / "queries" / f"{query_key(query)}.json"


def compound_path(
    root: Path, cid: int, component: Literal["properties", "toxicity", "metadata"]
) -> Path:
    """Locate a validated CID bundle component without creating directories."""
    if cid is None:
        raise ValueError("Storage requires a resolved CID")
    compound_key(cid, "")
    if component not in {"properties", "toxicity", "metadata"}:
        raise ValueError(f"Unsupported snapshot component: {component!r}")
    return root / "raw" / "pubchem" / str(cid) / f"{component}.json"


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Publish UTF-8 JSON by replacing the destination with a complete sibling.

    Create parents and use a unique temporary file on the destination filesystem.
    Serialization, write, and replacement failures preserve any prior destination
    and remove the temporary file. Atomicity applies to one file, not a bundle.
    Nonfinite floats are rejected rather than emitting nonstandard JSON.
    """
    path.parent.mkdir(parents = True, exist_ok = True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode = "w", encoding = "utf-8", newline = "\n",
            dir = path.parent, prefix = ".agrotox-", suffix = ".tmp", delete = False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump(payload, stream, ensure_ascii = False, allow_nan = False, indent = 2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok = True)
