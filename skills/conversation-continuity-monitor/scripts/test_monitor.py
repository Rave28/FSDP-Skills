#!/usr/bin/env python3
"""Local mechanical tests. Do not imply live Skill behavior is validated."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from monitor import measure, seal, verify


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.a = self.root / "state.md"
        self.b = self.root / "nested" / "anchors.md"
        self.b.parent.mkdir()
        self.a.write_text("first\n", encoding="utf-8")
        self.b.write_text("second", encoding="utf-8")

    def test_exact_unicode_measurement(self):
        text = "abc\r\n\u0633\u0644\u0627\u0645 \U0001f600"
        self.a.write_bytes(text.encode("utf-8"))
        result = measure(self.a, "partial")
        self.assertEqual(result["utf8_bytes"], len(text.encode("utf-8")))
        self.assertEqual(result["unicode_code_points"], len(text))
        self.assertEqual(result["whitespace_separated_words"], 3)
        self.assertEqual(result["remaining_chat_capacity"], "UNKNOWN")
        self.assertNotIn("heuristic_token_estimate", result)

    def test_estimate_explicit(self):
        self.a.write_text("12345678", encoding="utf-8")
        result = measure(self.a, "excerpt", 4)
        self.assertEqual(result["heuristic_token_estimate"]["estimate"], 2)
        self.assertEqual(result["remaining_chat_capacity"], "UNKNOWN")

    def test_invalid_ratio(self):
        for value in (0, -1, float("nan"), float("inf"), 5e-324):
            with self.subTest(value=value), self.assertRaises(ValueError):
                measure(self.a, "partial", value)

    def test_invalid_utf8(self):
        self.a.write_bytes(b"\xff")
        with self.assertRaises(UnicodeDecodeError):
            measure(self.a, "excerpt")

    def test_seal_verify_and_no_overwrite(self):
        out = seal(self.root, ["state.md", "nested/anchors.md"])
        self.assertEqual(out["files_sealed"], 2)
        checked = verify(self.root)
        self.assertEqual(checked["status"], "BYTE_MATCH")
        self.assertEqual(checked["files_matched"], 2)
        self.assertEqual(out["manifest_sha256"], checked["manifest_sha256"])
        with self.assertRaises(FileExistsError):
            seal(self.root, ["state.md"])

    def test_modified_and_missing(self):
        seal(self.root, ["state.md", "nested/anchors.md"])
        self.a.write_text("other\n", encoding="utf-8")  # same size, different hash
        self.b.unlink()
        checked = verify(self.root)
        self.assertEqual(checked["status"], "FAIL")
        self.assertEqual(checked["files_matched"], 0)
        self.assertEqual({r["status"] for r in checked["results"]}, {"MISMATCH", "UNREADABLE_OR_INVALID"})

    def test_unsafe_paths_and_duplicates(self):
        for names in (["../state.md"], [str(self.a)], ["./state.md"], ["nested//anchors.md"],
                      ["C:/state.md"], ["state.md", "state.md"], ["MANIFEST.json"], ["nested"], []):
            with self.subTest(names=names), self.assertRaises(ValueError):
                seal(self.root, names)
        self.assertFalse((self.root / "MANIFEST.json").exists())

    def test_symlink_rejected(self):
        (self.root / "alias.md").symlink_to(self.a)
        with self.assertRaises(ValueError):
            seal(self.root, ["alias.md"])
        seal(self.root, ["state.md"])
        self.a.unlink()
        self.a.symlink_to(self.b)
        self.assertEqual(verify(self.root)["status"], "FAIL")

    def test_tampered_manifest_entry(self):
        seal(self.root, ["state.md"])
        path = self.root / "MANIFEST.json"
        record = json.loads(path.read_text())
        record["files"][0]["path"] = "../outside.md"
        path.write_text(json.dumps(record))
        self.assertEqual(verify(self.root)["status"], "FAIL")
        record["files"].append(record["files"][0])
        path.write_text(json.dumps(record))
        with self.assertRaises(ValueError):
            verify(self.root)

    def test_manifest_malformed_json_keys(self):
        (self.root / "MANIFEST.json").write_text('{"format":"a","format":"b"}')
        with self.assertRaises(ValueError):
            verify(self.root)

    def test_custom_manifest_and_cli_exit(self):
        seal(self.root, ["state.md"], "nested/custom.json")
        self.assertEqual(verify(self.root, "nested/custom.json")["status"], "BYTE_MATCH")
        self.a.unlink()
        script = Path(__file__).with_name("monitor.py")
        proc = subprocess.run([sys.executable, "-B", str(script), "verify", str(self.root), "--manifest", "nested/custom.json"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(json.loads(proc.stdout)["status"], "FAIL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
