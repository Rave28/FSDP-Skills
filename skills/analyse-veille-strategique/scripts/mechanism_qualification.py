"""Exact joint qualification of an explicitly supplied finite technical model.

Evaluate linear/quadratic expressions on the SAME candidate worlds, preserving
shared measurement/calibration variables. This is not continuous interval
optimization, sensor calibration, root-cause identification or field safety.
"""
from math import prod
from decision_math import rational

def _id(x):return isinstance(x,str) and bool(x.strip())

def qualify_worlds(m):
    if not isinstance(m,dict) or set(m)!={'variables','worlds','constraints','target'}:raise ValueError('explicit variables, finite worlds, constraints and target required')
    v=m['variables'];worlds=m['worlds'];constraints=m['constraints']
    if not isinstance(v,list) or not 1<=len(v)<=64 or not all(_id(x) for x in v) or len(v)!=len(set(v)):raise ValueError('distinct variables required')
    if not isinstance(worlds,list) or not 1<=len(worlds)<=4096 or not isinstance(constraints,list) or len(constraints)>128:raise ValueError('bounded nonempty finite world set and constraints required')
    def expr(ts):
        if not isinstance(ts,list) or not ts or len(ts)>128:raise ValueError('explicit nonempty bounded expression required')
        out=[]
        for t in ts:
            if not isinstance(t,dict) or set(t)!={'coefficient','factors'} or not isinstance(t['factors'],list) or len(t['factors'])>2 or any(not _id(k) or k not in v for k in t['factors']):raise ValueError('terms must have exact coefficient and 0..2 declared factors')
            out.append((rational(t['coefficient']),t['factors']))
        return out
    def evaluate(terms,values):return sum(c*prod(values[k] for k in ks) for c,ks in terms)
    target=expr(m['target']);parsed=[];seen=set()
    for c in constraints:
        if not isinstance(c,dict) or set(c)!={'id','terms','lower','upper'} or not _id(c['id']) or c['id'] in seen:raise ValueError('invalid or duplicate constraint')
        seen.add(c['id']);lo=rational(c['lower']);hi=rational(c['upper'])
        if lo>hi:raise ValueError('empty declared constraint interval')
        parsed.append((c['id'],expr(c['terms']),lo,hi))
    support={k:[] for k,_,_,_ in parsed};accepted=[];rejected={};seen=set()
    for w in worlds:
        if not isinstance(w,dict) or set(w)!={'id','values'} or not _id(w['id']) or w['id'] in seen or not isinstance(w['values'],dict) or set(w['values'])!=set(v):raise ValueError('complete exact named world required')
        seen.add(w['id']);values={k:rational(x) for k,x in w['values'].items()};fail=[]
        for k,ts,lo,hi in parsed:
            x=evaluate(ts,values)
            if lo<=x<=hi:support[k].append(w['id'])
            else:fail.append({'constraint':k,'value':str(x),'lower':str(lo),'upper':str(hi)})
        if fail:rejected[w['id']]=fail
        else:accepted.append((evaluate(target,values),w['id']))
    low=min(accepted) if accepted else None;high=max(accepted) if accepted else None
    return {'status':'COMPATIBLE_DECLARED_WORLDS' if accepted else 'INCONSISTENT_DECLARED_WORLDS',
            'compatible_worlds':[w for _,w in accepted],'rejected':rejected,'constraint_support':support,
            'all_constraints_individually_supported':all(support.values()),
            'target_range':[str(low[0]),str(high[0])] if accepted else None,
            'target_identified':low[0]==high[0] if accepted else None,
            'target_witnesses':[low[1],high[1]] if accepted else None,
            'scope':'exact on supplied finite candidate worlds only; empty support is not evidence of a physical fault, and consistency is not calibration'}
