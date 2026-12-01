#!/usr/bin/env python3
"""Exact finite weighted terminal feature invariance and sign-aware extrema."""
import json,sys
from fractions import Fraction as F
from theory_explore import check, fields, name, listof, unique, dot, strings, Basis, unique_json
from policy_moments import prob, vector, pull


def parse(d):
    fields(d,'initial features terminal stages queries')
    features=unique([name(v) for v in listof(d['features'],1,12)])
    n=len(features);terminal=[vector(v,n) for v in listof(d['terminal'],1,20)]
    stages=listof(d['stages'],0,8);widths=[len(listof(s,1,20)) for s in stages]+[len(terminal)]
    initial=prob(d['initial'],widths[0]);kernels=[]
    for t,stage in enumerate(stages):
        rows=[]
        for menu in stage:
            check(type(menu) is dict and 1<=len(menu)<=8,'invalid action menu')
            row={}
            for a,z in sorted(menu.items()):
                fields(z,'p m');p=prob(z['p'],widths[t+1]);m=vector(z['m'],widths[t+1]);row[name(a)]=[x*y for x,y in zip(p,m)]
            rows.append(row)
        kernels.append(rows)
    check(type(d['queries']) is dict and len(d['queries'])<=24,'invalid queries')
    return initial,features,terminal,kernels,{name(k):vector(v,n) for k,v in sorted(d['queries'].items())}


def extrema(initial,terminal,kernels,w,upper):
    v=[{'+':dot(f,w),'-':-dot(f,w)} for f in terminal];pol=[]
    for stage in reversed(kernels):
        nxt=[];choices=[]
        for menu in stage:
            val={};choice={}
            for sign in ('+','-'):
                scores={a:sum(abs(k)*v[j][sign if k>0 else ('-' if sign=='+' else '+')] for j,k in enumerate(row) if k) for a,row in menu.items()}
                a=(max if upper else min)(scores,key=scores.get);val[sign]=scores[a];choice[sign]=a
            nxt.append(val);choices.append(choice)
        v=nxt;pol.append(choices)
    return sum(p*x['+'] for p,x in zip(initial,v)),list(reversed(pol))


def analyze(d):
    initial,features,terminal,kernels,queries=parse(d);n=len(features)
    reachable=[{i for i,p in enumerate(initial) if p}]
    for stage in kernels:reachable.append({j for s in reachable[-1] for row in stage[s].values() for j,k in enumerate(row) if k})
    B=terminal;basis=Basis(n);constraints=[];refs=[]
    for t in reversed(range(len(kernels))):
        nxt=[];reference=[]
        for s,menu in enumerate(kernels[t]):
            ref=next(iter(menu));b=pull(menu[ref],B);reference.append(ref);nxt.append(b)
            if s not in reachable[t]:continue
            for a,row in menu.items():
                if a==ref:continue
                diff=[x-y for x,y in zip(pull(row,B),b)];basis.add(diff)
                constraints.append({'time':t,'state':s,'action':a,'reference':ref,'row':strings(diff)})
        B=nxt;refs.append(reference)
    nominal=pull(initial,B);null=basis.null();results={}
    check(all(dot(r,w)==0 for r in basis.raw for w in null),'internal nullspace failure')
    for key,w in queries.items():
        fixed=all(dot(r,w)==0 for r in basis.raw);lo,lp=extrema(initial,terminal,kernels,w,False);hi,hp=extrema(initial,terminal,kernels,w,True)
        check(fixed==(lo==hi),'invariance and range disagree')
        results[key]={'status':'POLICY_INVARIANT' if fixed else 'POLICY_SENSITIVE','range':strings([lo,hi]),'reference_mean':str(dot(nominal,w)),'minimum_policy':lp,'maximum_policy':hp}
    return {'status':'EXACT_DECLARED_WEIGHTED_KERNELS','scope':'finite fully observed histories, independent stage/state menus, finite exact real weights; not physical or empirical evidence','features':features,'reachable':[sorted(s) for s in reachable],'reference_policy':list(reversed(refs)),'constraints':constraints,'reference_mean':strings(nominal),'invariant_rank':len(null),'invariant_basis':[strings(w) for w in null],'queries':results}


def main():
    try:
        with open(sys.argv[1],'rb') as f:raw=f.read(1048577)
        check(len(raw)<=1048576,'input too large')
        print(json.dumps(analyze(json.loads(raw,object_pairs_hook=unique_json)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,IndexError,OverflowError,RecursionError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
