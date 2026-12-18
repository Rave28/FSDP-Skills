#!/usr/bin/env python3
"""Exact finite timed passive decision tree with set-valued acceptable actions."""
import argparse,json,sys,hashlib
from functools import lru_cache
from pathlib import Path
from finite_target_design import atom
from adaptive_target_design import integer,unique_object,SearchLimit
MAX_MODELS=64;MAX_MEASUREMENTS=12;MAX_STATES=50000

def need(b,m):
    if not b:raise ValueError(m)
def label(x):return isinstance(x,str) and bool(x.strip()) and len(x)<=512

def analyze(payload):
    need(isinstance(payload,dict) and {'models','measurements','start_time','deadline'}<=set(payload)<={'models','measurements','start_time','deadline','erasure_budget'},'Exact model, measurements, start_time and deadline required')
    start=integer(payload['start_time'],'start_time');deadline=integer(payload['deadline'],'deadline',start)
    need(isinstance(payload['models'],list) and isinstance(payload['measurements'],dict),'Invalid model or measurement list')
    actions={}
    for m in payload['models']:
        need(isinstance(m,dict) and set(m)=={'id','acceptable_actions'},'Exact world fields required');w=m['id'];a=m['acceptable_actions']
        need(label(w) and w not in actions,'Unique world IDs required');need(isinstance(a,list) and len(a)<=128 and all(label(x) for x in a) and len(set(a))==len(a),'Distinct action names required');actions[w]=set(a)
    measurements={}
    for name,spec in payload['measurements'].items():
        need(label(name) and isinstance(spec,dict) and {'outcomes','duration'}<=set(spec) and set(spec)<={'outcomes','duration','ready_at'},'Invalid measurement fields');out=spec['outcomes']
        need(isinstance(out,dict) and set(out)<=set(actions),'Unknown outcome world');[atom(v) for v in out.values()]
        measurements[name]=(out,integer(spec.get('ready_at',0),'ready_at'),integer(spec['duration'],'duration',1))
    result={'scope':'EXACT_SUPPLIED_STATIC_FINITE_WORLDS_ONLY','design_class':'SERIAL_ONE_USE_DETERMINISTIC_PASSIVE_OBSERVATION_TREES','objective':'MINIMUM_WORST_CASE_READS_FOR_COMMON_ACCEPTABLE_ACTION_BY_DEADLINE','authority':'NOT_GRANTED','input_sha256':hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest(),'start_time':start,'deadline':deadline}
    budget=integer(payload.get('erasure_budget',0),'erasure_budget')
    if 'erasure_budget' in payload:
        result['erasure_budget']=budget
        result['design_class']='SERIAL_ONE_USE_PASSIVE_OBSERVATION_TREES_WITH_VISIBLE_BOUNDED_ERASURES'
    if not actions:return result|{'status':'INCONSISTENT_DATA'}
    if len(actions)>MAX_MODELS or len(measurements)>MAX_MEASUREMENTS:return result|{'status':'SEARCH_LIMIT','reason':'MODEL_OR_MEASUREMENT_LIMIT'}
    def common(C):return set.intersection(*(actions[w] for w in C))
    def groups(C,q):
        g={};out=measurements[q][0]
        for w in C:g.setdefault(atom(out[w]),[]).append(w)
        return [tuple(v) for v in g.values()]
    def core(C):
        # Remove redundant worlds; inclusion-minimal conflicting subset, not minimum size.
        r=list(C)
        for w in C:
            s=[x for x in r if x!=w]
            if s and not common(s):r=s
        return r
    choices={};visited=0
    @lru_cache(None)
    def opt(C,R,t,k):
        nonlocal visited;visited+=1
        if visited>MAX_STATES:raise SearchLimit()
        if common(C):return 0
        if any(not actions[w] for w in C):return None
        best=None
        for q in R:
            out,ready,dur=measurements[q];end=max(t,ready)+dur
            if end>deadline or any(w not in out for w in C):continue
            G=groups(C,q)
            if len(G)==1:continue # waiting is permitted; static passive read cannot help.
            rest=tuple(x for x in R if x!=q);depth=[]
            for g in G:
                v=opt(g,rest,end,k)
                if v is None:break
                depth.append(v)
            if len(depth)==len(G):
                if k:
                    failed=opt(C,rest,end,k-1)
                    if failed is None:continue
                    depth.append(failed)
                cost=1+max(depth)
                if best is None or cost<best:best=cost;choices[C,R,t,k]=(q,end)
                if best==1:break
        return best
    def build(C,R,t,k):
        a=sorted(common(C))
        if a:return {'action':a[0],'common_actions':a,'compatible_models':list(C),'decision_time':t}
        q,end=choices[C,R,t,k];rest=tuple(x for x in R if x!=q)
        branches=[{'outcome':measurements[q][0][g[0]],'next':build(g,rest,end,k)} for g in groups(C,q)]
        if k:branches.append({'erased':True,'next':build(C,rest,end,k-1)})
        return {'measurement':q,'compatible_models':list(C),'start_time':end-measurements[q][2],'available_at':end,'branches':branches}
    C=tuple(sorted(actions));R=tuple(sorted(measurements))
    try:v=opt(C,R,start,budget)
    except SearchLimit:return result|{'status':'SEARCH_LIMIT','reason':'STATE_LIMIT','states_examined':visited-1}
    if v is None:return result|{'status':'IMPOSSIBLE_IN_DECLARED_CLASS','root_conflict_core':core(C),'states_examined':visited,'core_scope':'Inclusion-minimal root action conflict only; impossibility follows from exhaustive bounded recurrence, not from the core alone.'}
    return result|{'status':'COMMON_ACTION_IDENTIFIED' if v==0 else 'MINIMUM_FOUND','minimum_worst_count':v,'tree':build(C,R,start,budget),'states_examined':visited}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True,type=Path);a=p.parse_args()
    try:need(a.input.stat().st_size<=8_000_000,'Input too large');print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique_object)),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:print(json.dumps({'status':'INPUT_ERROR','message':str(e)}),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
