"""Check that data helpers preserve existing files and reject bad snapshots."""

import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import fetch_reference_data


class Response(io.BytesIO):
    def geturl(self):
        return "https://example.test/file"


class DownloadSafetyTest(unittest.TestCase):
    def test_verified_download_reuse_and_conflicting_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            body = b"pinned source"
            item = {"id": "sample", "path": "inputs/source.dat", "url": "https://example.test/file",
                    "citation_url": "https://example.test/citation", "bytes": len(body),
                    "sha256": hashlib.sha256(body).hexdigest()}
            with patch.object(fetch_reference_data, "urlopen", return_value=Response(body)):
                result = fetch_reference_data.fetch(item, root)
            self.assertEqual(result["status"], "downloaded_and_verified")
            target = root / item["path"]
            self.assertEqual(target.read_bytes(), body)
            with patch.object(fetch_reference_data, "urlopen", side_effect=AssertionError("unexpected network")):
                self.assertEqual(fetch_reference_data.fetch(item, root)["status"], "already_verified")
            target.write_bytes(b"existing different data")
            with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
                fetch_reference_data.fetch(item, root)
            self.assertEqual(target.read_bytes(), b"existing different data")

    def test_invalid_download_and_path_leave_no_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            item = {"id": "sample", "path": "inputs/source.dat", "url": "https://example.test/file",
                    "citation_url": "https://example.test/citation", "bytes": 4,
                    "sha256": hashlib.sha256(b"good").hexdigest()}
            with (patch.object(fetch_reference_data, "urlopen", return_value=Response(b"oops")),
                  self.assertRaisesRegex(ValueError, "do not match")):
                fetch_reference_data.fetch(item, root)
            self.assertFalse((root / item["path"]).exists())
            self.assertEqual(list((root / "inputs").iterdir()), [])
            with self.assertRaisesRegex(ValueError, "Invalid manifest path"):
                fetch_reference_data.destination_for(root, "../outside")


class RelocateSafetyTest(unittest.TestCase):
    def test_relocates_keys_and_checks_snapshots_without_altering_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            snapshot = root / "snapshots" / "source.json"
            snapshot.parent.mkdir()
            snapshot.write_bytes(b"snapshot")
            old = "/historical/checkout"
            old_path = old + "/snapshots/source.json"
            sha256 = hashlib.sha256(b"snapshot").hexdigest()
            review = root / "review.json"
            original = json.dumps({"snapshots": {old_path: sha256},
                                   "item": {"path": old_path, "sha256": sha256}})
            review.write_text(original)
            output = root / "relocated.json"
            command = [sys.executable, str(SCRIPTS / "relocate_review.py"), str(review), str(output),
                       "--from-root", old, "--to-root", str(root), "--check-snapshots"]
            subprocess.run(command, check=True, capture_output=True, text=True)
            result = json.loads(output.read_text())
            self.assertEqual(result["snapshots"], {str(snapshot): sha256})
            self.assertEqual(result["item"]["path"], str(snapshot))
            self.assertEqual(review.read_text(), original)
            self.assertNotEqual(subprocess.run(command, check=False, capture_output=True).returncode, 0)
            snapshot.write_bytes(b"changed")
            output.unlink()
            self.assertNotEqual(subprocess.run(command, check=False, capture_output=True).returncode, 0)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
