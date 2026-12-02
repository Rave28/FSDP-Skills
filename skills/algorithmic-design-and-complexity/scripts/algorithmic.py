#!/usr/bin/env python3
"""Bounded exact algorithm design demonstrations; no external dependencies."""
import argparse
import itertools
import json
import math
import sys
from pathlib import Path

MAX_INPUT = 2_000_000


def integer(v, low, high, name):
    if type(v) is not int or not low <= v <= high:
        raise ValueError(f"{name}: expected integer in [{low},{high}]")
    return v


def fields(d, required, optional=()):
    if not isinstance(d, dict) or not set(required) <= d.keys() or d.keys() - set(required) - set(optional):
        raise ValueError("missing or unexpected fields")


def graph(n, edges):
    if not isinstance(edges, list) or len(edges) > 150000:
        raise ValueError("edges must be a bounded list")
    adj = [set() for _ in range(n)]
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2:
            raise ValueError("edge must contain two vertices")
        u, v = (integer(x, 0, n-1, "endpoint") for x in edge)
        if u == v or v in adj[u]:
            raise ValueError("self-loop or duplicate undirected edge")
        adj[u].add(v); adj[v].add(u)
    return adj


def frontier(d):
    fields(d, ["mode", "n", "edges", "order"], ["weights", "state_cap"])
    n = integer(d["n"], 0, 1000, "n")
    adj = graph(n, d["edges"])
    order = d["order"]
    if not isinstance(order, list) or len(order) != n or any(type(v) is not int for v in order) or set(order) != set(range(n)):
        raise ValueError("order must be a permutation")
    w = d.get("weights", [1]*n)
    if not isinstance(w, list) or len(w) != n:
        raise ValueError("weights must have n entries")
    w = [integer(x, -10**15, 10**15, "weight") for x in w]
    cap = integer(d.get("state_cap", 100000), 1, 100000, "state_cap")
    pos = {v:i for i,v in enumerate(order)}
    last = {v:max((pos[u] for u in adj[v]), default=-1) for v in order}
    widths = [sum(last[v] >= i for v in order[:i]) for i in range(n+1)]
    # Value and a full realizing prefix witness. This trades additional memory for a simple decoder.
    states = {(): (0, ())}; counts = [1]; transitions = 0
    for i,v in enumerate(order):
        nxt = {}
        for key,(val, chosen) in states.items():
            for take in (False, True):
                if take and any(u in adj[v] for u in key):
                    continue
                new_key = tuple(u for u in key if last[u] > i)
                if take and last[v] > i:
                    new_key += (v,)
                candidate = (val + (w[v] if take else 0), chosen + ((v,) if take else ()))
                if new_key not in nxt or candidate[0] > nxt[new_key][0] or (candidate[0] == nxt[new_key][0] and candidate[1] < nxt[new_key][1]):
                    nxt[new_key] = candidate
                transitions += 1
                if len(nxt) > cap:
                    return {"status":"STATE_LIMIT", "completed_layers":i, "frontier_width":max(widths), "state_counts":counts, "state_cap":cap, "optimality_certified":False}
        states = nxt; counts.append(len(states))
    val, chosen = states[()]
    assert val == sum(w[v] for v in chosen) and all(v not in adj[u] for u,v in itertools.combinations(chosen,2))
    return {"status":"EXACT_OPTIMUM", "optimum":val, "witness":list(chosen), "frontier_width":max(widths), "frontier_widths":widths, "state_counts":counts, "max_states":max(counts), "transitions":transitions, "state_bound":str(2**max(widths)), "optimality_certified":True}


