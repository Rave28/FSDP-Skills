#!/usr/bin/env python3
"""Exact shared intact-layer order for finite scenarios of the admitted slab model.

Retain joint moment labels and multiplicity, not separate marginal extrema.
Only exact declared mean-delay targets; no full-transient or fabricated claim.
"""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import json
import sys

from inverse_design import fields, ident, listed, nonnegative, require
from thermal_order import parse as parse_layers, moment, pairs, invalid_constant, MAX_BYTES

MAX_LAYERS = 8
MAX_SCENARIOS = 4
SCOPE = ('Unit-area 1-D linear conduction, ideal contacts, prescribed left temperature, '
         'grounded right temperature; exact DC-normalized transmitted heat-flux first '
         'moment; same intact layers and order in all explicitly supplied scenarios.')


def parse(d):
    fields(d, ('scenarios',), ('first','last','forbidden_neighbors'))
    scenarios = []
    ids = thickness = None
    seen = set()
    for s in listed(d['scenarios'],1,MAX_SCENARIOS,'expected 1..4 scenarios'):
        fields(s,('id','layers'),('delay_min','delay_max'))
        cid = ident(s['id'])
        require(cid not in seen, 'duplicate scenario id'); seen.add(cid)
        listed(s['layers'],1,MAX_LAYERS,'expected 1..8 intact layers per scenario')
        p = sorted(parse_layers({'layers':s['layers']}), key=lambda a:a[0])
        these_ids = [a[0] for a in p]
        these_h = [a[1] for a in p]
        if ids is None: ids,thickness = these_ids,these_h
        require(these_ids==ids and these_h==thickness,
                'scenarios must share exactly the same layer identities and thicknesses')
        lo = nonnegative(s['delay_min']) if 'delay_min' in s else None
        hi = nonnegative(s['delay_max']) if 'delay_max' in s else None
        require(lo is not None or hi is not None, 'each scenario needs a delay bound')
        require(lo is None or hi is None or lo<=hi, 'reversed delay band')
        scenarios.append((cid,p,lo,hi))
    def face(k):
        if k not in d:return None
        x = ident(d[k]); require(x in ids, 'unknown face layer');return ids.index(x)
    first,last = face('first'),face('last')
    forbidden = set()
    for pair in listed(d.get('forbidden_neighbors',[]),0,len(ids)*(len(ids)-1)//2,'invalid number of forbidden neighbors'):
        a,b = listed(pair,2,2,'expected a pair of distinct layer IDs')
        a,b = ident(a),ident(b)
        require(a!=b and a in ids and b in ids,'unknown or repeated neighbor layer')
        key = frozenset((ids.index(a),ids.index(b)))
        require(key not in forbidden,'duplicate unordered neighbor restriction')
        forbidden.add(key)
    return ids,scenarios,first,last,forbidden


def cost_table(parts):
    """Integer-scaled exact prefix contributions from the admitted quadratic kernel."""
    n=len(parts); lengths=[h/k for _,h,k,c in parts]; weights=[k*c for _,h,k,c in parts]
    D=lcm(*(x.denominator for x in lengths));E=lcm(*(x.denominator for x in weights))
    L=[int(x*D) for x in lengths];W=[int(x*E) for x in weights]
    N=sum(L);den=6*N*D*D*E
    sums=[0]*(1<<n);primitive=[0]*(1<<n)
    for mask in range(1,1<<n):
        bit=mask&-mask;sums[mask]=sums[mask^bit]+L[bit.bit_length()-1]
        x=sums[mask];primitive[mask]=3*N*x*x-2*x*x*x
    return den,{(mask,i):W[i]*(primitive[mask|(1<<i)]-primitive[mask])
                for mask in range(1<<n) for i in range(n) if not mask&(1<<i)}


def insert(labels,vector,count,order):
    """Same state + same joint vector: all future increments coincide."""
    if vector in labels:
        old,previous=labels[vector];labels[vector]=(old+count,min(order,previous))
    else:labels[vector]=(count,order)


def solve(d):
    ids,scenarios,first,last,forbidden=parse(d)
    n=len(ids); k=len(scenarios); tables=[cost_table(p) for _,p,_,_ in scenarios]
    zero=(0,)*k
    frontier={(0,-1):{zero:(1,())}}
    states=1;labels_seen=1;transitions=0
    for depth in range(n):
        new={}
        for (mask,previous),labels in frontier.items():
            for i in range(n):
                if mask&(1<<i):continue
                if depth==0 and first is not None and i!=first:continue
                if last is not None and (i==last)!=(depth==n-1):continue
                if previous>=0 and frozenset((previous,i)) in forbidden:continue
                m=mask|(1<<i)
                # Last identity is needed only when adjacency affects continuation.
                key=(m,i if forbidden else -1)
                dest=new.setdefault(key,{})
                inc=tuple(cost[(mask,i)] for _,cost in tables)
                for vector,(count,order) in labels.items():
                    insert(dest,tuple(v+w for v,w in zip(vector,inc)),count,order+(i,))
                    transitions+=1
        frontier=new;states+=len(frontier);labels_seen+=sum(map(len,frontier.values()))
    terminal={}
    for labels in frontier.values():
        for v,(count,order) in labels.items():insert(terminal,v,count,order)
    result={'scope':SCOPE,'full_response_order_established':False,'physical_realization_verified':False,
            'admissible_orders':sum(c for c,_ in terminal.values()),'distinct_delay_vectors':len(terminal),
            'feasible_orders':0,'best':None,'scenario_diagnostics':[],
            'computation':{'states':states,'labels_seen':labels_seen,'label_transitions':transitions}}
    if not terminal:
        return dict(result,status='NO_ADMISSIBLE_LAYER_ORDER')
    best=None
    diagnostics=[None]*k
    for v,(count,order) in terminal.items():
        delays=tuple(F(x,den) for x,(den,_) in zip(v,tables))
        constraints=[];margins=[]
        for j,(cid,parts,lo,hi) in enumerate(scenarios):
            value=delays[j]; terms=[]
            if lo is not None:terms.append((value-lo,'lower'))
            if hi is not None:terms.append((hi-value,'upper'))
            slack=min(x for x,_ in terms);margins.append(slack)
            constraints.extend((x,cid,side) for x,side in terms)
            diag=diagnostics[j]
            if diag is None:
                diag={'id':cid,'delay_minimum':value,'delay_maximum':value,'best_margin':slack,
                      'witness':order,'feasible_orders':0};diagnostics[j]=diag
            diag['delay_minimum']=min(diag['delay_minimum'],value)
            diag['delay_maximum']=max(diag['delay_maximum'],value)
            if slack>diag['best_margin'] or slack==diag['best_margin'] and order<diag['witness']:
                diag['best_margin']=slack;diag['witness']=order
            if slack>=0:diag['feasible_orders']+=count
        score=min(margins)
        if score>=0:result['feasible_orders']+=count
        if best is None or score>best[0] or score==best[0] and order<best[1]:
            best=(score,order,delays,[(cid,side) for x,cid,side in constraints if x==score])
    score,order,delays,binding=best
    if tuple(moment([parts[i] for i in order]) for _,parts,_,_ in scenarios)!=delays:
        raise ArithmeticError('exact witness reconstruction mismatch')
    if (score>=0)!=(result['feasible_orders']>0):raise ArithmeticError('feasibility count mismatch')
    result['best']={'order':[ids[i] for i in order],'delays':{s[0]:str(v) for s,v in zip(scenarios,delays)},
                    'worst_margin':str(score),'binding':[{'scenario':cid,'side':side} for cid,side in binding]}
    for diag in diagnostics:
        j=len(result['scenario_diagnostics']);_,parts,lo,hi=scenarios[j]
        check=moment([parts[i] for i in diag['witness']]);terms=[]
        if lo is not None:terms.append(check-lo)
        if hi is not None:terms.append(hi-check)
        if min(terms)!=diag['best_margin']:raise ArithmeticError('individual witness reconstruction mismatch')
        diag['witness']=[ids[i] for i in diag['witness']]
        for key in ('delay_minimum','delay_maximum','best_margin'):diag[key]=str(diag[key])
        result['scenario_diagnostics'].append(diag)
    return dict(result,status='FEASIBLE_COMMON_ORDER' if score>=0 else 'NO_COMMON_ORDER_IN_MODEL')


def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    try:
        if len(argv)!=1:raise ValueError('usage: joint_thermal_order.py INPUT.json')
        with Path(argv[0]).open('rb') as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError('input exceeds 128 KiB')
        d=json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid_constant)
        print(json.dumps(solve(d),indent=2,ensure_ascii=False));return 0
    except (ValueError,OSError,UnicodeError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)}),file=sys.stderr);return 2
    except ArithmeticError as e:
        print(json.dumps({'status':'INTERNAL_CHECK_FAILED','error':str(e)}),file=sys.stderr);return 3


if __name__=='__main__':raise SystemExit(main())
