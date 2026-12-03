#!/usr/bin/env python3
"""Exact rational endpoint bounds and matched-panel witnesses; no empirical certification."""
import argparse
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path


def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, F)):
        raise ValueError('use integer or exact rational/decimal string')
    return F(x)


def size(n, minimum=2):
    if type(n) is not int or not minimum <= n <= 128:
        raise ValueError('n outside supported integer range')


def moments(p, r=2):
    return [sum((v * comb(k, j) for k, v in p.items() if k >= j), F(0)) for j in range(r+1)]


def clean(p):
    p = {k: v for k, v in p.items() if v}
    if any(v < 0 for v in p.values()) or sum(p.values()) != 1:
        raise ArithmeticError('invalid probability witness')
    return p


def endpoint(n, q1, q2):
    """q_j = P(all fail in a uniform j-panel); arbitrary failure-vector law."""
    size(n)
    q1, q2 = rational(q1), rational(q2)
    m, f = n*q1, n*(n-1)*q2
    if not 0 <= m <= n:
        raise ValueError('infeasible mean')
    j = m.numerator // m.denominator
    if not 2*j*m-j*(j+1) <= f <= (n-1)*m:
        raise ValueError('infeasible factorial moment')
    low = max(F(0), (f-(n-2)*m)/n)
    up, a = min(((f-2*j*m+j*(j+1))/((n-j)*(n-j-1)), j) for j in range(n-1))
    # Upper supporting triangle {a,a+1,n}; also valid on degenerate boundaries.
    b = m-n*up-a*(1-up)
    upper = clean({a:1-up-b,a+1:b,n:up})
    if low > 0:
        b = (m-n*low)/(n-1)
        lower = clean({0:1-low-b,n-1:b,n:low})
    else:
        # Construct an endpoint-free distribution by interpolating between
        # adjacent-support and extremal-support distributions at the same mean.
        if not 0 <= m <= n-1:
            raise ArithmeticError('endpoint-free mean infeasible')
        j = m.numerator//m.denominator
        adj = {j:1-(m-j)}
        if m != j:
            adj[j+1] = m-j
        ext = {0:1-m/(n-1),n-1:m/(n-1)}
        fmin = 2*j*m-j*(j+1)
        fmax = (n-2)*m
        lam = (f-fmin)/(fmax-fmin) if fmax != fmin else F(0)
        lower = clean({k:(1-lam)*adj.get(k,0)+lam*ext.get(k,0) for k in adj.keys()|ext.keys()})
    for p, val in [(lower, low),(upper,up)]:
        if moments(p) != [1,m,f/2] or p.get(n,0) != val:
            raise ArithmeticError('moment or endpoint certificate failed')
    return dict(n=n,q1=q1,q2=q2,lower=low,upper=up,upper_support_index=a,lower_witness=lower,upper_witness=upper)


def matched(n, r, prevalence='1'):
    """Two exchangeable count laws agreeing on all panels of size <=r.
    prevalence mixes each law with the same all-healthy episode. It is not p_n.
    """
    size(n)
    if type(r) is not int or not 0 <= r < n:
        raise ValueError('r must be an integer in [0,n-1]')
    a = rational(prevalence)
    if not 0 < a <= 1:
        raise ValueError('prevalence must be in (0,1]')
    # Interpolation: evaluate any degree<=r polynomial at n via 0,...,r.
    weights = {n:F(1)}
    for j in range(r+1):
        w=F(-1)
        for k in range(r+1):
            if k!=j: w *= F(n-k,j-k)
        weights[j]=w
    z=sum(v for v in weights.values() if v>0)
    if z != -sum(v for v in weights.values() if v<0):
        raise ArithmeticError('signed mass imbalance')
    plus={k:a*v/z for k,v in weights.items() if v>0}
    minus={k:-a*v/z for k,v in weights.items() if v<0}
    for p in (plus,minus): p[0]=p.get(0,0)+1-a
    plus,minus=clean(plus),clean(minus)
    if moments(plus,r)!=moments(minus,r) or plus.get(n,0)<=0 or n in minus:
        raise ArithmeticError('matched-panel certificate failed')
    return dict(n=n,r=r,mixture=a,positive_world=plus,zero_world=minus,common_binomial_moments=moments(plus,r),positive_catastrophe=plus[n],next_panel_positive=moments(plus,r+1)[-1]/comb(n,r+1),next_panel_zero=moments(minus,r+1)[-1]/comb(n,r+1))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args=parser.parse_args()
    def distinct(pairs):
        out={}
        for k,v in pairs:
            if k in out: raise ValueError('duplicate key')
            out[k]=v
        return out
    try:
        d=json.loads(args.input.read_text(), object_pairs_hook=distinct)
        if not isinstance(d,dict): raise ValueError('object expected')
        mode=d.get('mode')
        if mode=='endpoint' and set(d)=={'mode','n','q1','q2'}:
            result=endpoint(d['n'],d['q1'],d['q2'])
        elif mode=='matched' and set(d)<= {'mode','n','r','prevalence'} and {'mode','n','r'}<=set(d):
            result=matched(d['n'],d['r'],d.get('prevalence','1'))
        else: raise ValueError('unsupported mode or fields')
        print(json.dumps(result,default=str,indent=2))
    except (ValueError,KeyError,TypeError,ZeroDivisionError,ArithmeticError) as e:
        parser.exit(2,f'REJECTED: {e}\n')

if __name__=='__main__': main()
