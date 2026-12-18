import collections
import itertools
import math
import pathlib
import random
import sys
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from cyclic_target_support import analyze


def relation(i, vs, rows):
    return {"id": str(i), "variables": list(vs), "rows": [list(r) for r in rows]}


def oracle(d):
    # Direct Cartesian enumeration, no factorization or elimination.
    domains = {}
    for r in d["relations"]:
        for i, v in enumerate(r["variables"]):
            domains.setdefault(v, set()).update(row[i] for row in r["rows"])
    vs = sorted(domains)
    count = collections.Counter()
    for values in itertools.product(*(sorted(domains[v]) for v in vs)):
        a = dict(zip(vs, values))
        if all([a[v] for v in r["variables"]] in r["rows"] for r in d["relations"]):
            count[sum(w[a[v]] for v, w in d["weights"].items())] += 1
    return count


def ring(n, rows):
    return {"relations": [relation(i, [str(i), str((i+1)%n)], rows) for i in range(n)],
            "weights": {str(i): {"0": 0, "1": 1} for i in range(n)}}


class CyclicTargetTests(unittest.TestCase):
    def compare(self, d, expect=None):
        if expect is None:
            expect = oracle(d)
        a = analyze(d)
        self.assertEqual(a["compatible_count"], sum(expect.values()))
        self.assertEqual({x["value"]: x["count"] for x in a["support"]}, dict(expect))
        if not expect:
            self.assertEqual(a["status"], "INCONSISTENT_DATA")
            return a
        self.assertEqual(a["status"], "IDENTIFIED" if len(expect) == 1 else "BOUNDED")
        self.assertEqual((a["minimum"], a["maximum"]), (min(expect), max(expect)))
        vs = {v for r in d["relations"] for v in r["variables"]}
        for p in a["support"]:
            w = p["witness"]
            self.assertEqual(set(w), vs)
            self.assertTrue(all([w[v] for v in r["variables"]] in r["rows"] for r in d["relations"]))
            self.assertEqual(sum(c[w[v]] for v, c in d["weights"].items()), p["value"])
        return a

    def test_cycle_contradiction(self):
        # Every edge relation has two rows and overlapping marginals are equal.
        d = ring(3, [("0", "1"), ("1", "0")])
        self.compare(d)
        d = ring(4, [("0", "1"), ("1", "0")])
        self.assertEqual(self.compare(d)["compatible_count"], 2)

    def test_holes_in_target_support(self):
        d = ring(6, [("0", "0"), ("1", "1")])
        a = self.compare(d)
        self.assertEqual([p["value"] for p in a["support"]], [0, 6])

    def test_large_cycle_analytic_oracle(self):
        n = 40
        d = ring(n, [("0", "0"), ("0", "1"), ("1", "0")])
        # Number of k independent nodes on a labelled n-cycle.
        expected = {k: n*math.comb(n-k,k)//(n-k) for k in range(n//2+1)}
        a = self.compare(d, expected)
        self.assertEqual(a["compatible_count"], 228826127)
        self.assertEqual(a["maximum_materialized_scope"], 3)
        self.assertLess(a["work"], 300000)

    def test_disconnected_and_nullary(self):
        d = {"relations": [relation("a", ["x"], [("0",), ("1",)]),
                           relation("b", ["y"], [("0",), ("1",)]),
                           relation("true", [], [()])],
             "weights": {"x": {"0": 0, "1": 1}, "y": {"0": 0, "1": -1}}}
        self.compare(d)
        d["relations"].append(relation("false", [], []))
        self.compare(d)
        self.compare({"relations": [relation("true", [], [()])], "weights": {}})

    def test_seeded_arbitrary_factor_graphs(self):
        rng = random.Random(61218)
        for i in range(512):
            vs = [str(i) for i in range(rng.randint(2, 6))]
            rs = []
            for j in range(rng.randint(1, 8)):
                rvs = rng.sample(vs, rng.randint(1, min(3, len(vs))))
                rows = [x for x in itertools.product("01", repeat=len(rvs)) if rng.random() < .72]
                rs.append(relation(j, rvs, rows))
            found = {v for r in rs for v in r["variables"]}
            d = {"relations": rs, "weights": {v: {"0": rng.randrange(-4,5), "1": rng.randrange(-4,5)} for v in sorted(found)}}
            expect = oracle(d)
            self.compare(d, expect)
            # Different valid elimination orders must preserve support and counts.
            d["order"] = sorted(found, reverse=True)
            self.compare(d, expect)

    def test_validation_and_limits(self):
        d = ring(5, [("0", "0"), ("1", "1")])
        self.assertEqual(analyze(d, max_work=1)["status"], "SEARCH_LIMIT")
        d["order"] = ["0"]*5
        with self.assertRaises(ValueError):
            analyze(d)
        del d["order"]
        d["weights"]["0"]["1"] = True
        with self.assertRaises(ValueError):
            analyze(d)
        d["weights"]["0"]["1"] = 1
        d["relations"][0]["rows"].append(["0", "0"])
        with self.assertRaises(ValueError):
            analyze(d)


if __name__ == "__main__":
    unittest.main()
