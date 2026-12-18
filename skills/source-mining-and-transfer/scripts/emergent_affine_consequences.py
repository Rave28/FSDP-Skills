#!/usr/bin/env python3
"""Discover exact higher-order affine consequences from finite source filters."""
import argparse
from fractions import Fraction
from functools import reduce
import json
from math import gcd, lcm
from pathlib import Path

MAX_FEATURES = 12
MAX_WORLDS = 128
MAX_SOURCES = 8


def need(ok, message):
    if not ok:
        raise ValueError(message)


def valid_name(s):
    return type(s) is str and 0 < len(s) <= 100


def unique_object(pairs):
    d = {}
    for k, v in pairs:
        need(k not in d, "duplicate JSON key")
        d[k] = v
    return d


def primitive(v):
    den = lcm(*(x.denominator for x in v))
    out = [int(x*den) for x in v]
    g = reduce(gcd, (abs(x) for x in out), 0)
    if not g:
        return out
    out = [x//g for x in out]
    return [-x for x in out] if next(x for x in out if x) < 0 else out


def rref(rows, n):
    """Exact canonical row basis and pivot indices."""
    a = [[Fraction(x) for x in row] for row in rows]
    pivots = []
    for col in range(n):
        i = len(pivots)
        p = next((j for j in range(i, len(a)) if a[j][col]), None)
        if p is None:
            continue
        a[i], a[p] = a[p], a[i]
        x = a[i][col]
        a[i] = [y/x for y in a[i]]
        for j, row in enumerate(a):
            if j != i and row[col]:
                x = row[col]
                a[j] = [u-x*v for u, v in zip(row, a[i])]
        pivots.append(col)
        if len(pivots) == len(a):
            break
    return a[:len(pivots)], pivots


def kernel(rows, n):
    a, pivots = rref(rows, n)
    out = []
    for i in range(n):
        if i not in pivots:
            v = [Fraction(0)]*n
            v[i] = Fraction(1)
            for row, p in zip(a, pivots):
                v[p] = -row[i]
            out.append(primitive(v))
    return out


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def parse(d):
    need(type(d) is dict and set(d) == {"features", "worlds", "sources"}, "invalid root")
    features, worlds, sources = d["features"], d["worlds"], d["sources"]
    need(type(features) is list and 1 <= len(features) <= MAX_FEATURES and
         all(valid_name(x) and x != "constant" for x in features) and
         len(set(features)) == len(features), "invalid feature names")
    need(type(worlds) is list and 1 <= len(worlds) <= MAX_WORLDS, "invalid world count")
    records = {}
    for w in worlds:
        need(type(w) is dict and set(w) == {"id", "values"} and valid_name(w["id"]) and
             w["id"] not in records, "invalid/duplicate world")
        v = w["values"]
        need(type(v) is list and len(v) == len(features) and
             all(type(x) is int and abs(x) <= 10**9 for x in v), "invalid integer feature values")
        records[w["id"]] = [1]+v
    need(type(sources) is list and 1 <= len(sources) <= MAX_SOURCES, "invalid source count")
    by = {}
    for s in sources:
        need(type(s) is dict and set(s) == {"id", "allows"} and valid_name(s["id"]) and
             s["id"] not in by, "invalid/duplicate source")
        allowed = s["allows"]
        need(type(allowed) is list and all(valid_name(x) for x in allowed) and
             len(set(allowed)) == len(allowed) and set(allowed) <= records.keys(), "invalid allowed-world list")
        by[s["id"]] = frozenset(allowed)
    return features, records, by


def analyze(d):
    features, records, by = parse(d)
    n = len(features)+1
    ids = sorted(by)
    all_worlds = frozenset(records)
    worlds = {0: all_worlds}
    kernels = {}
    cached = {}

    def inv(ws):
        if ws not in cached:
            cached[ws] = kernel([records[w] for w in sorted(ws)], n)
        return cached[ws]

    kernels[0] = inv(all_worlds)
    coalitions = []
    for mask in range(1, 1 << len(ids)):
        members = [i for i in range(len(ids)) if mask & (1 << i)]
        predecessors = [mask ^ (1 << i) for i in members]
        # All immediate predecessors have smaller integer masks.
        i = members[0]
        ws = worlds[mask ^ (1 << i)] & by[ids[i]]
        worlds[mask] = ws
        base = {"sources": [ids[i] for i in members], "compatible_world_count": len(ws)}
        if not ws:
            coalitions.append(base | {"status": "INCONSISTENT"})
            continue
        k = kernels[mask] = inv(ws)
        # For a nonempty coalition, every immediate predecessor is consistent.
        lower, _ = rref([v for p in predecessors for v in kernels[p]], n)
        lo = len(lower)
        span = lower
        new = []
        for v in k:
            a, pivots = rref(span+[v], n)
            if len(pivots) > len(span):
                new.append(v)
                span = a
        if len(span) != len(k):
            raise RuntimeError("quotient basis dimension mismatch")
        certs = []
        for j, c in enumerate(new):
            # A dual vector annihilates all proper-coalition invariants and
            # every other chosen new basis vector, but not this one.
            rest = lower + [v for t,v in enumerate(new) if t != j]
            dual = next(z for z in kernel(rest, n) if dot(c,z))
            witnesses = {}
            for t, p in zip(members, predecessors):
                w = next(w for w in sorted(worlds[p]) if dot(c, records[w]))
                witnesses[ids[t]] = {"world": w, "residual": dot(c, records[w])}
            certs.append({"coefficients": c, "dual": dual, "dual_dot": dot(c,dual),
                          "omit_one_source_witnesses": witnesses})
        coalitions.append(base | {"status": "CONSISTENT", "invariant_dimension": len(k),
                                  "lower_span_dimension": lo, "new_dimension": len(new),
                                  "new_basis": certs})
    return {"status": "ANALYZED", "coefficient_order": ["constant"]+features,
            "background_basis": kernels[0], "coalitions": coalitions,
            "coalitions_checked": len(coalitions),
            "scope": "Exact declared finite worlds, affine equalities in the supplied features; no probabilistic or empirical claim."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    args = p.parse_args()
    try:
        need(args.input.stat().st_size <= 4_000_000, "file too large")
        data = json.loads(args.input.read_text(), object_pairs_hook=unique_object)
        print(json.dumps(analyze(data), indent=2, sort_keys=True))
    except (ValueError, OSError, TypeError) as e:
        print(json.dumps({"status": "INPUT_ERROR", "message": str(e)}))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
