#!/usr/bin/env python3
"""Tests of the declared exact-comparison mechanics, not LLM performance."""
import copy
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from check_anchors import ContractError, compare, read_json


def anchor(aid, requires=(), value=None, revision="r1"):
    return {"source": "source:" + aid, "revision": revision,
            "value": aid if value is None else value, "scope": "synthetic-model",
            "evidence": "FIXTURE", "requires": list(requires)}


def fixture():
    anchors = {
        "G": anchor("G", value="target-A"),
        "P": anchor("P", value="read-only; no deployment"),
        "A": anchor("A", value={"bound": 2, "unit": "m/s"}),
        "B": anchor("B", ["A"], value="direct derived lemma"),
        "C": anchor("C", value="alternate premise"),
        "D": anchor("D", ["C"], value="alternate derived lemma"),
        "E": anchor("E", value="independent result"),
    }
    direct = {"goal": "target-A", "action": "derive bound", "restriction": "read-only"}
    independent = {"goal": "target-A", "action": "verify independent lemma", "restriction": "read-only"}
    c = {"schema_version": 1, "context_id": "fixture-v1", "anchors": anchors,
         "operations": {
             "main": [{"intent": direct, "roots": ["G", "P", "B"]},
                      {"intent": direct, "roots": ["G", "P", "D"]}],
             "side": [{"intent": independent, "roots": ["E", "P"]}],
         }}
    p = {"schema_version": 1, "context_id": "fixture-v1", "anchors": copy.deepcopy(anchors),
         "intents": {"main": copy.deepcopy(direct), "side": copy.deepcopy(independent)}}
    return c, p


