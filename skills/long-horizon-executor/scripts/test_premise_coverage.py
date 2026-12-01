import copy
import itertools
import unittest

from test_inspect_trajectory import fixture, codes
from inspect_trajectory import inspect


def review_fixture():
    state = fixture()
    first = state["history"][0]
    first.update(operation_id="individual-byte-check", result_kind="TARGET_RESULT")
    state["history"].append(dict(first, event_id="e2", operation_id="individual-payload-check"))
    state["proposal"]["operation_id"] = "another-individual-inspection"
    state["premise_review"] = {
        "target_id": "q",
        "premise_id": "pair-is-compatible",
        "revision": "question-v1",
        "evidence": [
            {"event_id": "e1", "unit": "byte-check", "revision": "question-v1", "bearing": "CONDITIONAL"},
            {"event_id": "e2", "unit": "payload-check", "revision": "question-v1", "bearing": "CONDITIONAL"},
        ],
        "proposal": {"kind": "CONDITIONAL"},
        "dependencies": {"joint": ["pair-is-compatible"], "decision": ["joint"],
                         "independent": [], "unknown-basis": None, "downstream-unknown": ["unknown-basis"]},
    }
    return state


def review(state):
    return inspect(state)["premise_review"]


class PremiseCoverageTests(unittest.TestCase):
    def test_distinct_operations_can_repeat_one_blind_premise(self):
        state = review_fixture()
        report = inspect(state)
        self.assertEqual(report["matching_attempt_ids"], [])
        self.assertEqual(report["premise_review"]["signals"], ["SHARED_PREMISE_UNRESOLVED"])

    def test_retelling_one_check_does_not_make_two_checks(self):
        state = review_fixture()
        state["premise_review"]["evidence"][1]["unit"] = "byte-check"
        self.assertEqual(review(state)["signals"], [])

    def test_distinct_receipts_from_one_operation_do_not_imply_distinct_methods(self):
        state = review_fixture()
        state["history"][1]["operation_id"] = state["history"][0]["operation_id"]
        self.assertEqual(review(state)["signals"], [])

    def test_reproduction_and_exploration_can_retain_their_role(self):
        for kind, bridge in [("REPRODUCTION", "DIRECT"), ("EXPLORATION", "AUTHORIZED_EXPLORATION")]:
            with self.subTest(kind=kind):
                state = review_fixture()
                state["proposal"]["bridge"] = bridge
                state["premise_review"]["proposal"] = {"kind": kind, "purpose": "Produce a separately scoped result"}
                self.assertEqual(review(state)["signals"], [])

    def test_exploration_label_disagrees_with_goal_bridge(self):
        state = review_fixture()
        state["premise_review"]["proposal"] = {"kind": "EXPLORATION", "purpose": "Check another property"}
        with self.assertRaises(ValueError):
            review(state)

    def test_inconclusive_check_leaves_question_open(self):
        state = review_fixture()
        row = state["premise_review"]
        row["evidence"][0]["bearing"] = "INCONCLUSIVE"
        self.assertEqual(review(state)["signals"], ["SHARED_PREMISE_UNRESOLVED"])
        row["proposal"] = {"kind": "DISCRIMINATOR", "purpose": "Cross-check both inputs",
                           "if_supported": "equal identities", "if_refuted": "different identities"}
        self.assertEqual(review(state)["signals"], [])

    def test_discriminator_must_have_distinct_outcomes(self):
        state = review_fixture()
        state["premise_review"]["proposal"] = {"kind": "DISCRIMINATOR", "purpose": "Joint check",
                                              "if_supported": "same", "if_refuted": "same"}
        with self.assertRaises(ValueError):
            review(state)

    def test_fresh_negative_limits_only_transitive_dependents(self):
        state = review_fixture()
        state["premise_review"]["evidence"][1]["bearing"] = "REFUTES"
        result = review(state)
        self.assertEqual(result["signals"], ["COUNTEREVIDENCE"])
        self.assertEqual(result["recheck"], ["decision", "joint"])
        self.assertEqual(result["outside_declared_impact"], ["independent"])
        self.assertEqual(result["dependency_unknown"], ["downstream-unknown", "unknown-basis"])

    def test_adverse_evidence_survives_new_support_in_same_scope(self):
        state = review_fixture()
        state["premise_review"]["evidence"][0]["bearing"] = "REFUTES"
        state["premise_review"]["evidence"][1]["bearing"] = "SUPPORTS"
        self.assertEqual(review(state)["signals"], ["EVIDENCE_CONFLICT"])

    def test_changed_premise_does_not_inherit_old_coverage(self):
        state = review_fixture()
        row = state["premise_review"]
        row["evidence"][0]["bearing"] = "SUPPORTS"
        row.update(revision="question-v2", changed_from="question-v1", change_ref="exact changed question")
        result = review(state)
        self.assertEqual(result["signals"], ["PREMISE_REVISION_CHANGED"])
        self.assertEqual(result["prior_revision_event_ids"], ["e1", "e2"])
        self.assertEqual(result["recheck"], ["decision", "joint"])

    def test_tested_current_support_clears_unexamined_signal(self):
        state = review_fixture()
        state["premise_review"]["evidence"][1]["bearing"] = "SUPPORTS"
        self.assertEqual(review(state)["signals"], [])

    def test_different_target_evidence_is_not_admitted(self):
        state = review_fixture()
        state["history"][1]["target_id"] = "q-other"
        with self.assertRaises(ValueError):
            review(state)

    def test_ambiguous_duplicate_evidence_requires_reconciliation(self):
        state = review_fixture()
        row = state["premise_review"]["evidence"][1]
        row.update(unit="byte-check", bearing="REFUTES")
        with self.assertRaises(ValueError):
            review(state)

    def test_invalid_impact_graph_fails_loudly(self):
        for dependencies in ({"a": ["b"], "b": ["a"]}, {"a": ["undeclared"]}):
            with self.subTest(dependencies=dependencies):
                state = review_fixture()
                state["premise_review"]["dependencies"] = dependencies
                with self.assertRaises(ValueError):
                    review(state)

    def test_prior_rules_still_control(self):
        state = review_fixture()
        state["history"][0].update(result_kind="BLOCKED", blocker_kind="PERMISSION",
                                   reentry_condition="new actual access")
        state["premise_review"]["evidence"].pop(0)
        self.assertIn("UNCHANGED_ACCESS_BLOCKER", codes(state))
        self.assertFalse(inspect(state)["execution_authorized"])

    def test_failed_or_unverified_attempt_cannot_be_positive_or_adverse_evidence(self):
        state = review_fixture()
        state["history"][0]["result_kind"] = "OUTCOME_UNKNOWN"
        state["premise_review"]["evidence"][0]["bearing"] = "REFUTES"
        with self.assertRaises(ValueError):
            review(state)

    def test_finite_impact_matches_path_existence(self):
        nodes = ["a", "b", "c", "d"]
        root = "pair-is-compatible"
        edges = [(node, parent) for i, node in enumerate(nodes) for parent in [root, *nodes[:i]]]
        for switches in itertools.product((False, True), repeat=len(edges)):
            dependency = {node: [] for node in nodes}
            for enabled, (node, parent) in zip(switches, edges):
                if enabled:
                    dependency[node].append(parent)
            frontier = {root}
            for _ in nodes:
                frontier |= {node for node, parents in dependency.items() if set(parents) & frontier}
            state = review_fixture()
            state["premise_review"]["dependencies"] = dependency
            state["premise_review"]["evidence"][0]["bearing"] = "REFUTES"
            result = review(state)
            self.assertEqual(set(result["recheck"]), frontier - {root})
            self.assertEqual(set(result["outside_declared_impact"]), set(nodes) - frontier)


if __name__ == "__main__":
    unittest.main()
