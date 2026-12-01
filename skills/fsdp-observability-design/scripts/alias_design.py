#!/usr/bin/env python3
"""Fixed, nonadaptive finite joint-observation decision design.
Reads exact declared string-valued records only. No inference of world completeness or physical query feasibility.
"""
from itertools import combinations, product
from functools import reduce
from operator import and_
from pathlib import Path
import argparse, json, sys

class SearchLimit(Exception): pass

def intersection(masks, full):
    return reduce(and_,masks,full)

def cores(actions, full):
    """Inclusion-minimal conflicts; action universe given by full bit mask."""
    assert full>0 and all(0<=a<=full and a&full==a for a in actions)
    out=[]
    for k in range(1,min(len(actions),full.bit_count())+1):
        for c in combinations(range(len(actions)),k):
            s=frozenset(c)
            if any(frozenset(d)<=s for d in out): continue
            if intersection((actions[i] for i in c),full)==0: out.append(c)
    return out

def joint_constraints(actions, records, full, tuple_limit=None):
    """One distinguishing-coordinate mask per actual joint alias tuple.
    records[i]: exact nonempty set of tuples (base, feature0,...,featureK-1).
    No assumption that feature marginals are independently attainable.
    """
    assert len(actions)==len(records)>0 and all(records)
    arity=len(records[0][0]); assert arity>=1
    assert all(len(r)==arity for rs in records for r in rs)
    constraints={}
    used=0
    for core in cores(actions,full):
        for rr in product(*(records[i] for i in core)):
            used+=1
            if tuple_limit is not None and used>tuple_limit: raise SearchLimit("joint alias tuple limit")
            if len({r[0] for r in rr})!=1: continue
            d=sum(1<<(j-1) for j in range(1,arity) if len({r[j] for r in rr})>1)
            constraints.setdefault(d,(core,rr))
    # Any superset constraint is implied by its subset. Retain witnesses for minimal masks.
    return {d:w for d,w in constraints.items() if not any(e!=d and e&d==e for e in constraints)}

def solve(data):
    if not isinstance(data,dict): raise ValueError("object required")
    def names(x,label,empty=False):
        if not isinstance(x,list) or (not empty and not x) or any(not isinstance(v,str) or not v for v in x) or len(set(x))!=len(x): raise ValueError(label+" must be a distinct string list")
        return x
    a=names(data.get("actions"),"actions"); f=names(data.get("features"),"features",True)
    worlds=data.get("worlds")
    if not isinstance(worlds,list) or not worlds or any(not isinstance(w,dict) for w in worlds): raise ValueError("nonempty worlds array required")
    ids=names([w.get("id") for w in worlds],"world IDs")
    if len(a)>8 or len(f)>12 or len(worlds)>12: raise SearchLimit("8 actions, 12 features, 12 worlds maximum")
    actions=[]; records=[]
    for w in worlds:
        aa=names(w.get("acceptable_actions"),"acceptable_actions",True)
        if any(x not in a for x in aa): raise ValueError("unknown action")
        actions.append(sum(1<<a.index(x) for x in aa))
        rr=w.get("records")
        if not isinstance(rr,list) or not rr or any(not isinstance(r,list) or len(r)!=1+len(f) or any(not isinstance(v,str) for v in r) for r in rr): raise ValueError("records require [base, feature0,...] string arrays; at least one per world")
        unique=sorted(set(map(tuple,rr)))
        if len(unique)>32: raise SearchLimit("32 distinct records per world maximum")
        records.append(unique)
    full=(1<<len(a))-1
    c=joint_constraints(actions,records,full,tuple_limit=200000)
    valid=[m for m in range(1<<len(f)) if all(m&d for d in c)]
    best=min((m.bit_count() for m in valid),default=None)
    def selected(m): return [v for j,v in enumerate(f) if m>>j&1]
    witnesses=[]
    for d,(core,rr) in sorted(c.items()):
        witnesses.append(dict(distinguishing_features=selected(d),worlds=[ids[i] for i in core],full_records=[list(r) for r in rr],acceptable_actions=[worlds[i]['acceptable_actions'] for i in core]))
    return dict(status='FIXED_DESIGN_FOUND' if best is not None else 'NO_FIXED_DESIGN_IN_DECLARED_CLASS',minimum_fixed_count=best,optimal_fixed_sets=[selected(m) for m in valid if m.bit_count()==best],constraints=witnesses,scope='Exact finite static jointly attainable record model; assumes all offered feature acquisitions jointly eligible by decision time. Not authority, field validation, complete-world certification, or an adaptive optimum.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);args=p.parse_args()
    try: out=solve(json.loads(args.input.read_text(encoding='utf-8')))
    except SearchLimit as e: out=dict(status='SEARCH_LIMIT',reason=str(e));print(json.dumps(out,indent=2));return 2
    except (ValueError,TypeError,OSError) as e: out=dict(status='INVALID_INPUT',reason=str(e));print(json.dumps(out,indent=2));return 2
    print(json.dumps(out,indent=2));return 0

if __name__=='__main__':sys.exit(main())