def cnf_reduction(d):
    fields(d, ["mode", "nvars", "clauses"], ["assignment", "independent_set"])
    n = integer(d["nvars"], 0, 2000, "nvars")
    clauses = d["clauses"]
    if not isinstance(clauses, list) or len(clauses) > 400:
        raise ValueError("clauses must be a bounded list")
    nodes = []
    for j,cl in enumerate(clauses):
        if not isinstance(cl, list):
            raise ValueError("clause must be a list")
        for lit in cl:
            integer(lit, -n, n, "literal")
            if lit == 0:
                raise ValueError("zero literal")
            nodes.append((j,lit))
            if len(nodes)>400:
                raise ValueError("at most 400 literal occurrences")
    edges = [[i,j] for i,(ci,li) in enumerate(nodes) for j,(cj,lj) in enumerate(nodes[:i]) if ci==cj or li==-lj]
    # Ordered vertex IDs are deterministic, even for duplicate literals.
    result = {"status":"REDUCTION_CONSTRUCTED", "target_size":len(clauses), "graph":{"n":len(nodes),"edges":edges,"order":list(range(len(nodes)))}, "occurrences":[{"clause":c,"literal":l} for c,l in nodes], "empty_clause_present":any(not cl for cl in clauses)}
    def satisfies(a):
        return all(any(a[abs(l)-1] == (l>0) for l in cl) for cl in clauses)
    if "assignment" in d:
        a = d["assignment"]
        if not isinstance(a,list) or len(a)!=n or any(type(x) is not bool for x in a):
            raise ValueError("assignment must contain nvars booleans")
        if not satisfies(a):
            result["assignment_status"]="NOT_SATISFYING"
        else:
            result["assignment_status"]="SATISFYING"
            result["encoded_independent_set"]=[next(i for i,(c,l) in enumerate(nodes) if c==j and a[abs(l)-1]==(l>0)) for j in range(len(clauses))]
    if "independent_set" in d:
        s=d["independent_set"]
        if not isinstance(s,list) or any(type(x) is not int or not 0<=x<len(nodes) for x in s) or len(set(s))!=len(s):
            raise ValueError("invalid independent_set vertex list")
        independent=all(nodes[i][0]!=nodes[j][0] and nodes[i][1]!=-nodes[j][1] for i,j in itertools.combinations(s,2))
        if len(s)!=len(clauses) or not independent:
            result["witness_status"]="NOT_TARGET_WITNESS"
        else:
            a=[False]*n
            for i in s:
                lit=nodes[i][1]; a[abs(lit)-1]=(lit>0)
            assert satisfies(a)
            result.update(witness_status="DECODED_SATISFYING_ASSIGNMENT", decoded_assignment=a)
    return result


def comparison(d):
    fields(d,["mode","task","n"])
    n=integer(d["n"],1,10000,"n")
    if d["task"]=="sort_distinct":
        # (N-1).bit_length() is ceil(log2(N)) including N=1.
        return {"status":"MODEL_SPECIFIC_LOWER_BOUND", "worst_case_comparisons_at_least":(math.factorial(n)-1).bit_length(), "model":"deterministic binary comparisons of n distinct keys; output their order", "attainment_not_claimed":True}
    if d["task"]=="maximum":
        return {"status":"MATCHED_LOWER_AND_UPPER_BOUND", "worst_case_comparisons":n-1, "model":"deterministic pairwise key comparisons; identify maximum", "witness_algorithm":"maintain largest key seen so far"}
    raise ValueError("unsupported comparison task")


def solve(d):
    if not isinstance(d,dict): raise ValueError("expected object")
    mode=d.get("mode")
    if mode=="frontier": return frontier(d)
    if mode=="cnf_reduction": return cnf_reduction(d)
    if mode=="comparison": return comparison(d)
    raise ValueError("unsupported mode")


def load(text):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError("duplicate JSON key")
            d[k]=v
        return d
    def bad(s): raise ValueError("non-finite number")
    if len(text)>MAX_INPUT: raise ValueError("input too large")
    return json.loads(text,object_pairs_hook=pairs,parse_constant=bad)


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("input",nargs="?"); a=p.parse_args()
    try:
        if a.input:
            with Path(a.input).open(encoding="utf-8") as f: text=f.read(MAX_INPUT+1)
        else: text=sys.stdin.read(MAX_INPUT+1)
        print(json.dumps(solve(load(text)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,OSError,OverflowError,RecursionError) as e:
        print(json.dumps({"status":"INVALID_INPUT","error":str(e)})); return 2
    return 0

if __name__=="__main__": sys.exit(main())
