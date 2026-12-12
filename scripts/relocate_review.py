"""Write a relocated copy of a review JSON without changing the original.

Rewrites absolute-path strings and object keys under one specified checkout
root. Optionally checks snapshot hashes recorded as path/sha256 pairs or as
absolute-path-to-SHA-256 mappings. This creates a new review, not an original
historical manifest.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def relocate(value, old_root: str, new_root: Path, count: list):
    if isinstance(value, str):
        if value != old_root and not value.startswith(old_root + "/"):
            return value
        suffix = PurePosixPath(value[len(old_root):].lstrip("/"))
        if ".." in suffix.parts:
            raise ValueError(f"Path contains '..': {value}")
        mapped = new_root.joinpath(*suffix.parts).resolve()
        if not mapped.is_relative_to(new_root):
            raise ValueError(f"Mapped path escapes the new root: {value}")
        count[0] += 1
        return str(mapped)
    if isinstance(value, list):
        return [relocate(item, old_root, new_root, count) for item in value]
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            new_key = relocate(key, old_root, new_root, count)
            if new_key in result:
                raise ValueError(f"Relocating object keys creates a duplicate: {new_key}")
            result[new_key] = relocate(item, old_root, new_root, count)
        return result
    return value


def snapshot_assertions(value, assertions: dict):
    def add(path, expected):
        previous = assertions.setdefault(path, expected)
        if previous != expected:
            raise ValueError(f"Conflicting snapshot hashes: {path}")

    if isinstance(value, list):
        for item in value:
            snapshot_assertions(item, assertions)
    elif isinstance(value, dict):
        if (isinstance(value.get("path"), str) and
                isinstance(value.get("sha256"), str) and SHA256.fullmatch(value["sha256"])):
            add(value["path"], value["sha256"])
        for key, item in value.items():
            if key.startswith("/") and isinstance(item, str) and SHA256.fullmatch(item):
                add(key, item)
            snapshot_assertions(item, assertions)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Original review JSON")
    parser.add_argument("output", type=Path, help="New review JSON; must not exist")
    parser.add_argument("--from-root", required=True, help="Absolute root recorded in the review")
    parser.add_argument("--to-root", required=True, type=Path, help="Current checkout/data root")
    parser.add_argument("--check-snapshots", action="store_true", help="Check recognized snapshot assertions before writing")
    args = parser.parse_args()
    old_root = args.from_root.rstrip("/")
    if not PurePosixPath(old_root).is_absolute() or ".." in PurePosixPath(old_root).parts:
        parser.error("--from-root must be an absolute non-root path without '..'")
    new_root = args.to_root.resolve()
    try:
        original_bytes = args.input.read_bytes()
        count = [0]
        relocated = relocate(json.loads(original_bytes), old_root, new_root, count)
        if not count[0]:
            raise ValueError("No strings or object keys matched --from-root")
        assertions = {}
        if args.check_snapshots:
            snapshot_assertions(relocated, assertions)
            for path, expected in assertions.items():
                if file_digest(Path(path)) != expected:
                    raise ValueError(f"Snapshot hash mismatch: {path}")
        output_bytes = (json.dumps(relocated, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        with args.output.open("xb") as stream:
            stream.write(output_bytes)
        print(json.dumps({"input_sha256": hashlib.sha256(original_bytes).hexdigest(),
                          "output_sha256": hashlib.sha256(output_bytes).hexdigest(),
                          "relocated_entries": count[0],
                          "snapshot_hashes_checked": len(assertions)}, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
