#!/usr/bin/env python3
"""Small exact-arithmetic discovery aid. Not a simulator or a proof of physical validity.
All arithmetic treats supplied integer/rational strings as exact; no floats accepted.
"""
from fractions import Fraction as Q
from math import gcd, lcm, prod
from functools import reduce
from pathlib import Path
import argparse
import json
import re
import sys


def rational(x):
    if type(x) is int or type(x) is str:
        try:
            if type(x) is int and x.bit_length()>384: raise ValueError('integer too long')
            if type(x) is str and (len(x)>128 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:/[0-9]+|\.[0-9]+)?|\.[0-9]+)',x)):
                raise ValueError('use a bounded integer, fraction or decimal string without exponent')
            return Q(x)
        except (ValueError, ZeroDivisionError, OverflowError) as e:
            raise ValueError(f'invalid exact rational: {x!r}') from e
    raise ValueError('use integer or exact rational string, not float/bool')


def arr(x,lo=0,hi=256):
    if not isinstance(x,list) or not lo<=len(x)<=hi:
        raise ValueError(f'expected list with {lo}..{hi} entries')
    return x


def fields(obj,required,optional=()):
    if not isinstance(obj,dict) or not set(required)<=set(obj) or set(obj)-set(required)-set(optional):
        raise ValueError(f'expected required fields {list(required)}, optional {list(optional)}')


def clamp(x,a,b): return max(a,min(b,x))
def s(x): return str(x) if x is not None else None


def scan(data):
    fields(data,('lipschitz','samples'))
    L=rational(data['lipschitz'])
    if L<0: raise ValueError('Lipschitz bound must be nonnegative')
    pts=[]
    for p in arr(data['samples'],2,256):
        fields(p,('x','lo','hi'))
        x,l,u=(rational(p[k]) for k in ('x','lo','hi'))
        if l>u: raise ValueError('reversed sample interval')
        pts.append((x,l,u))
    pts.sort()
    xs=[p[0] for p in pts]
    if len(xs)!=len(set(xs)): raise ValueError('duplicate sample position; intersect admitted observations first')
    scope='Conditional on one continuous real L-Lipschitz function and all supplied point intervals; no empirical bound or physical law inferred.'
    for x,l,u in pts:
        for y,a,b in pts:
            if l>b+L*abs(x-y):
                return {'status':'INCONSISTENT_DECLARED_BOUNDS','scope':scope,'witness':{'lower_x':s(x),'upper_x':s(y),'required_lower':s(l),'implied_upper':s(b+L*abs(x-y))}}
    tight=[]
    for x,_,_ in pts:
        lo=max(a-L*abs(x-y) for y,a,b in pts)
        hi=min(b+L*abs(x-y) for y,a,b in pts)
        tight.append((x,lo,hi))
    cells=[]
    for (a,la,ua),(b,lb,ub) in zip(tight,tight[1:]):
        if L:
            xl=clamp((a+b)/2+(la-lb)/(2*L),a,b)
            xu=clamp((a+b)/2+(ub-ua)/(2*L),a,b)
        else: xl=xu=a
        lo=max(la-L*(xl-a),lb-L*(b-xl))
        hi=min(ua+L*(xu-a),ub+L*(b-xu))
        guaranteed=(la==ua==0 or lb==ub==0 or (la>=0 and ub<=0) or (ua<=0 and lb>=0))
        if lo>0: cls='STRICTLY_POSITIVE'
        elif hi<0: cls='STRICTLY_NEGATIVE'
        elif guaranteed: cls='ZERO_GUARANTEED_BY_ENDPOINTS'
        else: cls='ZERO_POSSIBLE_NOT_ESTABLISHED'
        cells.append({'a':s(a),'b':s(b),'lo':s(lo),'hi':s(hi),'lower_at':s(xl),'upper_at':s(xu),'classification':cls,'zero_attainable':lo<=0<=hi,'next_midpoint':s((a+b)/2) if lo<=0<=hi else None})
    return {'status':'COMPATIBLE_WITH_DECLARED_BOUNDS','scope':scope,'lipschitz':s(L),'samples':[{'x':s(x),'lo':s(l),'hi':s(u)} for x,l,u in tight],'cells':cells,'next_midpoint_rule':'Optional subdivision of an unresolved or crossing cell; not an optimal sampling proof or a guarantee of root uniqueness.'}


