#!/usr/bin/env python3
"""Check a supplied state map modulo explicitly hidden events and silent stutter.
Also compare the same abstract intent on the abstract and projected concrete traces.
Only finite models from temporal_bridge's contract. Not a general refinement prover.
"""
import json,sys
from temporal_bridge import parse,obj,names,analyze,SearchLimit,reject_duplicate

def check(m):
    obj(m,['concrete','abstract','state_map','hidden'],'refinement input')
    c=m.get('concrete');a=m.get('abstract');cp=parse(c);ap=parse(a)
    if any(k in c for k in ['spec','intent','justice_windows']):raise ValueError('declare abstract intent only; concrete supplies its own event justice')
    if 'justice_windows' in a:raise ValueError('bounded windows must be checked on each original clock separately')
    f=m.get('state_map'); hidden=set(names(m.get('hidden',[]),'hidden'))
    if not isinstance(f,dict) or set(f)!=set(cp[0]) or any(type(v) is not str or v not in ap[0] for v in f.values()):raise ValueError('state_map must be total into abstract states')
    if hidden&{'__stop__','__deadlock__'}:raise ValueError('cannot hide terminal/deadlock semantics')
    observed=set(ap[4][1][0]);observed.update(x for _,t,r in ap[3] for x in t|r);observed.update(x for j in ap[5] for x in j)
    observed.update(x for _,_,ev in ap[2] for x in ev)
    if hidden&observed:raise ValueError('cannot hide an event named in abstract graph/contract/justice')
    if any(hidden&j for j in cp[5]):raise ValueError('concrete justice cannot refer to hidden events in this helper')
    failures=[{'kind':'initial','concrete':s,'mapped':f[s]} for s in cp[1] if f[s] not in ap[1]]
    ae=set(ap[2]); stutter=0
    for i,(u,v,ev) in enumerate(cp[2]):
        projected=ev-hidden
        if not projected and f[u]==f[v]:stutter+=1;continue
        if (f[u],f[v],projected) not in ae:failures.append({'kind':'edge','index':i,'mapped':[f[u],f[v],sorted(projected)]})
    # Preserve concrete control state and event timing; replacing hidden events by
    # silence is not merging histories or assuming the abstract scheduler.
    proj={k:v for k,v in c.items() if k not in ['spec','intent']}
    proj['edges']=[[u,v,sorted(set(ev)-hidden)] for u,v,ev in c['edges']]
    proj['intent']=a.get('intent',{})
    ra=analyze(a);rc=analyze(proj)
    transfer=[]
    for i,j in enumerate(ap[5]):
        # Failure of GF J is a suffix with no J and all concrete justice sets.
        from temporal_bridge import build,lasso,recurrent
        pp=parse(proj);roots,adj=build(pp)
        filtered={u:[(v,eid,ev) for v,eid,ev in es if not ev&j] for u,es in adj.items()}
        # Reachable prefix can include J; suffix must avoid J.
        counter=any(True for _ in recurrent(filtered,adj,pp[5],[]))
        transfer.append({'abstract_justice_index':i,'status':'NO_ADMITTED_CONCRETE_TRACE' if lasso(adj,roots,pp[5]) is None else ('VIOLATED' if counter else 'HOLDS')})
    return {'local_status':'LOCAL_STUTTER_STEP_MAP_HOLDS' if not failures else 'LOCAL_STEP_MAP_FALSE','local_failures':failures,'local_silent_stutters':stutter,'abstract_intent':ra['implementation_intent'],'projected_concrete_intent':rc['implementation_intent'],'abstract_justice_transfer':transfer,'scope':'Local step simulation modulo silence; no general trace-refinement or physical implementation claim. Check actual intent and fairness separately.'}
if __name__=='__main__':
 try:
    if len(sys.argv)!=2:raise ValueError('usage: refinement_map.py INPUT.json')
    with open(sys.argv[1],encoding='utf-8') as f: m=json.load(f,object_pairs_hook=reject_duplicate)
    print(json.dumps(check(m),indent=2))
 except SearchLimit as e: print(json.dumps({'status':'SEARCH_LIMIT','detail':str(e)}));sys.exit(2)
 except (ValueError,OSError,TypeError) as e:print(json.dumps({'status':'INVALID_INPUT','detail':str(e)}));sys.exit(1)
