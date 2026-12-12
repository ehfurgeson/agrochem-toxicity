"""List or download selected, checksum-pinned research source files.

The script never extracts archives or overwrites an existing file. The manifest
describes only a subset of the inputs needed by the historical analyses.
"""

import argparse
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse, urlsplit
from urllib.request import Request, urlopen

MANIFEST = Path(__file__).resolve().parents[1] / "docs/data/downloads.json"
CHUNK_SIZE = 1024 * 1024


def digest(path: Path) -> tuple[int, str]:
    size = 0
    sha256 = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(CHUNK_SIZE):
            size += len(block)
            sha256.update(block)
    return size, sha256.hexdigest()


def destination_for(root: Path, relative: str) -> Path:
    path = PurePosixPath(relative)
    if path.is_absolute() or not path.parts or any(part in {".", ".."} for part in path.parts):
        raise ValueError(f"Invalid manifest path: {relative}")
    destination = root.joinpath(*path.parts)
    if not destination.resolve().is_relative_to(root):
        raise ValueError(f"Path escapes the data root: {relative}")
    return destination


def fetch(item: dict, root: Path) -> dict:
    destination = destination_for(root, item["path"])
    expected = (item["bytes"], item["sha256"])
    receipt = {
        "id": item["id"],
        "path": str(destination),
        "citation_url": item["citation_url"],
        "requested_url": item["url"],
        "expected_bytes": expected[0],
        "expected_sha256": expected[1],
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),  # noqa: UP017 - Python 3.9 support
    }
    if destination.exists() or destination.is_symlink():
        if not destination.is_file() or digest(destination) != expected:
            raise ValueError(f"Existing file differs; refusing to overwrite: {destination}")
        return {**receipt, "status": "already_verified"}

    if urlparse(item["url"]).scheme != "https":
        raise ValueError(f"Only HTTPS source URLs are supported: {item['id']}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Recheck after creating parents, including any existing symlinks.
    destination = destination_for(root, item["path"])
    fd, temporary_name = tempfile.mkstemp(prefix=".agrotox-download-", dir=destination.parent)
    temporary = Path(temporary_name)
    try:
        request = Request(item["url"], headers={"User-Agent": "agrochem-toxicity-data-fetch/1.0"})
        with os.fdopen(fd, "wb") as output, urlopen(request, timeout=120) as response:
            if urlparse(response.geturl()).scheme != "https":
                raise ValueError("Provider redirected to a non-HTTPS URL")
            # Provider redirects may contain short-lived signed query parameters.
            receipt["resolved_url"] = urlsplit(response.geturl())._replace(query="", fragment="").geturl()
            size = 0
            sha256 = hashlib.sha256()
            while block := response.read(CHUNK_SIZE):
                size += len(block)
                if size > expected[0]:
                    raise ValueError("Download exceeds the recorded size")
                sha256.update(block)
                output.write(block)
        if (size, sha256.hexdigest()) != expected:
            raise ValueError("Downloaded bytes do not match the recorded size and SHA-256")
        # An atomic hard link fails if another process created the destination.
        os.link(temporary, destination)
        return {**receipt, "status": "downloaded_and_verified"}
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List available source IDs and exit")
    parser.add_argument("--id", action="append", default=[], help="Source file ID; repeat to select several")
    parser.add_argument("--data-root", type=Path, help="Root under which the recorded paths are created")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = {item["id"]: item for item in manifest["files"]}
    if len(items) != len(manifest["files"]):
        parser.error("Duplicate source IDs in download manifest")
    if args.list:
        for item in items.values():
            print(f"{item['id']}\t{item['bytes']} bytes\t{item['path']}\t{item['citation_url']}")
        return 0
    if not args.id or args.data_root is None:
        parser.error("Specify --list, or at least one --id and --data-root")
    unknown = set(args.id) - items.keys()
    if unknown:
        parser.error(f"Unknown source IDs: {', '.join(sorted(unknown))}")
    root = args.data_root.resolve()
    failed = False
    for source_id in dict.fromkeys(args.id):
        try:
            print(json.dumps(fetch(items[source_id], root), ensure_ascii=False), flush=True)
        except (OSError, ValueError) as error:
            failed = True
            print(json.dumps({"id": source_id, "status": "error", "message": str(error)}),
                  file=sys.stderr, flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
