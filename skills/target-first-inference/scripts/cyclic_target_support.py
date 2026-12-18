#!/usr/bin/env python3
"""Exact score support and completion counts over arbitrary finite relations."""
import argparse
import itertools
import json
from dataclasses import dataclass
from pathlib import Path

MAX_VARS = 64
MAX_RELATIONS = 128
MAX_ROWS = 20000
MAX_WORK = 300000


class SearchLimit(Exception):
    pass


def need(ok, message):
    if not ok:
        raise ValueError(message)


def name(s):
    return type(s) is str and 0 < len(s) <= 100


def unique_object(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result, "duplicate JSON key")
        result[k] = v
    return result


@dataclass
class Factor:
    variables: tuple
    # Row -> score -> (count, witness for already eliminated variables).
    table: dict


def parse(d):
    need(type(d) is dict and set(d) in ({"relations", "weights"},
         {"relations", "weights", "order"}), "invalid root fields")
    rs, weights = d["relations"], d["weights"]
    need(type(rs) is list and rs and type(weights) is dict, "invalid relations or weights")
    if len(rs) > MAX_RELATIONS:
        raise SearchLimit("relation limit")
    domains, ids, factors, nrows = {}, set(), [], 0
    for r in rs:
        need(type(r) is dict and set(r) == {"id", "variables", "rows"}, "invalid relation fields")
        i, vs, rows = r["id"], r["variables"], r["rows"]
        need(name(i) and i not in ids, "invalid or duplicate relation id")
        ids.add(i)
        need(type(vs) is list and all(name(v) for v in vs) and len(set(vs)) == len(vs), "invalid scope")
        need(type(rows) is list, "rows must be an array")
        nrows += len(rows)
        if nrows > MAX_ROWS:
            raise SearchLimit("input row limit")
        table = {}
        for v in vs:
            domains.setdefault(v, set())
        for row in rows:
            need(type(row) is list and len(row) == len(vs) and all(type(x) is str and len(x) <= 100 for x in row),
                 "invalid relation row")
            key = tuple(row)
            need(key not in table, "duplicate relation row")
            table[key] = {0: (1, {})}
            for v, x in zip(vs, row):
                domains[v].add(x)
        factors.append(Factor(tuple(vs), table))
    if len(domains) > MAX_VARS:
        raise SearchLimit("variable limit")
    need(set(weights) <= set(domains), "unknown weighted variable")
    for v, w in weights.items():
        need(type(w) is dict and all(type(k) is str and type(x) is int and abs(x) <= 10**12
                                     for k, x in w.items()), "invalid integer weight")
        need(domains[v] <= set(w), "missing weight for admitted relation value")
    order = d.get("order")
    if "order" in d:
        need(type(order) is list and all(name(v) for v in order) and
             len(order) == len(domains) and set(order) == set(domains), "order must permute all variables")
    return factors, domains, weights, order


