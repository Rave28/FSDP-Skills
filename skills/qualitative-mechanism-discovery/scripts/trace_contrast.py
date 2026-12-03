#!/usr/bin/env python3
"""Exact, finite checks of declared qualitative mechanism scenarios, not a coder or causal estimator."""
import argparse
import itertools
import json
import sys

MAX_WORLDS = 256
MAX_FUTURE = 12


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonblank(x):
    return isinstance(x, str) and bool(x.strip())


def distinct_strings(xs):
    return isinstance(xs, list) and all(nonblank(x) for x in xs) and len(set(xs)) == len(xs)


def partition_signature(seq, anchors=None):
    """Equality pattern, preserving only explicitly anchored category identities."""
    anchors = {} if anchors is None else anchors
    require(isinstance(seq, list) and all(nonblank(x) for x in seq), 'sequence must be a list of nonblank strings')
    require(isinstance(anchors, dict) and all(nonblank(k) and nonblank(v) for k,v in anchors.items()), 'anchors must map nonblank codes to nonblank identities')
    require(len(set(anchors.values())) == len(anchors), 'anchors must be injective')
    unnamed = {}
    out = []
    for x in seq:
        if x in anchors:
            out.append(('anchor', anchors[x]))
        else:
            if x not in unnamed:
                unnamed[x] = len(unnamed)
            out.append(('unanchored', unnamed[x]))
    return tuple(out)


def analyze(model):
    require(isinstance(model, dict), 'model must be an object')
    probes = model.get('probes')
    future = model.get('future_probes', [])
    worlds = model.get('worlds')
    obs = model.get('observations', [])
    contract = model.get('common_future_contract', False)
    require(distinct_strings(probes) and probes, 'probes must be unique nonblank strings')
    require(distinct_strings(future) and set(future) <= set(probes), 'future_probes must be unique declared probe IDs')
    require(len(future) <= MAX_FUTURE, 'future probe limit exceeded; no completeness claim')
    require(isinstance(contract, bool), 'common_future_contract must be boolean')
    require(isinstance(worlds,list) and 0 < len(worlds) <= MAX_WORLDS, 'worlds must be nonempty and within limit')
    ids = []
    for w in worlds:
        require(isinstance(w,dict) and nonblank(w.get('id')) and nonblank(w.get('target')), 'world requires id and target')
        rs = w.get('responses')
        require(isinstance(rs,dict) and set(rs)==set(probes) and all(nonblank(v) for v in rs.values()), 'every world must assign one response token to every probe')
        ids.append(w['id'])
    require(len(set(ids))==len(ids), 'duplicate world ID')
    require(isinstance(obs,list), 'observations must be a list')
    constraints=[]
    for o in obs:
        require(isinstance(o,dict) and nonblank(o.get('probe')) and o['probe'] in probes, 'observation requires declared probe')
        status=o.get('status')
        require(status in ('verified','ambiguous','unobserved'), 'invalid observation status')
        if status=='unobserved':
            require('allowed' not in o, 'unobserved evidence cannot constrain outcomes')
            continue
        allowed=o.get('allowed')
        require(distinct_strings(allowed) and allowed, 'verified/ambiguous observation needs allowed tokens')
        require(status!='verified' or len(allowed)==1, 'verified observation needs exactly one token')
        constraints.append((o['probe'], set(allowed)))
    compat=[w for w in worlds if all(w['responses'][p] in a for p,a in constraints)]
    targets=sorted({w['target'] for w in compat})
    result={'scope':'declared finite deterministic worlds only; no coding, empirical or causal validation',
            'compatible_worlds':[w['id'] for w in compat], 'possible_targets':targets,
            'status': 'INCONSISTENT' if not compat else ('TARGET_IDENTIFIED' if len(targets)==1 else 'AMBIGUOUS'),
            'witnesses_by_target':{t:next(w['id'] for w in compat if w['target']==t) for t in targets}}
    if not compat:
        result['future_status']='NO_NONEMPTY_COMPATIBLE_SET'
        return result
    if len(targets)==1:
        result.update(future_status='ALREADY_IDENTIFIED',minimum_probe_count=0,minimum_sets=[[]])
        return result
    if not contract:
        result['future_status']='COMMON_JOINT_ACQUISITION_NOT_ADMITTED'
        return result

    def collision(subset):
        groups={}
        for w in compat:
            signature=tuple(w['responses'][p] for p in subset)
            old=groups.setdefault(signature,w)
            if old['target']!=w['target']:
                return {'world_a':old['id'],'world_b':w['id'],'target_a':old['target'],'target_b':w['target'],'shared_responses':dict(zip(subset,signature))}
        return None

    witness=collision(future)
    if witness:
        result.update(future_status='NO_FIXED_SEPARATING_SET_IN_OFFERED_MENU',collision=witness)
        return result
    for size in range(1,len(future)+1):
        winners=[list(s) for s in itertools.combinations(future,size) if collision(s) is None]
        if winners:
            result.update(future_status='MINIMUM_FIXED_SEPARATING_SETS',minimum_probe_count=size,minimum_sets=winners)
            return result
    raise AssertionError('full menu separates but enumeration failed')


def dispatch(model):
    if isinstance(model,dict) and model.get('mode')=='pattern':
        return {'signature':partition_signature(model.get('sequence'),model.get('anchors')),
                'scope':'equality pattern under one stable injective relabeling; no semantic validity inferred'}
    require(isinstance(model,dict) and model.get('mode','contrast')=='contrast','invalid mode')
    return analyze(model)


def unique_object(pairs):
    obj={}
    for k,v in pairs:
        require(k not in obj,'duplicate JSON key')
        obj[k]=v
    return obj


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input')
    args=ap.parse_args()
    try:
        with open(args.input,encoding='utf-8') as f:
            model=json.load(f,object_pairs_hook=unique_object)
        print(json.dumps(dispatch(model),indent=2,ensure_ascii=False))
    except (ValueError, TypeError, OSError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','message':str(exc)}),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':
    raise SystemExit(main())
