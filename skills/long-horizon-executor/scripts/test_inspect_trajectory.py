import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from inspect_trajectory import inspect


def fixture():
    g = {"project_id": "P", "goal_id": "G", "goal_revision": "r1",
         "objective": "Establish the target property", "source": "synthetic fixture"}
    a = {k: g[k] for k in ("project_id", "goal_id", "goal_revision")}
    a.update(target_id="q", operation_id="op", input_revision="i1", assumptions_revision="p1", access_scope_id="local-q", access_revision="a1")
    event = dict(a, event_id="e1", bridge="DIRECT", result_kind="NO_CHANGE", evidence_ref="fixture", actual_result="same result")
    proposal = dict(a, bridge="DIRECT", bridge_reason="addresses q", authorization="AUTHORIZED", authorization_basis="fixture assumption only", expected_result="property q")
    return {"schema_version": 1, "goal": g, "history": [event], "proposal": proposal}


def codes(s):
    return {x["code"] for x in inspect(s)["review_signals"]}


class TrajectoryTests(unittest.TestCase):
    def test_unchanged_operation(self):
        self.assertIn("MATCHING_PRIOR_OPERATION_REVIEW", codes(fixture()))

    def test_branch_rename_does_not_hide_repeat(self):
        s = fixture(); s["proposal"]["branch_id"] = "new-branch"; s["history"][0]["branch_id"] = "old"
        self.assertEqual(inspect(s)["matching_attempt_ids"], ["e1"])

    def test_changed_inputs_are_not_identical(self):
        s = fixture(); s["proposal"]["input_revision"] = "i2"
        self.assertEqual(inspect(s)["matching_attempt_ids"], [])

    def test_changed_premises(self):
        s = fixture(); s["proposal"]["assumptions_revision"] = "p2"
        self.assertEqual(inspect(s)["matching_attempt_ids"], [])

    def test_target_change(self):
        s = fixture(); s["proposal"]["target_id"] = "q2"
        self.assertNotIn("MATCHING_PRIOR_OPERATION_REVIEW", codes(s))

    def test_cross_project_target(self):
        s = fixture(); s["proposal"]["project_id"] = "Q"
        self.assertIn("TARGET_PROJECT_MISMATCH", codes(s))

    def test_foreign_source_is_not_target_drift(self):
        s = fixture(); s["proposal"]["source_project_id"] = "Q"; s["proposal"]["operation_id"] = "transfer"
        self.assertNotIn("TARGET_PROJECT_MISMATCH", codes(s))

    def test_goal_revision(self):
        s = fixture(); s["proposal"]["goal_revision"] = "r2"
        self.assertIn("GOAL_REVISION_MISMATCH", codes(s))

    def test_explicit_authorized_new_goal(self):
        s = fixture(); s["goal"]["goal_revision"] = "r2"; s["proposal"]["goal_revision"] = "r2"; s["history"] = []
        self.assertEqual(codes(s), set())

    def test_permission_not_inferred(self):
        s = fixture(); s["proposal"]["authorization"] = "UNKNOWN"
        self.assertIn("AUTHORIZATION_UNESTABLISHED", codes(s)); self.assertFalse(inspect(s)["execution_authorized"])

    def test_denial_not_cleared_by_repeat_reason(self):
        s = fixture(); s["history"][0].update(result_kind="BLOCKED", blocker_kind="HOST_DENIAL", reentry_condition="new host-authorized access")
        s["proposal"].update(repeat_reason="OWNER_REQUEST", repeat_justification="repeat requested")
        self.assertIn("UNCHANGED_ACCESS_BLOCKER", codes(s))

    def test_denial_not_cleared_by_admin_note(self):
        s = fixture(); e = s["history"][0]; e.update(result_kind="BLOCKED", blocker_kind="PERMISSION", reentry_condition="permission changes")
        s["history"].append(dict(e, event_id="e2", result_kind="ADMIN_ONLY"))
        self.assertIn("UNCHANGED_ACCESS_BLOCKER", codes(s))

    def test_denial_survives_changed_method_and_input(self):
        s = fixture(); s["history"][0].update(result_kind="BLOCKED", blocker_kind="HOST_DENIAL", reentry_condition="actual access changes")
        s["proposal"].update(operation_id="new-interface", input_revision="i2")
        self.assertEqual(inspect(s)["matching_attempt_ids"], [])
        self.assertIn("UNCHANGED_ACCESS_BLOCKER", codes(s))

    def test_distinct_permitted_operation_not_same_denial(self):
        s = fixture(); s["history"][0].update(result_kind="BLOCKED", blocker_kind="HOST_DENIAL", reentry_condition="actual access changes")
        s["proposal"].update(operation_id="local-analysis", access_scope_id="authorized-export-analysis")
        self.assertNotIn("UNCHANGED_ACCESS_BLOCKER", codes(s)); self.assertFalse(inspect(s)["execution_authorized"])

    def test_uncertain_effect_survives_changed_method(self):
        s = fixture(); s["history"][0].update(result_kind="OUTCOME_UNKNOWN", effect_id="send-once")
        s["proposal"].update(operation_id="retry-via-other-method", input_revision="i2", effect_id="send-once")
        self.assertIn("RECONCILE_UNCERTAIN_EFFECT", codes(s))

    def test_changed_access_does_not_authorize(self):
        s = fixture(); s["proposal"]["access_revision"] = "a2"; s["proposal"]["authorization"] = "UNKNOWN"
        self.assertEqual(inspect(s)["matching_attempt_ids"], []); self.assertIn("AUTHORIZATION_UNESTABLISHED", codes(s))

    def test_uncertain_effect(self):
        s = fixture(); s["history"][0]["result_kind"] = "OUTCOME_UNKNOWN"
        self.assertIn("RECONCILE_UNCERTAIN_EFFECT", codes(s))

    def test_uncertain_effect_survives_later_report(self):
        s = fixture(); e = s["history"][0]; e["result_kind"] = "OUTCOME_UNKNOWN"; s["history"].append(dict(e, event_id="e2", result_kind="ADMIN_ONLY"))
        self.assertIn("RECONCILE_UNCERTAIN_EFFECT", codes(s))

    def test_reproduction_is_not_automatic_failure(self):
        s = fixture(); s["proposal"].update(repeat_reason="REPRODUCTION", repeat_justification="independent check of a consequential result")
        self.assertIn("REPEAT_JUSTIFICATION_DECLARED", codes(s)); self.assertNotIn("MATCHING_PRIOR_OPERATION_REVIEW", codes(s))

    def test_multiple_admin_steps(self):
        s = fixture(); s["history"].append(dict(s["history"][0], event_id="e2", result_kind="ADMIN_ONLY", operation_id="other"))
        self.assertIn("CUMULATIVE_PROGRESS_REVIEW", codes(s))

    def test_negative_result_is_progress(self):
        s = fixture(); s["history"].append(dict(s["history"][0], event_id="e2", result_kind="NEW_NEGATIVE_RESULT"))
        self.assertEqual(inspect(s)["trailing_non_substantive_or_secondary_ids"], [])

    def test_enabling_result_is_progress(self):
        s = fixture(); s["history"].append(dict(s["history"][0], event_id="e2", result_kind="ENABLING_RESULT", bridge="ENABLING"))
        self.assertEqual(inspect(s)["trailing_non_substantive_or_secondary_ids"], [])

    def test_secondary_result_does_not_reset_goal_progress(self):
        s = fixture(); s["history"].append(dict(s["history"][0], event_id="e2", result_kind="TARGET_RESULT", bridge="SECONDARY"))
        self.assertIn("CUMULATIVE_PROGRESS_REVIEW", codes(s))

    def test_open_exploration_is_not_drift(self):
        s = fixture(); s["proposal"].update(bridge="AUTHORIZED_EXPLORATION", operation_id="new-mechanism")
        self.assertNotIn("GOAL_BRIDGE_REVIEW", codes(s))

    def test_unknown_bridge(self):
        s = fixture(); s["proposal"]["bridge"] = "UNKNOWN"; self.assertIn("GOAL_BRIDGE_REVIEW", codes(s))

    def test_duplicate_event_rejected(self):
        s = fixture(); s["history"].append(copy.deepcopy(s["history"][0])); self.assertRaises(ValueError, inspect, s)

    def test_out_of_scope_history_rejected(self):
        s = fixture(); s["history"][0]["project_id"] = "Q"; self.assertRaises(ValueError, inspect, s)

    def test_unknown_identifier_rejected(self):
        s = fixture(); s["proposal"]["input_revision"] = "unknown"; self.assertRaises(ValueError, inspect, s)

    def test_no_history_not_success(self):
        s = fixture(); s["history"] = []; out = inspect(s); self.assertEqual(out["verdict"], "ADVISORY_ONLY"); self.assertFalse(out["execution_authorized"])

    def test_cli_and_no_input_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"input.json"; raw = json.dumps(fixture()); p.write_text(raw)
            r = subprocess.run([sys.executable, str(Path(__file__).with_name("inspect_trajectory.py")), str(p)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual(json.loads(r.stdout)["verdict"], "ADVISORY_ONLY"); self.assertEqual(p.read_text(), raw)

    def test_cli_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"input.json"; p.write_text("{}")
            r = subprocess.run([sys.executable, str(Path(__file__).with_name("inspect_trajectory.py")), str(p)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)

if __name__ == "__main__":
    unittest.main()
