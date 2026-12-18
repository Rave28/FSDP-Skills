import itertools
import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from emergent_functional_dependencies import analyze
from emergent_affine_consequences import analyze as affine


def model(n, allowed):
    worlds = [{"id": "".join(map(str, t)), "values": list(t)}
              for t in itertools.product(range(2), repeat=n)]
    return {"features": list("abcdefgh"[:n]), "worlds": worlds,
            "sources": [{"id": str(i), "allows": [w["id"] for w in worlds if accept(w["values"])]}
                        for i, accept in enumerate(allowed)]}


def oracle(d):
    """Direct grouping for every determinant, then explicit Armstrong forward chain."""
    fields = d["features"]
    all_rows = {w["id"]: dict(zip(fields, w["values"])) for w in d["worlds"]}
    allowed = {s["id"]: set(s["allows"]) for s in d["sources"]}
    subsets = [frozenset(s) for k in range(len(fields)+1)
               for s in itertools.combinations(fields, k)]
    sets = {}
    for length in range(len(allowed)+1):
        for group in itertools.combinations(sorted(allowed), length):
            ws = set(all_rows)
            for source in group:
                ws &= allowed[source]
            if not ws:
                sets[group] = (ws, None)
                continue
            fds = set()
            for x in subsets:
                for y in set(fields)-x:
                    seen = {}
                    good = True
                    for w in ws:
                        key = tuple(all_rows[w][f] for f in sorted(x))
                        val = all_rows[w][y]
                        if key in seen and val != seen[key]:
                            good = False
                            break
                        seen[key] = val
                    if good:
                        fds.add((x,y))
            sets[group] = (ws,fds)
    expected = {}
    for g,(ws,fds) in sets.items():
        if not g:
            continue
        if fds is None:
            expected[g] = None
            continue
        prior = set().union(*(h for p,(_,h) in sets.items()
                             if set(p) < set(g)))
        result = {}
        for x,y in fds:
            if any((v,y) in fds for v in subsets if v < x):
                continue
            closure = set(x)
            while True:
                old = set(closure)
                for v,z in prior:
                    if v <= closure:
                        closure.add(z)
                if old == closure:
                    break
            result[(x,y)] = (("INHERITED" if y in closure else "EMERGENT"),
                             closure,prior)
        expected[g] = result
    return expected,all_rows,sets


class EmergenceTests(unittest.TestCase):
    def check_model(self,d):
        expected,rows,sets = oracle(d)
        actual = analyze(d)
        self.assertEqual({tuple(r["sources"]) for r in actual["coalitions"]}, set(expected))
        for r in actual["coalitions"]:
            g = tuple(r["sources"])
            exp = expected[g]
            if exp is None:
                self.assertEqual(r["status"],"INCONSISTENT")
                self.assertNotIn("minimal_dependencies",r)
                continue
            self.assertEqual(r["status"],"CONSISTENT")
            self.assertEqual(r["compatible_world_count"],len(sets[g][0]))
            got = {(frozenset(a["determinant"]),a["dependent"]):a for a in r["minimal_dependencies"]}
            self.assertEqual(set(got),set(exp))
            self.assertEqual(r["new_count"],sum(v[0]=="EMERGENT" for v in exp.values()))
            for (x,y),(status,closure,prior) in exp.items():
                a = got[x,y]
                self.assertEqual(a["status"],status)
                if status != "EMERGENT":
                    continue
                equal = set(a["abstract_pair_agrees_on"])
                self.assertEqual(equal, closure)
                self.assertEqual(set(a["inherited_closure"]),closure)
                self.assertTrue(x <= equal and y not in equal)
                for lhs,rhs in prior:
                    self.assertTrue(not lhs <= equal or rhs in equal)
                self.assertEqual(set(a["omit_one_source_witnesses"]),set(g))
                for source,(u,v) in a["omit_one_source_witnesses"].items():
                    self.assertTrue({u,v} <= sets[tuple(t for t in g if t!=source)][0])
                    self.assertTrue(all(rows[u][k]==rows[v][k] for k in x))
                    self.assertNotEqual(rows[u][y],rows[v][y])
        return actual

    def test_xor(self):
        d = json.loads((ROOT/"examples/coalition-xor.json").read_text())
        r = self.check_model(d)["coalitions"]
        self.assertEqual([x["new_count"] for x in r],[0,0,3])
        self.assertEqual(affine(d)["coalitions"][-1]["new_dimension"],0)

    def test_transitive_inheritance(self):
        d = model(3,[lambda t:t[0]==t[1],lambda t:t[1]==t[2]])
        r = self.check_model(d)["coalitions"][-1]
        self.assertEqual(r["new_count"],0)
        self.assertEqual(len(r["minimal_dependencies"]),6)

    def test_constants_and_contradiction(self):
        d = model(2,[lambda t:t[0]==0,lambda t:t[0]==1,lambda t:True])
        self.check_model(d)

    def test_duplicate_feature_vectors(self):
        d = model(2,[lambda t:t[0]==t[1]])
        d["worlds"].append({"id":"dup","values":[0,0]})
        d["sources"][0]["allows"].append("dup")
        self.check_model(d)

    def test_exhaustive_square_filters(self):
        for a,b in itertools.product(range(16),repeat=2):
            d = model(2,[lambda t: a & (1 << (2*t[0]+t[1])),
                         lambda t: b & (1 << (2*t[0]+t[1]))])
            self.check_model(d)

    def test_seeded_models(self):
        rng = random.Random(261218)
        for _ in range(256):
            n = rng.randint(2,4)
            d = model(n,[lambda t:True]*rng.randint(1,4))
            for s in d["sources"]:
                s["allows"] = [w for w in s["allows"] if rng.randrange(4)]
            self.check_model(d)

    def test_invalid_and_limit(self):
        d = model(2,[lambda t:True])
        d["worlds"][0]["values"][0]=True
        with self.assertRaises(ValueError):
            analyze(d)
        with self.assertRaises(ValueError):
            analyze(model(2,[lambda t:True]*7))


if __name__ == "__main__":
    unittest.main()