def analyze(d, max_work=MAX_WORK):
    """Budget counts row-pair, score-pair and projection contributions."""
    work = 0
    max_scope = 0
    peak_terms = 0
    used_order = []

    def tick():
        nonlocal work
        work += 1
        if work > max_work:
            raise SearchLimit("intermediate work limit")

    def observe(f):
        nonlocal max_scope, peak_terms
        max_scope = max(max_scope, len(f.variables))
        peak_terms = max(peak_terms, sum(len(h) for h in f.table.values()))
        return f

    def add(h, score, n, witness):
        if score in h:
            old, old_witness = h[score]
            h[score] = (old+n, old_witness)
        else:
            h[score] = (n, witness)

    def join(a, b):
        shared = tuple(v for v in a.variables if v in b.variables)
        ai = [a.variables.index(v) for v in shared]
        bi = [b.variables.index(v) for v in shared]
        extra = [i for i, v in enumerate(b.variables) if v not in a.variables]
        vs = a.variables + tuple(b.variables[i] for i in extra)
        index = {}
        for key, h in b.table.items():
            index.setdefault(tuple(key[i] for i in bi), []).append((key, h))
        table = {}
        for ka, ha in a.table.items():
            for kb, hb in index.get(tuple(ka[i] for i in ai), ()):
                tick()
                key = ka + tuple(kb[i] for i in extra)
                h = table.setdefault(key, {})
                for sa, (na, wa) in ha.items():
                    for sb, (nb, wb) in hb.items():
                        tick()
                        # Bucket elimination means eliminated histories in
                        # different live factors have disjoint variable sets.
                        if wa.keys() & wb.keys():
                            raise RuntimeError("invalid eliminated-variable ownership")
                        add(h, sa+sb, na*nb, wa | wb)
        return observe(Factor(vs, table))

    def eliminate(f, v, weights):
        pos = f.variables.index(v)
        vs = f.variables[:pos] + f.variables[pos+1:]
        table = {}
        for key, h in f.table.items():
            key2 = key[:pos] + key[pos+1:]
            dest = table.setdefault(key2, {})
            for s, (n, w) in h.items():
                tick()
                if v in w:
                    raise RuntimeError("weight already eliminated")
                add(dest, s+weights.get(v, {}).get(key[pos], 0), n, w | {v: key[pos]})
        return observe(Factor(vs, table))

    def select(remaining, factors, domains):
        # Min-fill heuristic on the current interaction graph, tie-broken by
        # the product of domain sizes and a stable identifier. Not optimal.
        edges = {frozenset((a,b)) for f in factors for a,b in itertools.combinations(f.variables, 2)}
        def key(v):
            neighbors = sorted({u for f in factors if v in f.variables for u in f.variables if u != v})
            fill = sum(frozenset((a,b)) not in edges for a,b in itertools.combinations(neighbors, 2))
            product = len(domains[v])
            for u in neighbors:
                product *= len(domains[u])
            return (fill, product, v)
        return min(remaining, key=key)

    def combine(fs):
        fs = sorted(fs, key=lambda f: (len(f.table), f.variables))
        result = fs[0]
        for f in fs[1:]:
            result = join(result, f)
            if not result.table:
                break
        return result

    def inconsistent():
        return {"status": "INCONSISTENT_DATA", "compatible_count": 0,
                "support": [], "elimination_order": used_order}

    try:
        factors, domains, weights, order = parse(d)
        for f in factors:
            observe(f)
        if any(not f.table for f in factors):
            return inconsistent()
        remaining = set(domains)
        while remaining:
            v = order[len(used_order)] if order is not None else select(remaining, factors, domains)
            bucket = [f for f in factors if v in f.variables]
            factors = [f for f in factors if v not in f.variables]
            combined = combine(bucket)
            used_order.append(v)
            if not combined.table:
                return inconsistent()
            factors.append(eliminate(combined, v, weights))
            remaining.remove(v)
        final = combine(factors)
        if final.variables:
            raise RuntimeError("nonempty final scope")
        h = final.table.get((), {})
        if not h:
            return inconsistent()
        support = [{"value": s, "count": n, "witness": w} for s, (n, w) in sorted(h.items())]
        return {"status": "IDENTIFIED" if len(h) == 1 else "BOUNDED",
                "compatible_count": sum(x["count"] for x in support), "support": support,
                "minimum": support[0]["value"], "maximum": support[-1]["value"],
                "elimination_order": used_order, "maximum_materialized_scope": max_scope,
                "peak_factor_terms": peak_terms, "work": work}
    except SearchLimit as e:
        return {"status": "SEARCH_LIMIT", "reason": str(e), "work": work}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    args = p.parse_args()
    try:
        need(args.input.stat().st_size <= 8_000_000, "input too large")
        print(json.dumps(analyze(json.loads(args.input.read_text(), object_pairs_hook=unique_object)),
                         indent=2, sort_keys=True))
    except (ValueError, OSError, TypeError) as e:
        print(json.dumps({"status": "INPUT_ERROR", "message": str(e)}))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
