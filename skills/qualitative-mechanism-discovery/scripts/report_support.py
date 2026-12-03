#!/usr/bin/env python3
"""Compress within-world report alternatives without merging shared semantic worlds."""
import argparse
import itertools
import json
from pathlib import Path
from trace_contrast import unique_object, distinct_strings, nonblank, require


def analyze(model):
    require(isinstance(model,dict) and {'probes','future_probes','worlds','joint_product_contract'}<=set(model)<= {'probes','future_probes','worlds','joint_product_contract','observations'},'invalid fields')
    probes=model['probes'];future=model['future_probes'];worlds=model['worlds'];contract=model['joint_product_contract']
    require(distinct_strings(probes) and 0<len(probes)<=32,'invalid probes')
    require(distinct_strings(future) and set(future)<=set(probes) and len(future)<=12,'invalid future probes')
    require(type(contract) is bool,'joint product contract required')
    require(isinstance(worlds,list) and 0<len(worlds)<=128,'bounded nonempty worlds required')
    ids=set();active=[]
    for w in worlds:
        require(isinstance(w,dict) and set(w)=={'id','target','supports'} and nonblank(w['id']) and nonblank(w['target']) and w['id'] not in ids,'invalid world')
        ids.add(w['id']);s=w['supports'];require(isinstance(s,dict) and set(s)==set(probes),'complete supports required')
        require(all(distinct_strings(v) and 0<len(v)<=32 for v in s.values()),'invalid token supports')
        active.append({'id':w['id'],'target':w['target'],'supports':{p:set(v) for p,v in s.items()}})
    observations=model.get('observations',[]);require(isinstance(observations,list) and len(observations)<=128,'invalid observations')
    observed=set()
    for o in observations:
        require(isinstance(o,dict) and o.get('probe') in probes and o.get('status') in ('verified','ambiguous','unobserved'),'invalid observation')
        p=o['probe'];st=o['status']
        if st=='unobserved':require(set(o)=={'probe','status'},'unobserved cannot restrict');continue
        allowed=o.get('allowed');require(set(o)=={'probe','status','allowed'} and distinct_strings(allowed) and allowed and (st!='verified' or len(allowed)==1),'invalid observed support')
        observed.add(p)
        for w in active:w['supports'][p]&=set(allowed)
    active=[w for w in active if all(w['supports'][p] for p in probes)]
    targets=sorted({w['target'] for w in active});out={'compatible_worlds':[w['id'] for w in active],'targets':targets,'scope':'Declared joint worlds and within-world Cartesian supports only; no participant coding, causal finding or actual acquisition.'}
    if not active:return dict(out,status='INCONSISTENT_OBSERVATIONS')
    # A marginally compatible world is not necessarily jointly attainable.
    if not contract:return dict(out,status='HOLD_JOINT_CONTRACT',scope='Marginal filtering only; joint attainability not established.')
    require(not observed.intersection(future),'future probes must denote new, not already constrained observations')
    if len(targets)==1:return dict(out,status='TARGET_IDENTIFIED',minimum_size=0,selected=[])
    future=sorted(future);pairs=[(a,b) for a,b in itertools.combinations(active,2) if a['target']!=b['target']]
    masks={p:0 for p in future}
    for i,(a,b) in enumerate(pairs):
        separated=[p for p in future if not a['supports'][p]&b['supports'][p]]
        if not separated:
            return dict(out,status='NO_SEPARATOR_IN_MENU',collision={'left':a['id'],'right':b['id'],'transcript':{p:sorted(a['supports'][p]&b['supports'][p])[0] for p in future}})
        for p in separated:masks[p]|=1<<i
    full=(1<<len(pairs))-1
    for k in range(1,len(future)+1):
        for subset in itertools.combinations(future,k):
            covered=0
            for p in subset:covered|=masks[p]
            if covered==full:
                return dict(out,status='MINIMUM_SEPARATOR_IN_MODEL',minimum_size=k,selected=list(subset),cross_target_pairs=len(pairs),pair_witnesses=[{'left':a['id'],'right':b['id'],'disjoint_probe':next(p for p in subset if not a['supports'][p]&b['supports'][p])} for a,b in pairs])
    raise AssertionError('covered menu must have a separator')


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('input',type=Path);a=ap.parse_args()
    try:
        require(a.input.stat().st_size<=2000000,'input too large');print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique_object)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