def nullspace(rows,n):
    a=[list(r) for r in rows]
    piv=[]; k=0
    for j in range(n):
        t=next((i for i in range(k,len(a)) if a[i][j]),None)
        if t is None: continue
        a[k],a[t]=a[t],a[k]
        z=a[k][j]; a[k]=[x/z for x in a[k]]
        for i in range(len(a)):
            if i!=k and a[i][j]:
                z=a[i][j]; a[i]=[x-z*y for x,y in zip(a[i],a[k])]
        piv.append(j);k+=1
    result=[]
    for j in range(n):
        if j in piv: continue
        v=[Q(0)]*n; v[j]=Q(1)
        for i,p in enumerate(piv): v[p]=-a[i][j]
        den=lcm(*(x.denominator for x in v)); w=[int(x*den) for x in v]
        g=reduce(gcd,w,0);w=[x//g for x in w]
        if next(x for x in w if x)<0: w=[-x for x in w]
        result.append(w)
    return len(piv),result


def relations(data):
    fields(data,('kind','terms','train'),('holdout',))
    kind=data['kind']
    if kind not in ('invariant','relation'): raise ValueError('kind must be invariant or relation')
    terms=arr(data['terms'],1,32)
    dim=len(arr(terms[0],1,6)); tt=[]
    for t in terms:
        if len(arr(t,dim,dim))!=dim or any(type(k) is not int or k<0 or k>8 for k in t) or sum(t)>12:
            raise ValueError('invalid monomial exponents')
        if kind=='invariant' and not any(t): raise ValueError('constant invariant is trivial; omit constant term')
        tt.append(tuple(t))
    if len(set(tt))!=len(tt): raise ValueError('duplicate monomials')
    def state(z): return tuple(rational(x) for x in arr(z,dim,dim))
    def phi(z): return [prod(x**k for x,k in zip(z,t)) for t in tt]
    def encode(rec):
        if kind=='relation':
            z=state(rec);return z,phi(z)
        x,y=arr(rec,2,2);x,y=state(x),state(y)
        return (x,y),[b-a for a,b in zip(phi(x),phi(y))]
    train=[encode(z) for z in arr(data['train'],1,256)]
    hold=[encode(z) for z in arr(data.get('holdout',[]),0,256)]
    A=[r for _,r in train];B=[r for _,r in hold]
    rank,U=nullspace(A,len(tt));rank2,V=nullspace(A+B,len(tt))
    ids={z for z,_ in train}
    return {'status':'FINITE_CANDIDATE_SPACE','scope':'Exact nullspace of supplied finite monomial equations only; holdout agreement is not proof on the full domain, and fitted holdout revisions need fresh checks.', 'kind':kind,'terms':[list(t) for t in tt], 'training_count':len(A),'holdout_count':len(B),'holdout_exact_repeats_of_train':sum(z in ids for z,_ in hold),'training_rank':rank,'training_dimension':len(U),'training_basis':[[str(x) for x in v] for v in U], 'holdout_residuals':[[s(sum(x*y for x,y in zip(r,v))) for v in U] for r in B], 'combined_rank':rank2,'combined_dimension':len(V),'combined_basis_post_holdout':[[str(x) for x in v] for v in V]}


def refine(data):
    fields(data,('levels',),('order','future_contraction'))
    levels=[tuple(rational(x) for x in arr(z,2,2)) for z in arr(data['levels'],2,256)]
    if any(h<=0 for h,y in levels) or any(a[0]<=b[0] for a,b in zip(levels,levels[1:])):
        raise ValueError('require positive strictly decreasing resolutions')
    deltas=[b[1]-a[1] for a,b in zip(levels,levels[1:])]
    ratios=[abs(b/a) if a else None for a,b in zip(deltas,deltas[1:])]
    tail=None; est=None; rho=None; p=None
    if 'future_contraction' in data:
        rho=rational(data['future_contraction'])
        if not 0<=rho<1: raise ValueError('future contraction must be in [0,1)')
        tail=rho*abs(deltas[-1])/(1-rho)
    if 'order' in data:
        p=data['order']
        if type(p) is not int or not 1<=p<=16: raise ValueError('order must be integer 1..16')
        (h0,y0),(h1,y1)=levels[-2:]
        est=(h0**p*y1-h1**p*y0)/(h0**p-h1**p)
    y=levels[-1][1]
    return {'status':'REFINEMENT_DIAGNOSTICS','scope':'Conditional bound on limit of the numerical sequence only if the supplied future contraction holds at every subsequent step; neither past ratios nor extrapolation prove that assumption or equality to intended model solution.','levels':[[s(h),s(y)] for h,y in levels],'increments':[s(d) for d in deltas],'observed_absolute_ratios':[s(d) for d in ratios],'assumed_order':p,'richardson_estimate':s(est),'assumed_future_contraction':s(rho),'conditional_tail_bound':s(tail),'conditional_limit_interval':[s(y-tail),s(y+tail)] if tail is not None else None}


def unique_dict(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['scan','relations','refine']);p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        if a.input.stat().st_size>2_000_000: raise ValueError('input exceeds 2 MB local helper limit')
        data=json.loads(a.input.read_text(encoding='utf-8'),object_pairs_hook=unique_dict,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('invalid JSON constant '+x)))
        out={'scan':scan,'relations':relations,'refine':refine}[a.mode](data)
        print(json.dumps(out,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError,OverflowError,ZeroDivisionError) as e:
        print(f'input/processing error: {e}',file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
