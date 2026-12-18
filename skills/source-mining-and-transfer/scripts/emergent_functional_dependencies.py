#!/usr/bin/env python3
"""Discover finite coalition-emergent functional dependencies, without a chosen target."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from emergent_affine_consequences import parse, need, unique_object

MAX_FEATURES = 8
MAX_SOURCES = 6
MAX_WORLDS = 64


def closure_table(pair_masks, n):
    """For each determinant X, intersect all agreement masks containing X."""
    full = (1 << n) - 1
    table = [full] * (full + 1)
    for mask in pair_masks:
        table[mask] = mask
    for bit in range(n):
        for mask in range(full + 1):
            if not mask & (1 << bit):
                table[mask] &= table[mask | (1 << bit)]
    return table


def inherited_closure(x, predecessors):
    """Least set containing x closed under all predecessor FD theories."""
    while True:
        old = x
        for cl in predecessors:
            x |= cl[x]
        if x == old:
            return x


def analyze(data):
    features, records, by = parse(data)
    n = len(features)
    need(n <= MAX_FEATURES and len(by) <= MAX_SOURCES and
         len(records) <= MAX_WORLDS, "functional dependency search exceeds limits")
    source_ids = sorted(by)
    full = (1 << n) - 1
    worlds = {0: frozenset(records)}
    tables = {}
    pairs = {}
    agreements = {}
    for a, b in combinations(sorted(records), 2):
        agreements[a, b] = sum(1 << i for i in range(n)
                               if records[a][i+1] == records[b][i+1])

    def names(mask):
        return [f for i, f in enumerate(features) if mask & (1 << i)]

    def build(ws):
        p = {}
        for pair, agree in agreements.items():
            if pair[0] in ws and pair[1] in ws:
                p.setdefault(agree, pair)
        return p, closure_table(p, n)

    pairs[0], tables[0] = build(worlds[0])
    results = []
    for mask in range(1, 1 << len(source_ids)):
        members = [i for i in range(len(source_ids)) if mask & (1 << i)]
        prev = [mask ^ (1 << i) for i in members]
        ws = worlds[mask] = worlds[prev[0]] & by[source_ids[members[0]]]
        row = {"sources": [source_ids[i] for i in members],
               "compatible_world_count": len(ws)}
        if not ws:
            results.append(row | {"status": "INCONSISTENT"})
            continue
        # All predecessors of a consistent coalition are consistent.
        pairs[mask], tables[mask] = build(ws)
        cl = tables[mask]
        lower = [inherited_closure(x, [tables[p] for p in prev])
                 for x in range(full + 1)]
        minimal = []
        for x in range(full + 1):
            for i in range(n):
                bit = 1 << i
                if x & bit or not cl[x] & bit:
                    continue
                if any(cl[x ^ (1 << j)] & bit for j in range(n) if x & (1 << j)):
                    continue  # nonminimal determinant in the full coalition
                fd = {"determinant": names(x), "dependent": features[i]}
                if lower[x] & bit:
                    minimal.append(fd | {"status": "INHERITED"})
                    continue
                witnesses = {}
                for t, p in zip(members, prev):
                    witness = next(pair for agree, pair in sorted(pairs[p].items())
                                   if agree & x == x and not agree & bit)
                    witnesses[source_ids[t]] = list(witness)
                minimal.append(fd | {"status": "EMERGENT",
                    "inherited_closure": names(lower[x]),
                    "abstract_pair_agrees_on": names(lower[x]),
                    "omit_one_source_witnesses": witnesses})
        results.append(row | {"status": "CONSISTENT",
            "minimal_dependencies": minimal,
            "new_count": sum(d["status"] == "EMERGENT" for d in minimal)})
    return {"status": "ANALYZED", "features": features,
            "coalitions": results,
            "scope": "Exact declared finite worlds; inclusion-minimal determinants; FD implication only."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    args = p.parse_args()
    try:
        need(args.input.stat().st_size <= 4_000_000, "file too large")
        print(json.dumps(analyze(json.loads(args.input.read_text(),
            object_pairs_hook=unique_object)), indent=2, sort_keys=True))
    except (ValueError, OSError, TypeError) as e:
        print(json.dumps({"status": "INPUT_ERROR", "message": str(e)}))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
