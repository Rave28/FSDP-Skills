#!/usr/bin/env python3
"""Synthetic regression tests of declared context transitions, not model performance."""
import copy
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from check_anchors import ContractError, read_json
from check_context_evolution import inspect_branches, inspect_transition
from test_check_anchors import anchor, fixture


def packet(contract):
    return {"schema_version": 1, "context_id": contract["context_id"],
            "anchors": copy.deepcopy(contract["anchors"]),
            "intents": {k: copy.deepcopy(v[0]["intent"]) for k, v in contract["operations"].items()}}


def modify(contract, aid, value):
    contract["anchors"][aid]["value"] = value
    contract["anchors"][aid]["revision"] = "r2"


class ContextEvolutionTests(unittest.TestCase):
    def setUp(self):
        self.old, self.p = fixture()
        self.new = copy.deepcopy(self.old)

    def transition(self, p=None):
        return inspect_transition(self.old, self.new, packet(self.new) if p is None else p)

    def test_no_change(self):
        r = self.transition()
        self.assertEqual(r["direct_anchor_changes"], {})
        self.assertEqual(r["direct_operation_changes"], {})
        self.assertFalse(r["current_dependent_review_candidates"])

    def test_premise_change_flags_dependent_even_if_exact_match(self):
        modify(self.new, "A", {"bound": 3, "unit": "m/s"})
        r = self.transition()
        self.assertEqual(r["direct_anchor_changes"], {"A": "MODIFIED"})
        self.assertEqual(r["unchanged_current_dependent_review_candidates"], ["B"])
        self.assertEqual(r["comparison"]["anchors"]["B"]["status"], "EXACT_MATCH")
        self.assertEqual(r["operation_review"]["main"]["matched_routes_without_declared_dependent_review"], [1])
        self.assertFalse(r["operation_review"]["side"]["matched_routes_with_dependent_review"])

    def test_modified_derivation_not_automatically_revalidated(self):
        modify(self.new, "A", "changed premise")
        modify(self.new, "B", "changed conclusion")
        r = self.transition()
        self.assertEqual(r["changed_current_dependent_review_candidates"], ["B"])

    def test_edited_dependent_without_changed_prerequisite(self):
        modify(self.new, "B", "new lemma")
        r = self.transition()
        self.assertEqual(r["current_downstream_review_candidates"], [])
        self.assertEqual(r["current_edited_dependent_review_candidates"], ["B"])
        self.assertEqual(r["current_dependent_review_candidates"], ["B"])

    def test_removed_prerequisite_requires_review(self):
        self.new["anchors"]["B"]["requires"] = []
        r = self.transition()
        self.assertEqual(r["current_edited_dependent_review_candidates"], ["B"])
        self.assertEqual(r["current_dependent_review_candidates"], ["B"])

    def test_transitive_review(self):
        for c in (self.old, self.new):
            c["anchors"]["Z"] = anchor("Z", ["B"])
            c["operations"]["main"][0]["roots"].append("Z")
        modify(self.new, "A", "changed premise")
        self.assertEqual(self.transition()["current_dependent_review_candidates"], ["B", "Z"])

    def test_old_edge_removed_still_requires_review(self):
        del self.new["anchors"]["A"]
        self.new["anchors"]["B"]["requires"] = ["C"]
        r = self.transition()
        self.assertEqual(r["direct_anchor_changes"], {"A": "REMOVED", "B": "MODIFIED"})
        self.assertIn("B", r["old_graph_dependent_ids"])
        self.assertIn("B", r["current_dependent_review_candidates"])

    def test_new_edge_is_detected(self):
        self.new["anchors"]["NEW"] = anchor("NEW")
        self.new["anchors"]["B"]["requires"].append("NEW")
        r = self.transition()
        self.assertIn("B", r["new_graph_dependent_ids"])

    def test_revision_only_change_still_affects_conclusion(self):
        self.new["anchors"]["A"]["revision"] = "source-r2"
        r = self.transition()
        self.assertEqual(r["direct_anchor_changes"], {"A": "MODIFIED"})
        self.assertEqual(r["current_dependent_review_candidates"], ["B"])

    def test_reactivated_history_does_not_match_obsolete_permission(self):
        mid = copy.deepcopy(self.old)
        del mid["anchors"]["A"]
        del mid["anchors"]["B"]
        del mid["operations"]["main"]
        modify(mid, "P", "read-only; inspect evidence only")
        mid["operations"]["side"][0]["intent"]["restriction"] = "inspect only"
        final = copy.deepcopy(mid)
        for key in ("A", "B"):
            final["anchors"][key] = copy.deepcopy(self.old["anchors"][key])
        final["operations"]["main"] = copy.deepcopy(self.old["operations"]["main"][:1])
        final["operations"]["main"][0]["intent"] = {"action": "inspect old proof", "restriction": "inspect only"}
        old_packet = self.p
        r = inspect_transition(mid, final, old_packet)
        self.assertEqual(r["comparison"]["operations"]["main"]["status"], "INTENT_MISMATCH")
        self.assertEqual(r["direct_anchor_changes"], {"A": "ADDED", "B": "ADDED"})
        self.assertIn("B", r["current_dependent_review_candidates"])
        self.assertEqual(inspect_transition(mid, final, packet(final))["operation_review"]["main"]["status"], "DEPENDENT_REVIEW_CANDIDATE")

    def test_no_clean_route_if_only_impacted_route_matches(self):
        modify(self.new, "A", "changed premise")
        p = packet(self.new)
        del p["anchors"]["D"]
        self.assertEqual(self.transition(p)["status"], "DEPENDENT_REVIEW_CANDIDATES_PRESENT")

    def test_two_routes_both_affected(self):
        modify(self.new, "A", "a2")
        modify(self.new, "C", "c2")
        r = self.transition()
        self.assertEqual(r["operation_review"]["main"]["matched_routes_with_dependent_review"], [0, 1])
        self.assertEqual(r["status"], "DEPENDENT_REVIEW_CANDIDATES_PRESENT")

    def test_stale_packet_and_old_intent(self):
        modify(self.new, "G", "target-B")
        for routes in self.new["operations"].values():
            for route in routes:
                route["intent"]["goal"] = "target-B"
        r = self.transition(self.p)
        self.assertEqual(r["status"], "DECLARED_GAPS_PRESENT")
        self.assertEqual(r["comparison"]["operations"]["main"]["status"], "INTENT_MISMATCH")

    def test_authority_change_requires_new_contract_and_intent(self):
        modify(self.new, "P", "read-only; no writes")
        for routes in self.new["operations"].values():
            for route in routes:
                route["intent"]["restriction"] = "read-only; no writes"
        r = self.transition(self.p)
        self.assertEqual(r["status"], "DECLARED_GAPS_PRESENT")
        self.assertIn("No automatic merge, rollback, source retrieval, memory inspection or persistent changes.", r["limitations"])

    def test_removed_operation_flagged_in_packet(self):
        del self.new["operations"]["main"]
        self.assertEqual(self.transition(self.p)["status"], "REMOVED_INTENT_STILL_PROPOSED")
        self.assertEqual(self.transition()["removed_operation_ids_still_proposed"], [])

    def test_all_operations_removed_not_green_execution(self):
        self.new["operations"] = {}
        self.assertEqual(self.transition()["status"], "NO_DECLARED_OPERATIONS")
        self.assertEqual(self.transition(self.p)["status"], "REMOVED_INTENT_STILL_PROPOSED")
        self.assertEqual(self.transition()["comparison"]["operations"], {})

    def test_removed_anchor_retained_as_extra_not_certified(self):
        del self.new["anchors"]["A"]
        del self.new["anchors"]["B"]
        del self.new["operations"]["main"][0]
        p = packet(self.new)
        p["anchors"]["A"] = self.old["anchors"]["A"]
        r = self.transition(p)
        self.assertEqual(r["removed_anchor_ids_still_in_packet"], ["A"])
        self.assertIn("A", r["comparison"]["extra_packet_anchor_ids_unchecked"])

    def test_context_mismatch_and_invalid_dag(self):
        self.new["context_id"] = "unrelated"
        with self.assertRaises(ContractError):
            self.transition()
        self.new = copy.deepcopy(self.old)
        self.new["anchors"]["A"]["requires"] = ["B"]
        with self.assertRaises(ContractError):
            self.transition()

    def test_decimal_and_boolean_identity(self):
        self.old["anchors"]["A"]["value"] = 1
        self.new = copy.deepcopy(self.old)
        self.new["anchors"]["A"]["value"] = True
        self.assertIn("A", self.transition()["direct_anchor_changes"])
        with tempfile.TemporaryDirectory() as d:
            files = [Path(d) / n for n in ("a.json", "b.json")]
            self.old["anchors"]["A"]["value"] = "D"
            self.new = copy.deepcopy(self.old)
            for f, c, dec in zip(files, (self.old, self.new), ("9007199254740992.0", "9007199254740993.0")):
                f.write_text(json.dumps(c).replace('"D"', dec, 1), encoding="utf-8")
            a, b = [read_json(f) for f in files]
            self.assertIn("A", inspect_transition(a, b, packet(b))["direct_anchor_changes"])

    def test_divergent_same_anchor(self):
        l, r = copy.deepcopy(self.old), copy.deepcopy(self.old)
        modify(l, "A", "left")
        modify(r, "A", "right")
        report = inspect_branches(self.old, l, r)
        self.assertEqual(report["divergent_anchor_ids"], ["A"])
        self.assertFalse(report["merged_contract_created"])

    def test_convergent_edits_not_divergent(self):
        modify(self.new, "A", "new")
        report = inspect_branches(self.old, self.new, copy.deepcopy(self.new))
        self.assertEqual(report["anchor_changes"], {"A": "CONVERGENT"})
        self.assertEqual(report["divergent_anchor_ids"], [])

    def test_disjoint_edits_share_dependent(self):
        base = self.old
        base["anchors"]["B"]["requires"].append("C")
        l, r = copy.deepcopy(base), copy.deepcopy(base)
        modify(l, "A", "a2")
        modify(r, "C", "c2")
        report = inspect_branches(base, l, r)
        self.assertEqual(report["divergent_anchor_ids"], [])
        self.assertIn("B", report["shared_affected_anchor_ids"])
        self.assertIn("main", report["shared_affected_operation_ids"])

    def test_new_cross_branch_edge(self):
        l, r = copy.deepcopy(self.old), copy.deepcopy(self.old)
        l["anchors"]["E"]["requires"].append("A")
        modify(r, "A", "a2")
        report = inspect_branches(self.old, l, r)
        self.assertIn("E", report["left_changes_in_right_impact"])
        self.assertIn("side", report["shared_affected_operation_ids"])

    def test_delete_vs_update(self):
        l, r = copy.deepcopy(self.old), copy.deepcopy(self.old)
        del l["anchors"]["B"]
        del l["operations"]["main"][0]
        modify(r, "B", "updated lemma")
        self.assertIn("B", inspect_branches(self.old, l, r)["divergent_anchor_ids"])

    def test_divergent_operations_without_anchor_changes(self):
        l, r = copy.deepcopy(self.old), copy.deepcopy(self.old)
        l["operations"]["main"][0]["intent"]["action"] = "derive"
        r["operations"]["main"][0]["intent"]["action"] = "simulate"
        report = inspect_branches(self.old, l, r)
        self.assertEqual(report["divergent_operation_ids"], ["main"])
        self.assertEqual(report["anchor_changes"], {})

    def test_branch_union_cycle_terminates(self):
        l, r = copy.deepcopy(self.old), copy.deepcopy(self.old)
        # A->C and C->A across individually acyclic branches.
        l["anchors"]["C"]["requires"].append("A")
        r["anchors"]["A"]["requires"].append("C")
        self.assertTrue({"A", "C"} <= set(inspect_branches(self.old, l, r)["shared_affected_anchor_ids"]))

    def test_independent_edits_do_not_force_shared_anchor_review(self):
        l, r = copy.deepcopy(self.old), copy.deepcopy(self.old)
        modify(l, "A", "a2")
        modify(r, "E", "e2")
        report = inspect_branches(self.old, l, r)
        self.assertEqual(report["shared_affected_anchor_ids"], [])
        self.assertEqual(report["shared_affected_operation_ids"], [])
        self.assertFalse(report["merged_contract_created"])

    def test_random_dags_against_independent_path_oracle(self):
        rng = random.Random(20261128)
        for _ in range(400):
            ids = [f"a{i}" for i in range(rng.randint(2, 20))]
            c = {"schema_version": 1, "context_id": "synthetic", "anchors": {}, "operations": {}}
            for i, aid in enumerate(ids):
                c["anchors"][aid] = anchor(aid, [x for x in ids[:i] if rng.random() < .23])
            b = copy.deepcopy(c)
            changed = set(rng.sample(ids, rng.randint(1, len(ids))))
            for aid in changed:
                modify(b, aid, "v2")
            def oracle(k):
                # Follow prerequisite edges backwards from each target.
                todo = list(c["anchors"][k]["requires"])
                seen = set()
                while todo:
                    x = todo.pop()
                    if x in changed:
                        return True
                    if x not in seen:
                        seen.add(x)
                        todo.extend(c["anchors"][x]["requires"])
                return False
            report = inspect_transition(c, b, packet(b))
            downstream = {k for k in ids if oracle(k)}
            edited = {k for k in changed if c["anchors"][k]["requires"]}
            self.assertEqual(set(report["current_downstream_review_candidates"]), downstream)
            self.assertEqual(set(report["current_edited_dependent_review_candidates"]), edited)
            self.assertEqual(set(report["current_dependent_review_candidates"]), downstream | edited)

    def test_cli_exit_codes_and_no_mutation(self):
        script = Path(__file__).with_name("check_context_evolution.py")
        with tempfile.TemporaryDirectory() as d:
            fs = [Path(d) / f"{i}.json" for i in range(3)]
            def run(mode, records, expected):
                for f, c in zip(fs, records):
                    f.write_text(json.dumps(c), encoding="utf-8")
                saved = [f.read_bytes() for f in fs]
                p = subprocess.run([sys.executable, str(script), mode, *map(str, fs)], capture_output=True, text=True)
                self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
                self.assertEqual(saved, [f.read_bytes() for f in fs])
            run("transition", (self.old, self.new, packet(self.new)), 0)
            modify(self.new, "A", "a2")
            modify(self.new, "C", "c2")
            run("transition", (self.old, self.new, packet(self.new)), 1)
            run("branches", (self.old, self.new, self.old), 0)
            self.new["schema_version"] = 2
            run("transition", (self.old, self.new, self.p), 2)


if __name__ == "__main__":
    unittest.main()
