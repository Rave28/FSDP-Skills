#!/usr/bin/env python3
"""Exact bounded reach-avoid for finite action-selected nondeterministic plants."""
import argparse
import json

MAX_NODES = 50000


class Limit(Exception):
    pass


def label(x):
    if type(x) is not str or not 1 <= len(x) <= 100:
        raise ValueError("invalid identifier")
    return x


def names(x, universe, allow_empty=False):
    if type(x) is not list or (not x and not allow_empty):
        raise ValueError("expected nonempty identifier list")
    result = frozenset(label(s) for s in x)
    if len(result) != len(x) or not result <= universe:
        raise ValueError("duplicate or unknown state")
    return result


def parse(d):
    if type(d) is not dict or set(d) != {"states", "initial", "safe", "goal", "horizon"}:
        raise ValueError("invalid top-level fields")
    states = d["states"]
    h = d["horizon"]
    if type(h) is not int or not 0 <= h <= 16:
        raise ValueError("horizon must be integer 0..16")
    if type(states) is not dict or not 1 <= len(states) <= 64:
        raise ValueError("state count must be 1..64")
    universe = frozenset(label(s) for s in states)
    initial = names(d["initial"], universe)
    safe = names(d["safe"], universe, True)
    goal = names(d["goal"], universe, True)
    if not goal <= safe:
        raise ValueError("goal must be a subset of safe")
    obs, menus = {}, {}
    for s, row in states.items():
        if type(row) is not dict or set(row) != {"observation", "actions"}:
            raise ValueError("invalid state fields")
        obs[s] = label(row["observation"])
        if type(row["actions"]) is not dict or len(row["actions"]) > 32:
            raise ValueError("invalid action menu")
        menus[s] = {label(a): names(dst, universe) for a, dst in row["actions"].items()}
    return initial, safe, goal, h, obs, menus


def solve(d, max_nodes=MAX_NODES):
    initial, safe, goal, h, obs, menus = parse(d)
    memo, nodes = {}, {}

    def partition(b):
        groups = {}
        for s in sorted(b):
            groups.setdefault(obs[s], set()).add(s)
        return {o: frozenset(v) for o, v in sorted(groups.items())}

    def visit(b, remaining):
        key = (b, remaining)
        if key in memo:
            return memo[key]
        if len(nodes) >= max_nodes:
            raise Limit("belief expansion limit")
        nid = str(len(nodes))
        memo[key] = nid
        node = {"belief": sorted(b), "remaining": remaining}
        nodes[nid] = node
        if not b <= safe:
            node.update(status="LOSE", reason="UNSAFE_STATE", witness=sorted(b-safe))
        elif b <= goal:
            node.update(status="WIN", rank=0, stop=True)
        elif remaining == 0:
            node.update(status="LOSE", reason="HORIZON_EXHAUSTED", witness=sorted(b-goal))
        else:
            common = set.intersection(*(set(menus[s]) for s in b))
            if not common:
                node.update(status="LOSE", reason="NO_COMMON_ACTION",
                            menus={s: sorted(menus[s]) for s in sorted(b)})
            else:
                best, rejected = None, {}
                for a in sorted(common):
                    post = frozenset().union(*(menus[s][a] for s in b))
                    children = {o: visit(v, remaining-1) for o, v in partition(post).items()}
                    losses = [o for o, i in children.items() if nodes[i]["status"] == "LOSE"]
                    if losses:
                        o = losses[0]
                        rejected[a] = {"observation": o, "child": children[o]}
                    else:
                        rank = 1 + max(nodes[i]["rank"] for i in children.values())
                        if best is None or rank < best[0]:
                            best = (rank, a, children)
                if best is None:
                    node.update(status="LOSE", reason="ALL_COMMON_ACTIONS_LOSE", rejected=rejected)
                else:
                    rank, action, children = best
                    node.update(status="WIN", rank=rank, action=action, children=children)
        return nid

    try:
        roots = {o: visit(b, h) for o, b in partition(initial).items()}
    except Limit as e:
        return {"status": "UNRESOLVED_RESOURCE_LIMIT", "reason": str(e),
                "expanded": len(nodes)}
    win = all(nodes[i]["status"] == "WIN" for i in roots.values())
    # Export only the selected policy and all-action obstruction, rather than
    # unattached search branches.
    keep = set()
    def retain(i):
        if i in keep:
            return
        keep.add(i)
        n = nodes[i]
        for c in n.get("children", {}).values():
            retain(c)
        for v in n.get("rejected", {}).values():
            retain(v["child"])
    for i in roots.values():
        retain(i)
    result = {"status": "WIN" if win else "LOSE_WITHIN_HORIZON",
              "roots": roots, "nodes": {i: n for i, n in nodes.items() if i in keep},
              "expanded": len(nodes)}
    if win:
        result["worst_steps"] = max(nodes[i]["rank"] for i in roots.values())
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    args = p.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            d = json.load(f)
        out = solve(d)
    except (ValueError, OSError) as e:
        p.exit(2, f"INPUT_ERROR: {e}\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
