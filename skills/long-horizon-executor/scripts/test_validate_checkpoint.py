#!/usr/bin/env python3
"""Unit tests for checkpoint structural guards; not model behavior tests."""

import copy
import unittest
from validate_checkpoint import validate

BASE = {
    "schema_version": 1, "project": "demo", "goal": "Verified deliverable",
    "authority": "user-authorized local analysis", "next_exact_action": "run task T2 acceptance",
    "tasks": [
        {"id": "T1", "title": "Set up", "status": "VERIFIED_DONE", "depends_on": [],
         "acceptance": "Local checker passed", "evidence": [
            {"kind": "LOCAL_CHECKED", "ref": "test.log", "result": "passed"}], "notes": ""},
        {"id": "T2", "title": "Check output", "status": "PENDING", "depends_on": ["T1"],
         "acceptance": "independent check", "evidence": [], "notes": ""},
    ],
}


class CheckpointTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(copy.deepcopy(BASE)), [])

    def test_reject_source_report_as_verification(self):
        d = copy.deepcopy(BASE)
        d["tasks"][0]["evidence"][0]["kind"] = "SOURCE_REPORTED"
        self.assertTrue(any("no located checked evidence" in s for s in validate(d)))

    def test_reject_missing_proof_location(self):
        d = copy.deepcopy(BASE)
        d["tasks"][0]["evidence"][0]["ref"] = "  "
        self.assertTrue(validate(d))

    def test_reject_unmet_dependency(self):
        d = copy.deepcopy(BASE)
        d["tasks"][1]["status"] = "VERIFIED_DONE"
        d["tasks"][1]["evidence"] = [{"kind": "LOCAL_CHECKED", "ref": "b.log", "result": "pass"}]
        d["tasks"][0]["status"] = "BLOCKED"
        d["tasks"][0]["notes"] = "external unavailable"
        self.assertTrue(any("not verified" in s for s in validate(d)))

    def test_allow_provisional_parallel_to_blocker(self):
        d = copy.deepcopy(BASE)
        d["tasks"][0]["status"] = "BLOCKED"
        d["tasks"][0]["notes"] = "authorization needed"
        d["tasks"][1]["status"] = "PROVISIONAL"
        self.assertEqual(validate(d), [])

    def test_reject_in_progress_blocked_dependency(self):
        d = copy.deepcopy(BASE)
        d["tasks"][0]["status"] = "BLOCKED"
        d["tasks"][0]["notes"] = "data missing"
        d["tasks"][1]["status"] = "IN_PROGRESS"
        self.assertTrue(any("unmet dependencies" in s for s in validate(d)))

    def test_reject_cycle(self):
        d = copy.deepcopy(BASE)
        d["tasks"][0]["depends_on"] = ["T2"]
        self.assertTrue(any("cycle detected" in s for s in validate(d)))

    def test_reject_missing_dependency(self):
        d = copy.deepcopy(BASE)
        d["tasks"][1]["depends_on"] = ["T99"]
        self.assertTrue(any("missing dependency" in s for s in validate(d)))

    def test_reject_duplicate(self):
        d = copy.deepcopy(BASE)
        d["tasks"][1]["id"] = "T1"
        self.assertTrue(any("duplicate task id" in s for s in validate(d)))

    def test_reject_empty_goal(self):
        d = copy.deepcopy(BASE)
        d["goal"] = "  "
        self.assertTrue(any("goal" in s for s in validate(d)))

    def test_reject_blocked_without_reason(self):
        d = copy.deepcopy(BASE)
        d["tasks"][0]["status"] = "BLOCKED"
        d["tasks"][0]["notes"] = ""
        self.assertTrue(any("requires an explicit blocker" in s for s in validate(d)))


if __name__ == "__main__":
    unittest.main()
