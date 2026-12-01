"""Deterministic contract tests for the local metadata utility, not agent evaluation."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from local_inventory import inventory


class InventoryTests(unittest.TestCase):
    def fake(self, name, version):
        return SimpleNamespace(metadata={"Name": name}, version=version)

    @patch("local_inventory.metadata.distributions")
    @patch("local_inventory.shutil.which")
    def test_no_requested_probes(self, which, dists):
        out = inventory()
        self.assertEqual(out["distribution_enumeration"], "NOT_REQUESTED")
        which.assert_not_called()
        dists.assert_not_called()

    @patch("local_inventory.metadata.distributions")
    def test_normalized_names_and_absence(self, dists):
        dists.return_value = [self.fake("Foo_Bar", "1.0"), self.fake("unrelated", "2")]
        rows = inventory(["foo-bar", "FOO_BAR", "missing"])["distributions"]
        self.assertEqual(rows, [
            {"distribution": "foo-bar", "status": "METADATA_FOUND", "versions": ["1.0"]},
            {"distribution": "missing", "status": "NOT_FOUND_IN_METADATA", "versions": []},
        ])

    @patch("local_inventory.metadata.distributions")
    def test_multiple_versions(self, dists):
        dists.return_value = [self.fake("demo", "1"), self.fake("demo", "1"), self.fake("DEMO", "2")]
        self.assertEqual(inventory(["demo"])["distributions"], [
            {"distribution": "demo", "status": "MULTIPLE_METADATA_VERSIONS", "versions": ["1", "2"]}
        ])

    @patch("local_inventory.metadata.distributions")
    def test_incomplete_enumeration(self, dists):
        dists.side_effect = OSError("not readable")
        out = inventory(["example"])
        self.assertEqual(out["distribution_enumeration"], "INCOMPLETE")
        self.assertEqual(out["distributions"][0]["status"], "ENUMERATION_INCOMPLETE")

    @patch("local_inventory.metadata.distributions")
    def test_malformed_metadata(self, dists):
        dists.return_value = [self.fake("test", "bad\nmetadata"), self.fake("other", "1")]
        out = inventory(["test"], all_distributions=True)
        self.assertEqual(out["metadata_errors"], 1)
        self.assertEqual(out["distributions"], [
            {"distribution": "other", "status": "METADATA_FOUND", "versions": ["1"]},
            {"distribution": "test", "status": "ENUMERATION_INCOMPLETE", "versions": []},
        ])

    @patch("local_inventory.shutil.which")
    def test_command_lookup_only(self, which):
        which.side_effect = ["/some/local/path/a", None, OSError("unavailable")]
        out = inventory(commands=["a", "b", "c"])
        self.assertEqual(out["commands"], [
            {"command": "a", "status": "PATH_LOOKUP_FOUND"},
            {"command": "b", "status": "NOT_FOUND_ON_PATH"},
            {"command": "c", "status": "LOOKUP_UNRESOLVED"},
        ])
        self.assertNotIn("/some/local/path/a", str(out))

    @patch("local_inventory.metadata.distributions")
    @patch("local_inventory.shutil.which")
    def test_reject_paths_and_arguments_before_probing(self, which, dists):
        for bad in ("../example", "/tmp/demo", "python -V", "x;y", "", "--help"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                inventory(["demo"], commands=[bad])
        which.assert_not_called()
        dists.assert_not_called()

    @patch("local_inventory.metadata.distributions")
    def test_broad_metadata_only_when_requested(self, dists):
        dists.return_value = [self.fake("A", "1"), self.fake("B", "2")]
        out = inventory(all_distributions=True)
        self.assertTrue(out["all_distributions_requested"])
        self.assertEqual([row["distribution"] for row in out["distributions"]], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
