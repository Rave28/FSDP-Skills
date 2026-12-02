#!/usr/bin/env python3
"""Exact bounded binary additive-capacity repair with replayable cut witnesses."""
import argparse
from collections import deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import sys


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def integer(v, low=0):
    return type(v) is int and low <= v <= 10**12


def identifier(v):
    return type(v) is str and 0 < len(v) <= 128


def distinct_ids(xs):
    return type(xs) is list and all(identifier(x) for x in xs) and len(xs)==len(set(xs))


def validate(p):
    required={'nodes','source','sink','demand','edges','actions'}
    optional={'forbidden_pairs','requires'}
    require(type(p) is dict and required<=set(p)<=required|optional,'model keys')
    nodes=p['nodes']; s=p['source']; t=p['sink']
    require(distinct_ids(nodes) and 2<=len(nodes)<=64,'nodes')
    require(identifier(s) and identifier(t) and s in nodes and t in nodes and s!=t,'terminals')
    require(integer(p['demand']),'demand')
    edges=p['edges']; acts=p['actions']
    require(type(edges) is list and len(edges)<=256,'edges limit')
    require(type(acts) is list and len(acts)<=16,'actions limit')
    ids=set(); aids=set()
    for e in edges:
        require(type(e) is dict and set(e)=={'id','u','v','capacity'},'edge fields')
        require(identifier(e['id']) and e['id'] not in ids,'edge id')
        ids.add(e['id'])
        require(identifier(e['u']) and identifier(e['v']) and e['u'] in nodes and e['v'] in nodes and e['u']!=e['v'],'edge endpoints')
        require(integer(e['capacity']),'edge capacity')
    for a in acts:
        require(type(a) is dict and set(a)=={'id','weight','increments'},'action fields')
        require(identifier(a['id']) and a['id'] not in aids,'action id')
        aids.add(a['id'])
        require(integer(a['weight'],1),'positive edit weight')
        inc=a['increments']; require(type(inc) is dict and set(inc)<=ids and all(integer(x) for x in inc.values()),'increments')
    for key in optional:
        rows=p.get(key,[]); require(type(rows) is list and len(rows)<=256,key)
        for pair in rows:
            require(distinct_ids(pair) and len(pair)==2 and set(pair)<=aids,key+' pair')
    return p