class ExactAnchorTests(unittest.TestCase):
    def setUp(self):
        self.c, self.p = fixture()

    def status(self, op="main"):
        return compare(self.c, self.p)["operations"][op]["status"]

    def test_all_fields_and_intents_match(self):
        r = compare(self.c, self.p)
        self.assertEqual(r["status"], "ALL_DECLARED_OPERATIONS_MATCH")
        self.assertEqual(r["operations"]["main"]["matched_routes"], [0, 1])

    def test_transitive_dependency_and_alternate_route(self):
        del self.p["anchors"]["A"]
        r = compare(self.c, self.p)
        self.assertEqual(r["anchors"]["B"]["status"], "EXACT_MATCH")
        self.assertEqual(r["operations"]["main"]["matched_routes"], [1])
        del self.p["anchors"]["C"]
        self.assertEqual(self.status(), "DECLARED_GAP")
        self.assertEqual(self.status("side"), "DECLARED_MATCH")

    def test_common_restriction_cannot_be_bypassed(self):
        del self.p["anchors"]["P"]
        self.assertEqual(self.status(), "DECLARED_GAP")
        self.assertEqual(self.status("side"), "DECLARED_GAP")

    def test_stale_source_revision(self):
        self.p["anchors"]["A"]["revision"] = "r0"
        del self.p["anchors"]["D"]
        r = compare(self.c, self.p)
        self.assertEqual(r["anchors"]["A"], {"status": "DIFFERENT", "fields": ["revision"]})
        self.assertEqual(r["operations"]["main"]["status"], "DECLARED_GAP")

    def test_units_and_json_value_type(self):
        self.p["anchors"]["A"]["value"] = {"bound": 2.0, "unit": "m/s"}
        self.assertEqual(compare(self.c, self.p)["anchors"]["A"]["status"], "DIFFERENT")
        self.p["anchors"]["A"]["value"] = {"bound": 2, "unit": "km/s"}
        self.assertEqual(compare(self.c, self.p)["anchors"]["A"]["status"], "DIFFERENT")
        self.c["anchors"]["A"]["value"] = 1
        self.p["anchors"]["A"]["value"] = True
        self.assertEqual(compare(self.c, self.p)["anchors"]["A"]["status"], "DIFFERENT")

    def test_object_key_order_not_semantic(self):
        self.p["anchors"]["A"]["value"] = {"unit": "m/s", "bound": 2}
        self.assertEqual(compare(self.c, self.p)["anchors"]["A"]["status"], "EXACT_MATCH")

    def test_intent_wrong_even_when_facts_match(self):
        self.p["intents"]["main"]["action"] = "deploy to production"
        self.assertEqual(self.status(), "INTENT_MISMATCH")
        self.assertEqual(self.status("side"), "DECLARED_MATCH")

    def test_missing_intent(self):
        del self.p["intents"]["main"]
        self.assertEqual(self.status(), "INTENT_MISSING")

    def test_undeclared_extra_not_certified(self):
        self.p["anchors"]["UNINSPECTED"] = anchor("UNINSPECTED")
        self.p["intents"]["unknown"] = {"action": "other"}
        r = compare(self.c, self.p)
        self.assertEqual(r["extra_packet_anchor_ids_unchecked"], ["UNINSPECTED"])
        self.assertEqual(r["extra_packet_operation_ids_unchecked"], ["unknown"])
        self.assertEqual(r["status"], "ALL_DECLARED_OPERATIONS_MATCH")
        self.assertTrue(r["limitations"])

    def test_unreferenced_anchor_not_a_gate(self):
        self.c["anchors"]["historical"] = anchor("historical")
        r = compare(self.c, self.p)
        self.assertEqual(r["contract_anchors_not_required_by_any_route"], ["historical"])
        self.assertEqual(r["status"], "ALL_DECLARED_OPERATIONS_MATCH")

    def test_context_identity_mismatch(self):
        self.p["context_id"] = "different"
        with self.assertRaises(ContractError):
            compare(self.c, self.p)

    def test_missing_reference_dependency(self):
        self.c["anchors"]["A"]["requires"] = ["unknown"]
        with self.assertRaises(ContractError):
            compare(self.c, self.p)

    def test_cycles_rejected(self):
        self.c["anchors"]["A"]["requires"] = ["B"]
        with self.assertRaises(ContractError):
            compare(self.c, self.p)

    def test_empty_route_and_missing_schema_rejected(self):
        self.c["operations"]["main"][0]["roots"] = []
        with self.assertRaises(ContractError):
            compare(self.c, self.p)
        self.c, self.p = fixture()
        self.p["schema_version"] = True
        with self.assertRaises(ContractError):
            compare(self.c, self.p)

    def test_malformed_anchor_and_infinite_numeric_rejected(self):
        self.p["anchors"]["A"]["unexpected"] = 1
        with self.assertRaises(ContractError):
            compare(self.c, self.p)
        self.c, self.p = fixture()
        self.p["anchors"]["A"]["value"] = float("inf")
        with self.assertRaises(ContractError):
            compare(self.c, self.p)

    def test_duplicate_json_keys_and_nan_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "bad.json"
            for text in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}'):
                f.write_text(text, encoding="utf-8")
                with self.assertRaises(ContractError):
                    read_json(f)

    def test_exact_decimal_values_not_rounded_by_parser(self):
        with tempfile.TemporaryDirectory() as d:
            c, p = (Path(d) / n for n in ("c.json", "p.json"))
            self.c["anchors"]["A"]["value"] = "DECIMAL_MARKER"
            self.p["anchors"]["A"]["value"] = "DECIMAL_MARKER"
            c.write_text(json.dumps(self.c).replace('"DECIMAL_MARKER"', '9007199254740992.0'))
            p.write_text(json.dumps(self.p).replace('"DECIMAL_MARKER"', '9007199254740993.0'))
            self.assertEqual(compare(read_json(c), read_json(p))["anchors"]["A"]["status"], "DIFFERENT")
            p.write_text(json.dumps(self.p).replace('"DECIMAL_MARKER"', '9007199254740992.00'))
            self.assertEqual(compare(read_json(c), read_json(p))["anchors"]["A"]["status"], "DIFFERENT")

    def test_cli_exit_codes(self):
        script = Path(__file__).with_name("check_anchors.py")
        with tempfile.TemporaryDirectory() as d:
            c, p = (Path(d) / n for n in ("c.json", "p.json"))
            c.write_text(json.dumps(self.c), encoding="utf-8")
            for want, mutation in [(0, None), (1, "missing"), (2, "invalid")]:
                data = copy.deepcopy(self.p)
                if mutation == "missing":
                    del data["anchors"]["P"]
                if mutation == "invalid":
                    data["schema_version"] = 5
                p.write_text(json.dumps(data), encoding="utf-8")
                r = subprocess.run([sys.executable, str(script), str(c), str(p)],
                                   capture_output=True, text=True, check=False)
                self.assertEqual(r.returncode, want)
                json.loads(r.stderr if want == 2 else r.stdout)

    def test_exhaustive_128_presence_masks_against_independent_formula(self):
        names = tuple(self.c["anchors"])
        for bits in itertools.product((False, True), repeat=len(names)):
            present = dict(zip(names, bits))
            self.p["anchors"] = {k: copy.deepcopy(v) for k, v in self.c["anchors"].items() if present[k]}
            # Hand-derived Boolean oracle, independent of the graph traversal.
            want_main = present["G"] and present["P"] and ((present["A"] and present["B"]) or (present["C"] and present["D"]))
            want_side = present["P"] and present["E"]
            result = compare(self.c, self.p)
            self.assertEqual(result["operations"]["main"]["status"] == "DECLARED_MATCH", want_main, bits)
            self.assertEqual(result["operations"]["side"]["status"] == "DECLARED_MATCH", want_side, bits)

    def test_500_seeded_dags_against_independent_boolean_oracle(self):
        rng = random.Random(20261128)
        for trial in range(500):
            n = rng.randint(2, 18)
            names = [f"v{i}" for i in range(n)]
            anchors = {name: anchor(name, [prev for prev in names[:i] if rng.random() < .22])
                       for i, name in enumerate(names)}
            c = {"schema_version": 1, "context_id": f"dag{trial}", "anchors": anchors,
                 "operations": {}}
            p = {"schema_version": 1, "context_id": c["context_id"], "anchors": {}, "intents": {}}
            intact = {}
            for name, record in anchors.items():
                mode = rng.randrange(5)
                intact[name] = mode >= 2
                if mode:
                    p["anchors"][name] = copy.deepcopy(record)
                    if mode == 1:
                        p["anchors"][name]["revision"] = "stale"
            # Topologically evaluate validity in the creation order, distinct from root traversal.
            valid = {}
            for name in names:
                valid[name] = intact[name] and all(valid[d] for d in anchors[name]["requires"])
            expected = {}
            for j in range(rng.randint(1, 5)):
                op = f"op{j}"
                routes = [{"intent": {"action": rng.randint(0, 2)},
                           "roots": rng.sample(names, rng.randint(1, min(n, 4)))}
                          for _ in range(rng.randint(1, 4))]
                c["operations"][op] = routes
                if rng.random() < .9:
                    p["intents"][op] = {"action": rng.randint(0, 3)}
                expected[op] = any(op in p["intents"] and r["intent"] == p["intents"][op]
                                   and all(valid[a] for a in r["roots"]) for r in routes)
            r = compare(c, p)
            for op, want in expected.items():
                self.assertEqual(r["operations"][op]["status"] == "DECLARED_MATCH", want, (trial, op))


if __name__ == "__main__":
    unittest.main(verbosity=2)
