#!/usr/bin/env python3
"""Synthetic tests of declared response-chain mechanics, not model behavior."""
import copy
from decimal import Decimal
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from check_anchors import ContractError, exact, read_json
from check_response_chain import ChainGap, inspect_chain, replay


def anchor(name, value, revision="r1", requires=None):
    return {"source": "fixture:" + name, "revision": revision, "value": value,
            "scope": "synthetic study", "evidence": "FIXTURE", "requires": requires or []}


def record(did, parent, anchors=None, intents=None, scope="demo"):
    return {"id": did, "parent": parent, "context_id": scope,
            "anchors": anchors or {}, "intents": intents or {}}


def patch(before, after):
    return {"before": copy.deepcopy(before), "after": copy.deepcopy(after)}


def fixture():
    g = anchor("G", "verify bound")
    old = anchor("P", "write allowed", "r1")
    new = anchor("P", "read-only", "r2")
    a = anchor("A", {"lower_bound": 2, "unit": "1/s"})
    b = anchor("B", "conditional result", requires=["A"])
    side = anchor("S", "independent calculation")
    old_intent = {"action": "deploy", "restriction": "write allowed"}
    new_intent = {"action": "inspect", "restriction": "read-only"}
    side_intent = {"action": "calculate", "restriction": "read-only"}
    chain = {"schema_version": 1,
             "checkpoint": {"id": "C0", "packet": {"schema_version": 1, "context_id": "demo",
                  "anchors": {"G": g, "P": old, "S": side},
                  "intents": {"next": old_intent, "side": side_intent}}},
             "deltas": [record("D1", "C0", {"A": patch(None, a), "B": patch(None, b)}),
                        record("D2", "D1", {"P": patch(old, new)},
                               {"next": patch(old_intent, new_intent)}),
                        record("D3", "D2", {"S": patch(side, anchor("S", "rechecked", "r2"))})]}
    expected = {"schema_version": 1, "context_id": "demo",
                "anchors": {"G": copy.deepcopy(g), "P": copy.deepcopy(new), "A": copy.deepcopy(a),
                            "B": copy.deepcopy(b), "S": anchor("S", "rechecked", "r2")},
                "operations": {"next": [{"intent": copy.deepcopy(new_intent), "roots": ["G", "P", "B"]}],
                               "side": [{"intent": copy.deepcopy(side_intent), "roots": ["P", "S"]}]}}
    return expected, chain