def fingerprint(p):
    return sha256(json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()


def plans(p):
    """All permitted subsets, sorted by declared integer penalty, then index mask."""
    n=len(p['actions']); ids=[a['id'] for a in p['actions']]; pos={a:i for i,a in enumerate(ids)}
    f=[(1<<pos[a],1<<pos[b]) for a,b in p.get('forbidden_pairs',[])]
    req=[(1<<pos[a],1<<pos[b]) for a,b in p.get('requires',[])]
    costs=[a['weight'] for a in p['actions']]
    result=[]
    for mask in range(1<<n):
        if any(mask&a and mask&b for a,b in f) or any(mask&a and not mask&b for a,b in req): continue
        sel=tuple(i for i in range(n) if mask>>i&1)
        result.append((sum(costs[i] for i in sel),mask,sel))
    result.sort()
    return result


def capacities(p,sel):
    cap={e['id']:e['capacity'] for e in p['edges']}
    for i in sel:
        for e,v in p['actions'][i]['increments'].items(): cap[e]+=v
    return cap


def flow_and_cut(p,cap):
    """Edmonds-Karp, separate residual entries for parallel/antiparallel arcs.
    Stops at demand when feasible; otherwise returns reachable min-cut side.
    """
    nodes=p['nodes']; ix={v:i for i,v in enumerate(nodes)}; s=ix[p['source']]; t=ix[p['sink']]
    g=[[] for _ in nodes]; refs={}
    for e in p['edges']:
        u,v=ix[e['u']],ix[e['v']]; i,j=len(g[u]),len(g[v]); refs[e['id']]=(u,i)
        g[u].append([v,j,cap[e['id']]])
        g[v].append([u,i,0])
    value=0; demand=p['demand']; prev=None
    while value<demand:
        prev={s:None}; q=deque([s])
        while q and t not in prev:
            u=q.popleft()
            for i,(v,rev,c) in enumerate(g[u]):
                if c>0 and v not in prev:
                    prev[v]=(u,i); q.append(v)
                    if v==t:break
        if t not in prev:break
        delta=demand-value; v=t
        while v!=s:
            u,i=prev[v]; delta=min(delta,g[u][i][2]);v=u
        v=t
        while v!=s:
            u,i=prev[v]; _,j,c=g[u][i];g[u][i][2]-=delta;g[v][j][2]+=delta;v=u
        value+=delta
    flow={e:cap[e]-g[u][i][2] for e,(u,i) in refs.items()}
    cut=None if value==demand else [v for i,v in enumerate(nodes) if i in prev]
    return value,flow,cut


def cut_coefficients(p,side):
    require(distinct_ids(side) and set(side)<=set(p['nodes']) and p['source'] in side and p['sink'] not in side,'invalid cut side')
    S=set(side); cross=[e for e in p['edges'] if e['u'] in S and e['v'] not in S]
    base=sum(e['capacity'] for e in cross)
    gains=[sum(a['increments'].get(e['id'],0) for e in cross) for a in p['actions']]
    return base,gains


def cover_row(p,side,excluded):
    """Residual knapsack-cover row, valid for every binary feasible repair."""
    validate(p); base,gains=cut_coefficients(p,side)
    ids=[a['id'] for a in p['actions']]
    require(distinct_ids(excluded) and set(excluded)<=set(ids),'invalid excluded action set')
    r=p['demand']-base-sum(g for a,g in zip(ids,gains) if a in excluded)
    require(r>0,'nonpositive residual deficit')
    return {'coefficients':[0 if a in excluded else min(g,r) for a,g in zip(ids,gains)],'rhs':r}


def dual_bound(p,terms):
    """Validate nonnegative rational multipliers of valid cover rows.
    No upper-bound or compatibility duals: lower bound only, may be weak.
    """
    validate(p); require(type(terms) is list and len(terms)<=4096,'dual terms')
    total=Fraction(0); lhs=[Fraction(0) for _ in p['actions']]
    for term in terms:
        require(type(term) is dict and set(term)=={'side','excluded','multiplier'},'term fields')
        x=term['multiplier']; require(type(x) is str and len(x)<=100,'rational multiplier string')
        try: w=Fraction(x)
        except (ValueError,ZeroDivisionError): raise ValueError('invalid rational multiplier') from None
        require(w>=0,'negative multiplier'); row=cover_row(p,term['side'],term['excluded']);total+=w*row['rhs']
        lhs=[a+w*b for a,b in zip(lhs,row['coefficients'])]
    require(all(a<=b['weight'] for a,b in zip(lhs,p['actions'])),'dual exceeds objective coefficients')
    return total



def block_dual_bound(p,blocks):
    """Sum separately rounded rational lower bounds on disjoint action blocks."""
    validate(p);require(type(blocks) is list and len(blocks)<=16,'blocks')
    ids=[a['id'] for a in p['actions']];seen=set();total=0
    for b in blocks:
        require(type(b) is dict and set(b)=={'actions','terms'},'block fields')
        acts=b['actions'];require(distinct_ids(acts) and acts and set(acts)<=set(ids) and not set(acts)&seen,'invalid/overlapping action blocks')
        seen.update(acts)
        terms=b['terms']; value=dual_bound(p,terms)
        for t in terms:
            if Fraction(t['multiplier'])>0:
                row=cover_row(p,t['side'],t['excluded'])
                require(all(x==0 or a in acts for a,x in zip(ids,row['coefficients'])),'row outside block')
        total+=-(-value.numerator//value.denominator)
    return total


def solve(p):
    validate(p); choices=plans(p); cuts=[]; rows=[]; calls=0; rejected=0
    result={'model_sha256':fingerprint(p),'status':'INFEASIBLE_IN_MODEL','cuts':cuts,'flow_calls':0,'permitted_plans':len(choices),'cut_rejections':0}
    for cost,mask,sel in choices:
        if any(sum(g[i] for i in sel)<d for d,g in rows):
            rejected+=1;continue
        calls+=1; value,flow,side=flow_and_cut(p,capacities(p,sel))
        if side is None:
            result.update(status='OPTIMAL_IN_MODEL',selected=[p['actions'][i]['id'] for i in sel],objective=cost,flow=flow)
            break
        base,g=cut_coefficients(p,side);d=p['demand']-base
        assert d>0 and sum(g[i] for i in sel)<d
        cuts.append(side);rows.append((d,[min(x,d) for x in g]))
    result.update(flow_calls=calls,cut_rejections=rejected)
    return result


def verify(p,ans):
    """Certificate replay without max-flow; recompute crossing arcs and all cheaper permitted plans."""
    try:
        validate(p)
        require(type(ans) is dict and ans.get('model_sha256')==fingerprint(p),'model mismatch')
        status=ans['status'];require(status in ('OPTIMAL_IN_MODEL','INFEASIBLE_IN_MODEL'),'status')
        cuts=ans['cuts'];require(type(cuts) is list and len(cuts)<=65536,'cuts')
        rows=[]
        for side in cuts:
            base,g=cut_coefficients(p,side);d=p['demand']-base;require(d>0,'nondeficient cut')
            rows.append((d,[min(x,d) for x in g]))
        ids=[a['id'] for a in p['actions']]; choices=plans(p); optimum=None
        if status=='OPTIMAL_IN_MODEL':
            selected=ans['selected'];require(distinct_ids(selected) and set(selected)<=set(ids),'selected ids')
            sel=tuple(i for i,a in enumerate(ids) if a in selected)
            optimum=ans['objective'];require(type(optimum) is int and optimum>=0,'objective')
            require(any(cost==optimum and inds==sel for cost,_,inds in choices),'not a permitted plan/objective')
            cap=capacities(p,sel);flow=ans['flow'];require(type(flow) is dict and set(flow)==set(cap),'flow ids')
            balance={v:0 for v in p['nodes']}
            for e in p['edges']:
                f=flow[e['id']]; require(type(f) is int and 0<=f<=cap[e['id']],'flow bound')
                balance[e['u']]-=f;balance[e['v']]+=f
            require(all(b==(-p['demand'] if v==p['source'] else p['demand'] if v==p['sink'] else 0) for v,b in balance.items()),'flow conservation')
        else:
            require(not any(k in ans for k in ('selected','objective','flow')),'inconsistent infeasible witness')
        for cost,_,sel in choices:
            if optimum is not None and cost>=optimum:break
            require(any(sum(g[i] for i in sel)<d for d,g in rows),'unexcluded permitted plan')
        return True
    except (ValueError,KeyError,TypeError,OverflowError):return False


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('model');group=parser.add_mutually_exclusive_group();group.add_argument('--verify');group.add_argument('--dual');group.add_argument('--block-dual');args=parser.parse_args()
    def read(path):
        with open(path,encoding='utf-8') as f:return json.load(f,object_pairs_hook=unique_pairs)
    try:
        p=read(args.model)
        if args.verify:
            ok=verify(p,read(args.verify)); print(json.dumps({'certificate_valid':ok}));return 0 if ok else 2
        if args.block_dual:
            print(json.dumps({'integer_lower_bound':block_dual_bound(p,read(args.block_dual))}));return 0
        if args.dual:
            b=dual_bound(p,read(args.dual));print(json.dumps({'lower_bound':str(b),'integer_lower_bound':-(-b.numerator//b.denominator)}));return 0
        print(json.dumps(solve(p),indent=2));return 0
    except (ValueError,OSError,TypeError,KeyError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
