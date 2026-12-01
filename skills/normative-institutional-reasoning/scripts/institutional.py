#!/usr/bin/env python3
"""Exact finite declared-rule semantics, not legal interpretation or authority."""
import argparse
import heapq
import json
import re
import sys
from pathlib import Path

MAX_INPUT=300000


def fields(d, req, opt=()):
    if not isinstance(d,dict) or not set(req)<=d.keys() or d.keys()-set(req)-set(opt): raise ValueError('missing or unexpected fields')


def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{0,63}',x): raise ValueError('invalid identifier')
    return x


def ids(raw,cap,nonempty=False):
    if not isinstance(raw,list) or len(raw)>cap or (nonempty and not raw):raise ValueError('invalid list length')
    a=[ident(x) for x in raw]
    if len(set(a))!=len(a): raise ValueError('duplicate identifier')
    return a


def boolmap(raw,allowed,complete=False):
    if not isinstance(raw,dict) or raw.keys()-allowed or (complete and raw.keys()!=allowed) or any(type(v) is not bool for v in raw.values()): raise ValueError('facts must be declared booleans; worlds must be complete')
    return raw


def intersect(base,items):
    x=set(base)
    for _,allowed in items:x.intersection_update(allowed)
    return x


def minimal_core(base,items):
    # Subset-minimal in fixed enabled restriction system, not minimum cardinality, not a repair action.
    core=list(items)
    if intersect(base,core):return []
    i=0
    while i<len(core):
        reduced=core[:i]+core[i+1:]
        if not intersect(base,reduced):core=reduced
        else:i+=1
    return [k for k,_ in core]


def solve(d):
    fields(d,['actions','facts','authorization','rules','worlds'])
    actions=ids(d['actions'],32,True); aset=set(actions); facts=set(ids(d['facts'],32)); auth=d['authorization']
    if auth not in ('open','explicit'): raise ValueError('authorization must be open or explicit')
    rr=d['rules']; ww=d['worlds']
    if not isinstance(rr,list) or len(rr)>64 or not isinstance(ww,list) or not 1<=len(ww)<=256:raise ValueError('rule/world limit')
    rules={}
    for r in rr:
        fields(r,['id','when','kind','actions'],['suppresses'])
        rid=ident(r['id']);when=boolmap(r['when'],facts);kind=r['kind']; aa=set(ids(r['actions'],32)); suppress=ids(r.get('suppresses',[]),64)
        if rid in rules or aa-aset or kind not in ('constraint','permission','waiver') or (kind=='waiver' and aa):raise ValueError('invalid rule id, kind or action set')
        rules[rid]={'when':when,'kind':kind,'actions':aa,'suppresses':suppress}
    # Direct explicit defeats only. A global DAG avoids ambiguous recursive defeat semantics.
    indeg={k:0 for k in rules}; incoming={k:[] for k in rules}
    for k,r in rules.items():
        for j in r['suppresses']:
            if j not in rules or j==k:raise ValueError('unknown or self suppresses target')
            indeg[j]+=1;incoming[j].append(k)
    ready=[k for k,n in indeg.items() if n==0];heapq.heapify(ready);order=[]
    while ready:
        k=heapq.heappop(ready);order.append(k)
        for j in rules[k]['suppresses']:
            indeg[j]-=1
            if indeg[j]==0:heapq.heappush(ready,j)
    if len(order)!=len(rules):raise ValueError('cyclic suppression relation; specify a different semantics explicitly')
    results=[]; seen=set(); common=set(aset); union=set(); witnesses={}
    for w in ww:
        fields(w,['id','facts']);wid=ident(w['id']); wf=boolmap(w['facts'],facts,True)
        if wid in seen:raise ValueError('duplicate world ID')
        seen.add(wid)
        active={k for k,r in rules.items() if all(wf[f]==v for f,v in r['when'].items())}
        enabled=set(); suppressed={}
        for k in order:
            if k not in active:continue
            blockers=sorted(j for j in incoming[k] if j in enabled)
            if blockers:suppressed[k]=blockers
            else:enabled.add(k)
        permit=set().union(*(rules[k]['actions'] for k in enabled if rules[k]['kind']=='permission'))
        restrictions=[(k,rules[k]['actions']) for k in sorted(enabled) if rules[k]['kind']=='constraint']
        items=restrictions+([('@permission_gate',permit)] if auth=='explicit' else [])
        feasible=intersect(aset,items);common.intersection_update(feasible);union.update(feasible)
        blockers={a:[k for k,allowed in items if a not in allowed] for a in sorted(aset-feasible)}
        for a,b in blockers.items():witnesses.setdefault(a,{'world':wid,'blockers':b})
        results.append({'world':wid,'applicable_rules':sorted(active),'enabled_rules':sorted(enabled),'suppressed_rules':suppressed,'explicit_permissions':sorted(permit),'admissible_actions':sorted(feasible),'action_exclusions':blockers,'subset_minimal_conflict_core':minimal_core(aset,items) if not feasible else [],'conflict_core_scope':'fixed enabled restrictions and computed permission gate; not a minimum repair'})
    infeasible=[r['world'] for r in results if not r['admissible_actions']]
    return {'status':'COMMON_ACTION_EXISTS' if common else 'SOME_WORLD_HAS_CONFLICT' if infeasible else 'NO_COMMON_ACTION','semantics':'direct enabled-rule suppression DAG; declared finite world list only','authorization_model':auth,'worlds':results,'worlds_without_admissible_action':infeasible,'common_actions':sorted(common),'possible_actions_in_some_world':sorted(union),'counterexample_for_each_noncommon_action':{a:witnesses[a] for a in sorted(aset-common)},'not_actual_authority':True}


def load(text):
    if len(text)>MAX_INPUT:raise ValueError('input too large')
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def bad(_):raise ValueError('nonfinite number')
    return json.loads(text,object_pairs_hook=pairs,parse_constant=bad)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');a=p.parse_args()
    try:
        if a.input:
            with Path(a.input).open(encoding='utf-8') as f:text=f.read(MAX_INPUT+1)
        else:text=sys.stdin.read(MAX_INPUT+1)
        print(json.dumps(solve(load(text)),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)}));return 2
    return 0

if __name__=='__main__':sys.exit(main())