class ResponseChainTests(unittest.TestCase):
    def setUp(self):
        self.contract, self.chain = fixture()

    def inspect(self, base="C0", head="D3"):
        return inspect_chain(self.contract, self.chain, base, head)

    def test_success_and_input_unchanged(self):
        before = copy.deepcopy(self.chain)
        report = self.inspect()
        self.assertEqual(report["chain_status"], "SUPPLIED_CHAIN_REPLAYED")
        self.assertEqual(report["comparison"]["status"], "ALL_DECLARED_OPERATIONS_MATCH")
        self.assertEqual(report["endpoint_checks"], {"base": "MATCH", "head": "MATCH"})
        self.assertEqual(report["records_replayed"], 3)
        self.assertEqual(self.chain, before)
        self.assertNotIn("packet", report)

    def test_no_endpoints_never_claim_complete_history(self):
        report = self.inspect(None, None)
        self.assertEqual(report["endpoint_checks"], {"base": "NOT_PROVIDED", "head": "NOT_PROVIDED"})
        self.assertEqual(report["chain_status"], "SUPPLIED_CHAIN_REPLAYED")
        self.assertTrue(report["limitations"])

    def test_missing_middle(self):
        del self.chain["deltas"][1]
        r = self.inspect()
        self.assertEqual(r["reason"], "PARENT_MISMATCH")
        self.assertIsNone(r["comparison"])

    def test_missing_tail_known_head(self):
        self.chain["deltas"].pop()
        self.assertEqual(self.inspect()["reason"], "HEAD_MISMATCH")
        r = self.inspect(None, None)
        self.assertEqual(r["endpoint_checks"]["head"], "NOT_PROVIDED")
        self.assertEqual(r["comparison"]["operations"]["side"]["status"], "DECLARED_GAP")

    def test_incorrect_base(self):
        self.assertEqual(self.inspect("Other")["reason"], "BASE_MISMATCH")

    def test_stale_prior_even_with_correct_parent(self):
        self.chain["deltas"][1]["anchors"]["P"]["before"]["revision"] = "r0"
        self.assertEqual(self.inspect()["reason"], "PRIOR_RECORD_MISMATCH")

    def test_conflicting_intent_prior_even_with_correct_anchors(self):
        self.chain["deltas"][1]["intents"]["next"]["before"]["action"] = "unknown"
        self.assertEqual(self.inspect()["reason"], "PRIOR_RECORD_MISMATCH")

    def test_mixed_scope(self):
        self.chain["deltas"][1]["context_id"] = "another branch"
        self.assertEqual(self.inspect()["reason"], "CONTEXT_ID_MISMATCH")

    def test_duplicate_id_and_fork(self):
        self.chain["deltas"][1]["id"] = "D1"
        self.assertEqual(self.inspect()["reason"], "DUPLICATE_RECORD_ID")
        self.contract, self.chain = fixture()
        self.chain["deltas"][2]["parent"] = "D1"
        self.assertEqual(self.inspect()["reason"], "PARENT_MISMATCH")

    def test_stale_plan_mechanically_replayable_but_contract_rejects(self):
        self.chain["deltas"][1]["intents"] = {}
        r = self.inspect()
        self.assertEqual(r["chain_status"], "SUPPLIED_CHAIN_REPLAYED")
        self.assertEqual(r["comparison"]["operations"]["next"]["status"], "INTENT_MISMATCH")
        self.assertEqual(r["comparison"]["operations"]["side"]["status"], "DECLARED_MATCH")

    def test_explicit_removal_blocks_only_dependent_operation(self):
        a = self.contract["anchors"]["A"]
        self.chain["deltas"].append(record("D4", "D3", {"A": patch(a, None)}))
        r = self.inspect(head="D4")["comparison"]
        self.assertEqual(r["anchors"]["A"]["status"], "MISSING")
        self.assertEqual(r["operations"]["next"]["status"], "DECLARED_GAP")
        self.assertEqual(r["operations"]["side"]["status"], "DECLARED_MATCH")

    def test_alternative_declared_route_survives(self):
        self.contract["operations"]["next"].append({"intent": self.contract["operations"]["next"][0]["intent"],
                                                        "roots": ["G", "P", "S"]})
        self.chain["deltas"].append(record("D4", "D3", {"A": patch(self.contract["anchors"]["A"], None)}))
        result = self.inspect(head="D4")["comparison"]["operations"]["next"]
        self.assertEqual(result["status"], "DECLARED_MATCH")
        self.assertEqual(result["matched_routes"], [1])

    def test_noop_and_malformed_schema_rejected(self):
        p = self.chain["deltas"][1]["anchors"]["P"]
        p["after"] = copy.deepcopy(p["before"])
        with self.assertRaises(ContractError):
            self.inspect()
        self.contract, self.chain = fixture()
        self.chain["schema_version"] = True
        with self.assertRaises(ContractError):
            self.inspect()

    def test_remove_absent_rejected(self):
        self.chain["deltas"][0]["anchors"]["UNKNOWN"] = patch(anchor("X", 3), None)
        self.assertEqual(self.inspect()["reason"], "PRIOR_RECORD_MISMATCH")

    def test_decimal_and_numeric_type_exactness(self):
        for prior, wrong in ((Decimal("9007199254740992.0"), Decimal("9007199254740993.0")),
                             (Decimal("2.00"), Decimal("2.0")), (1, True)):
            self.contract, self.chain = fixture()
            current = self.chain["checkpoint"]["packet"]["anchors"]["P"]
            current["value"] = prior
            self.chain["deltas"][1]["anchors"]["P"]["before"]["value"] = wrong
            self.assertEqual(self.inspect()["reason"], "PRIOR_RECORD_MISMATCH")

    def test_checkpoint_only(self):
        packet, _ = replay(self.chain)
        self.chain = {"schema_version": 1, "checkpoint": {"id": "CNEW", "packet": packet}, "deltas": []}
        r = self.inspect("CNEW", "CNEW")
        self.assertEqual(r["comparison"]["status"], "ALL_DECLARED_OPERATIONS_MATCH")
        self.assertEqual(r["records_replayed"], 0)

    def test_cross_contract_context_rejected(self):
        self.contract["context_id"] = "other"
        with self.assertRaises(ContractError):
            self.inspect()

    def test_all_presence_masks_for_three_records(self):
        original = self.chain["deltas"]
        for bits in itertools.product((False, True), repeat=3):
            self.chain["deltas"] = [d for d, keep in zip(original, bits) if keep]
            r = self.inspect()
            self.assertEqual(r["chain_status"] == "SUPPLIED_CHAIN_REPLAYED", all(bits), bits)

    def test_300_seeded_update_sequences_against_snapshot_oracle(self):
        rng = random.Random(20261128)
        for trial in range(300):
            scope = f"case{trial}"
            base = {"schema_version": 1, "context_id": scope, "anchors": {}, "intents": {}}
            chain = {"schema_version": 1, "checkpoint": {"id": "C0", "packet": base}, "deltas": []}
            # Independent snapshot oracle: plain replacement/deletion in a dictionary.
            oracle = {}
            count = rng.randint(1, 25)
            for i in range(count):
                key = f"a{rng.randrange(8)}"
                prior = oracle.get(key)
                if prior is not None and rng.random() < .3:
                    after = None
                    oracle.pop(key)
                else:
                    after = anchor(key, rng.randrange(1000), revision=f"r{i+1}")
                    oracle[key] = after
                chain["deltas"].append(record(f"D{i+1}", f"D{i}" if i else "C0",
                                               {key: patch(prior, after)}, scope=scope))
            packet, meta = replay(chain, "C0", f"D{count}")
            self.assertTrue(exact(packet["anchors"], oracle), trial)
            self.assertEqual(meta["records_replayed"], count)
            # Removing any single record without rewriting metadata must fail.
            bad = copy.deepcopy(chain)
            del bad["deltas"][rng.randrange(count)]
            with self.assertRaises(ChainGap):
                replay(bad, "C0", f"D{count}")

    def test_cli_exit_codes_and_duplicate_json(self):
        script = Path(__file__).with_name("check_response_chain.py")
        with tempfile.TemporaryDirectory() as temp:
            c, p = (Path(temp) / name for name in ("c.json", "p.json"))
            c.write_text(json.dumps(self.contract), encoding="utf-8")
            def run():
                r = subprocess.run([sys.executable, str(script), str(c), str(p), "--expected-head", "D3"],
                                   capture_output=True, text=True, check=False)
                json.loads(r.stderr if r.returncode == 2 else r.stdout)
                return r.returncode
            p.write_text(json.dumps(self.chain), encoding="utf-8")
            self.assertEqual(run(), 0)
            self.chain["deltas"].pop()
            p.write_text(json.dumps(self.chain), encoding="utf-8")
            self.assertEqual(run(), 1)
            p.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            self.assertEqual(run(), 2)

    def test_input_parser_preserves_exact_decimals(self):
        with tempfile.TemporaryDirectory() as temp:
            f = Path(temp) / "number.json"
            f.write_text('{"value":9007199254740993.0}', encoding="utf-8")
            self.assertTrue(exact(read_json(f)["value"], Decimal("9007199254740993.0")))
            self.assertFalse(exact(read_json(f)["value"], Decimal("9007199254740992.0")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
