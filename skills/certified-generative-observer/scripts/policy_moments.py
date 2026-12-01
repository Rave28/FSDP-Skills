#!/usr/bin/env python3
"""Exact policy-invariant terminal moment subspace for declared finite layered kernels."""
import json, sys
from fractions import Fraction as F
from theory_explore import check, fields, rat, name, listof, unique, dot, strings, Basis, unique_json


def vector(x,n):
    check(type(x) is list and len(x)==n,'wrong vector width')
    return [rat(v) for v in x]


def prob(x,n):
    q=vector(x,n)
    check(all(v>=0 for v in q) and sum(q)==1,'not a probability row')
    return q


def pull(row,features):
    return [dot(row,c) for c in zip(*features)]


def model(d):
    fields(d,'initial features terminal stages queries')
    features=unique([name(v) for v in listof(d['features'],1,12)])
    m=len(features)
    terminal=[vector(v,m) for v in listof(d['terminal'],1,20)]
    stages=listof(d['stages'],0,8)
    widths=[len(listof(s,1,20)) for s in stages]+[len(terminal)]
    initial=prob(d['initial'],widths[0]); parsed=[]
    for t,s in enumerate(stages):
        rows=[]
        for a in s:
            check(type(a) is dict and 1<=len(a)<=8,'missing or excessive action menu')
            rows.append({name(k):prob(v,widths[t+1]) for k,v in sorted(a.items())})
        parsed.append(rows)
    check(type(d['queries']) is dict and len(d['queries'])<=24,'invalid queries')
    queries={name(k):vector(v,m) for k,v in sorted(d['queries'].items())}
    return initial,features,terminal,parsed,queries


def extremes(initial,terminal,stages,w):
    def solve(upper):
        values=[dot(v,w) for v in terminal]; choices=[]
        for stage in reversed(stages):
            current=[]; policy=[]
            for actions in stage:
                scores={a:dot(row,values) for a,row in actions.items()}
                a=(max if upper else min)(scores,key=scores.get)
                current.append(scores[a]);policy.append(a)
            values=current;choices.append(policy)
        return dot(initial,values),list(reversed(choices))
    lo,lpol=solve(False);hi,hpol=solve(True)
    return lo,hi,lpol,hpol


def analyze(d):
    initial,features,terminal,stages,queries=model(d); m=len(features)
    reachable=[{i for i,p in enumerate(initial) if p>0}]
    for t,stage in enumerate(stages):
        reachable.append({j for s in reachable[-1] for row in stage[s].values() for j,p in enumerate(row) if p>0})
    basis=Basis(m); constraints=[]; reference=[]; pulls=[terminal]
    values=terminal
    for t in reversed(range(len(stages))):
        next_values=[]; refs=[]
        for s,actions in enumerate(stages[t]):
            ref=next(iter(actions)); b=pull(actions[ref],values)
            next_values.append(b);refs.append(ref)
            if s not in reachable[t]:continue
            for a,row in actions.items():
                if a==ref:continue
                c=[x-y for x,y in zip(pull(row,values),b)]
                basis.add(c)
                constraints.append({'time':t,'state':s,'action':a,'reference':ref,'row':strings(c)})
        reference.append(refs);values=next_values;pulls.append(values)
    invariant=basis.null()
    for w in invariant:check(all(dot(r,w)==0 for r in basis.raw),'internal nullspace failure')
    nominal=pull(initial,values)
    results={}
    for q,w in queries.items():
        fixed=all(dot(r,w)==0 for r in basis.raw)
        lo,hi,lpol,hpol=extremes(initial,terminal,stages,w)
        check(fixed==(lo==hi),'internal range disagreement')
        results[q]={'status':'POLICY_INVARIANT' if fixed else 'POLICY_SENSITIVE',
                    'range':strings([lo,hi]),'reference_mean':str(dot(nominal,w)),
                    'witness':None if fixed else {'minimum_policy':lpol,'maximum_policy':hpol,'difference':str(hi-lo)}}
    return {'status':'EXACT_DECLARED_KERNELS','scope':'finite fully observed layered kernels, all nonanticipating history-dependent policies from supplied initial law; exact expected terminal feature combinations only',
            'features':features,'reachable':[sorted(s) for s in reachable],
            'difference_rank':len(basis.raw),'invariant_rank':len(invariant),'invariant_basis':[strings(w) for w in invariant],
            'invariant_means':strings([dot(nominal,w) for w in invariant]),'reference_mean':strings(nominal),
            'reference_policy':list(reversed(reference)),'reference_pullbacks':[[strings(v) for v in p] for p in reversed(pulls)],
            'constraints':constraints,'queries':results,
            'boundary':'coefficient-space rank includes feature dependencies and constants; not a measure of independent theorems, physical or policy authority'}


def main():
    try:
        with open(sys.argv[1],'rb') as f: raw=f.read(1048577)
        check(len(raw)<=1048576,'input too large')
        print(json.dumps(analyze(json.loads(raw,object_pairs_hook=unique_json)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,IndexError,OverflowError,RecursionError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
