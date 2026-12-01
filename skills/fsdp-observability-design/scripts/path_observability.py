#!/usr/bin/env python3
"""Exact path observability, fixed known signed currents and independent positive resistance bounds.
Use coherent units. Exact values: integers, rational/decimal strings, or Fraction in Python.
No noisy-data, uncertain-current, cyclic-network or hardware feasibility solver.
"""
from fractions import Fraction as F
from functools import lru_cache
import argparse
import json


def rational(x):
    if type(x) not in (int,str,F):
        raise ValueError('expected exact rational, not float/bool/missing value')
    try:
        return F(x)
    except (ValueError,ZeroDivisionError) as e:
        raise ValueError('invalid rational') from e


def normalize(currents,bounds):
    j=tuple(rational(x) for x in currents)
    b=tuple(tuple(rational(x) for x in row) for row in bounds)
    if not j or len(j)!=len(b) or any(len(row)!=2 or not 0<row[0]<=row[1] for row in b):
        raise ValueError('require one positive ordered resistance interval per known current')
    return j,b


def block_bounds(currents,bounds,drop):
    """Return sharp min/max sum of r and both endpoint witness vectors."""
    j,b=normalize(currents,bounds); drop=rational(drop)
    start=[lo if x>=0 else hi for x,(lo,hi) in zip(j,b)]
    left=drop-sum(x*r for x,r in zip(j,start))
    capacity=sum(abs(x)*(hi-lo) for x,(lo,hi) in zip(j,b))
    if not 0<=left<=capacity: raise ValueError('incompatible exact voltage drop')
    def endpoint(maximize):
        r=start.copy(); remain=left
        for i,x in enumerate(j):
            if x==0: r[i]=b[i][int(maximize)]
        for i in sorted((i for i,x in enumerate(j) if x),key=lambda i:1/j[i],reverse=maximize):
            amount=min(remain,abs(j[i])*(b[i][1]-b[i][0]))
            r[i]+=amount/j[i]; remain-=amount
        assert remain==0 and sum(x*y for x,y in zip(j,r))==drop
        return sum(r),tuple(r)
    lo,rlo=endpoint(False); hi,rhi=endpoint(True)
    return lo,hi,rlo,rhi


def block_width(currents,bounds):
    """Maximum compatible width across all drops, attained at box midpoint drop."""
    j,b=normalize(currents,bounds); w=[hi-lo for lo,hi in b]
    return min(sum(v*abs(1-a*x) for v,x in zip(w,j)) for a in {F(0)}|{1/x for x in j if x})


def path_bounds(currents,bounds,potentials):
    """Given exact node potentials (including both terminals), return sharp path sum and witnesses."""
    j,b=normalize(currents,bounds); n=len(j)
    if any(type(i) is not int or not 0<=i<=n for i in potentials) or not {0,n}<=potentials.keys():
        raise ValueError('require valid path node indices and both terminal potentials')
    keys=sorted(potentials); v={i:rational(potentials[i]) for i in keys}
    lower=[]; upper=[]
    for a,c in zip(keys,keys[1:]):
        _,_,rl,rh=block_bounds(j[a:c],b[a:c],v[a]-v[c]);lower.extend(rl);upper.extend(rh)
    return sum(lower),sum(upper),tuple(lower),tuple(upper)


def design(currents,bounds,k,eligible=None):
    """Minimize worst-case absolute resistance interval width over all feasible voltage records.
    Exactly k nonterminal probes. For a fixed noncentral terminal drop, this is an outer
    design criterion, not necessarily conditionally optimal. At midpoint drop it is exact.
    """
    j,b=normalize(currents,bounds); n=len(j)
    eligible=list(range(1,n)) if eligible is None else list(eligible)
    if (type(k) is not int or not 0<=k<=len(eligible) or len(set(eligible))!=len(eligible)
        or any(type(i) is not int or not 0<i<n for i in eligible)):
        raise ValueError('invalid probe menu or count')
    positions=(0,*sorted(eligible),n)
    @lru_cache(None)
    def width(a,c): return block_width(j[a:c],b[a:c])
    @lru_cache(None)
    def opt(a,left):
        if left==0: return width(a,n),()
        choices=[]
        for c in positions[1:-1]:
            if c>a and sum(c<t<n for t in positions)>=left-1:
                rest,chosen=opt(c,left-1);choices.append((width(a,c)+rest,(c,*chosen)))
        return min(choices)
    return opt(0,k)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');a=p.parse_args()
    try:
        d=json.load(open(a.input,encoding='utf-8'))
        j,b=d['currents'],d['resistance_bounds'];out={'scope':'exact known currents, independent path resistance boxes'}
        if 'potentials' in d:
            potentials={int(i):x for i,x in d['potentials'].items()}
            lo,hi,rl,rh=path_bounds(j,b,potentials)
            out.update(resistance_interval=[str(lo),str(hi)],conductance_interval=[str(1/hi),str(1/lo)],witness_min=list(map(str,rl)),witness_max=list(map(str,rh)))
        if 'probe_count' in d:
            w,nodes=design(j,b,d['probe_count'],d.get('eligible_nodes'))
            out.update(worst_case_resistance_width=str(w),selected_nodes=nodes,design_scope='all compatible voltage records; exact also at midpoint terminal drop; resistance width, not conductance width')
        if len(out)==1: raise ValueError('specify potentials and/or probe_count')
        print(json.dumps(out,indent=2))
    except (ValueError,KeyError,TypeError) as e:
        p.error(str(e))

if __name__=='__main__':main()
