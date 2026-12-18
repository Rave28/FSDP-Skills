import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from belief_reach_avoid import solve


def direct(d):
    """Strong direct oracle: retain individual concrete traces, enumerate
    all feasible action choices and every possible outcome without memoizing."""
    states, safe, goal = d["states"], set(d["safe"]), set(d["goal"])
    def group(paths):
        cells = {}
        for path in paths:
            cells.setdefault(states[path[-1]]["observation"], []).append(path)
        return cells.values()
    def tree(paths, k):
        if any(p[-1] not in safe for p in paths):
            return None
        if all(p[-1] in goal for p in paths):
            return 0
        if not k:
            return None
        results = []
        for a in sorted({a for p in paths for a in states[p[-1]]["actions"]}):
            if any(a not in states[p[-1]]["actions"] for p in paths):
                continue
            leaves = [p + (s,) for p in paths for s in states[p[-1]]["actions"][a]]
            ranks = [tree(c, k-1) for c in group(leaves)]
            if None not in ranks:
                results.append(1 + max(ranks))
        return min(results) if results else None
    ranks = [tree(c, d["horizon"]) for c in group([(s,) for s in d["initial"]])]
    return max(ranks) if None not in ranks else None


def replay(d, r):
    """Replay all concrete states, including every nondeterministic branch."""
    nodes, states = r["nodes"], d["states"]
    for start in d["initial"]:
        def walk(s, nid, elapsed):
            n = nodes[nid]
            assert s in n["belief"] and s in d["safe"]
            assert elapsed + n["remaining"] == d["horizon"]
            if n.get("stop"):
                assert s in d["goal"] and elapsed <= r["worst_steps"]
                return
            for t in states[s]["actions"][n["action"]]:
                child = n["children"][states[t]["observation"]]
                assert nodes[child]["rank"] < n["rank"]
                walk(t, child, elapsed+1)
        walk(start, r["roots"][states[start]["observation"]], 0)


def check_obstruction(d, r):
    nodes, states = r["nodes"], d["states"]
    roots = {o: {s for s in d["initial"] if states[s]["observation"] == o}
             for o in {states[s]["observation"] for s in d["initial"]}}
    def check(i, b, k):
        n = nodes[i]
        assert set(n["belief"]) == b and n["remaining"] == k
        assert n["status"] == "LOSE"
        reason = n["reason"]
        if reason == "UNSAFE_STATE":
            assert b - set(d["safe"])
        elif reason == "HORIZON_EXHAUSTED":
            assert k == 0 and b - set(d["goal"])
        else:
            common = set.intersection(*(set(states[s]["actions"]) for s in b))
            if reason == "NO_COMMON_ACTION":
                assert not common
            else:
                assert reason == "ALL_COMMON_ACTIONS_LOSE"
                assert k and set(n["rejected"]) == common
                for a, ref in n["rejected"].items():
                    v = {t for s in b for t in states[s]["actions"][a]
                         if states[t]["observation"] == ref["observation"]}
                    assert v
                    check(ref["child"], v, k-1)
    losses = 0
    for o, b in roots.items():
        i = r["roots"][o]
        if nodes[i]["status"] == "LOSE":
            check(i, b, d["horizon"])
            losses += 1
    assert losses


class Tests(unittest.TestCase):
    def compare(self, d):
        expected = direct(d)
        r = solve(d)
        if expected is None:
            self.assertEqual(r["status"], "LOSE_WITHIN_HORIZON")
            check_obstruction(d, r)
        else:
            self.assertEqual(r["status"], "WIN")
            self.assertEqual(r["worst_steps"], expected)
            replay(d, r)
        return r

    def test_effect_reconciliation(self):
        d = json.loads((ROOT / "examples/recovery-ambiguous-effect.json").read_text())
        r = self.compare(d)
        self.assertEqual(r["worst_steps"], 2)
        root = r["nodes"][r["roots"]["unknown"]]
        self.assertEqual(root["action"], "reconcile")
        d["horizon"] = 1
        self.compare(d)
        d["horizon"] = 2
        d["states"]["confirmed_applied"]["observation"] = "quiescent_absence"
        self.assertEqual(self.compare(d)["status"], "LOSE_WITHIN_HORIZON")

    def test_history_not_only_latest_symbol(self):
        d = {"states": {
            "a": {"observation": "A", "actions": {"advance": ["x"]}},
            "b": {"observation": "B", "actions": {"advance": ["y"]}},
            "x": {"observation": "same", "actions": {"left": ["done"]}},
            "y": {"observation": "same", "actions": {"right": ["done"]}},
            "done": {"observation": "final", "actions": {}}},
            "initial": ["a", "b"], "safe": ["a", "b", "x", "y", "done"],
            "goal": ["done"], "horizon": 2}
        r = self.compare(d)
        actions = {r["nodes"][r["nodes"][i]["children"]["same"]]["action"]
                   for i in r["roots"].values()}
        self.assertEqual(actions, {"left", "right"})

    def test_nondeterministic_trap(self):
        d = {"states": {
            "s": {"observation": "x", "actions": {"gamble": ["g", "bad"], "wait": ["s"]}},
            "g": {"observation": "g", "actions": {}},
            "bad": {"observation": "g", "actions": {}}},
            "initial": ["s"], "safe": ["s", "g"], "goal": ["g"], "horizon": 3}
        self.compare(d)
        d["states"]["s"]["actions"]["sure"] = ["g"]
        self.assertEqual(self.compare(d)["worst_steps"], 1)

    def test_mixed_goal_non_goal_cannot_stop(self):
        d = {"states": {"s": {"observation": "same", "actions": {}},
                        "g": {"observation": "same", "actions": {}}},
             "initial": ["s", "g"], "safe": ["s", "g"], "goal": ["g"], "horizon": 0}
        self.compare(d)
        d["initial"] = ["g"]
        self.assertEqual(self.compare(d)["worst_steps"], 0)

    def test_seeded_direct_path_oracle(self):
        rng = random.Random(10661218)
        for _ in range(512):
            ids = [str(i) for i in range(rng.randint(2, 5))]
            states = {s: {"observation": str(rng.randrange(3)), "actions": {
                a: rng.sample(ids, rng.randint(1, min(2, len(ids))))
                for a in ["a", "b"] if rng.random() < .72}} for s in ids}
            safe = [s for s in ids if rng.random() < .82]
            goal = [s for s in safe if rng.random() < .45]
            d = {"states": states, "safe": safe, "goal": goal,
                 "initial": rng.sample(ids, rng.randint(1, len(ids))),
                 "horizon": rng.randrange(5)}
            self.compare(d)

    def test_input_and_resource_limits(self):
        d = json.loads((ROOT / "examples/recovery-ambiguous-effect.json").read_text())
        self.assertEqual(solve(d, max_nodes=1)["status"], "UNRESOLVED_RESOURCE_LIMIT")
        d["horizon"] = True
        with self.assertRaises(ValueError):
            solve(d)
        d["horizon"] = 2
        d["states"]["done"]["actions"]["invalid"] = []
        with self.assertRaises(ValueError):
            solve(d)


if __name__ == "__main__":
    unittest.main()
