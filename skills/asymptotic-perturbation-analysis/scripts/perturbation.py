#!/usr/bin/env python3
"""Scoped exact dominant balances and uniform perturbation certificates."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
import itertools
import json
import re
import sys
from pathlib import Path

MAX_INPUT=200000


def rat(x):
    if type(x) is int: q=F(x)
    elif isinstance(x,str) and len(x)<=64 and re.fullmatch(r'-?[0-9]+(?:/[0-9]+)?',x): q=F(x)
    else: raise ValueError('expected exact rational integer or fraction string')
    if abs(q.numerator)>10**15 or q.denominator>10**15: raise ValueError('rational magnitude limit')
    return q


def integer(x,lo,hi,name):
    if type(x) is not int or not lo<=x<=hi: raise ValueError(f'{name}: expected integer in [{lo},{hi}]')
    return x


def fields(d,req):
    if not isinstance(d,dict) or set(d)!=set(req): raise ValueError('missing or unexpected fields')


def terms(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=32: raise ValueError('expected 1..32 terms')
    d=defaultdict(F)
    for a in raw:
        if not isinstance(a,list) or len(a)!=3: raise ValueError('term must be [epsilon exponent,x exponent,coefficient]')
        m=integer(a[0],0,24,'epsilon exponent'); n=integer(a[1],0,12,'x exponent'); d[m,n]+=rat(a[2])
    d={k:v for k,v in d.items() if v}
    if not d: raise ValueError('zero polynomial: no isolated balance target')
    return d


def rescale(t,p):
    q=min(m+p*n for m,n in t)
    L=p.denominator
    g={(int(L*(m+p*n-q)),n):a for (m,n),a in t.items()}
    return q,L,g


def leading(g): return {n:a for (k,n),a in g.items() if k==0}


def balances(d):
    fields(d,['mode','terms']); t=terms(d['terms'])
    import sympy as sp
    y=sp.Symbol('y'); candidates=set()
    for (m,n),(b,j) in itertools.combinations(t,2):
        if n!=j: candidates.add(F(b-m,n-j))
    out=[]
    for p in sorted(candidates):
        q,L,g=rescale(t,p); h=leading(g)
        if len(h)<2: continue
        # Factor the zero leading root out: it represents a different scale, not x~c*eps^p, c!=0.
        n0=min(h); expr=sum(sp.Rational(a.numerator,a.denominator)*y**(n-n0) for n,a in h.items())
        poly=sp.Poly(expr,y,domain=sp.QQ)
        intervals=poly.intervals(eps=sp.Rational(1,1000))
        roots=[{'interval':[str(lo),str(hi)],'multiplicity':int(mult),'local_real_branch_by_simple_root':bool(mult==1)} for (lo,hi),mult in intervals]
        out.append({'p':str(p),'leading_epsilon_exponent':str(q),'rescaling_denominator':L,'leading_polynomial':[[n,str(a)] for n,a in sorted(h.items())], 'nonzero_real_leading_roots':roots,'excluded_zero_root_multiplicity':n0})
    return {'status':'LEADING_BALANCES','candidates':out,'scope':'nonzero real leading coefficient in a single-power ansatz; simple roots give local branches after rescaling, not a certified range for epsilon'}


def prod(a,b):
    vals=[x*y for x in a for y in b]; return min(vals),max(vals)


def power(a,n):
    l,h=a
    if not n: return F(1),F(1)
    if n%2: return l**n,h**n
    return (F(0) if l<=0<=h else min(l**n,h**n)),max(l**n,h**n)


def evaluate_interval(g,s,y):
    lo=hi=F(0)
    for (k,n),a in g.items():
        x,z=prod(prod(power(s,k),power(y,n)),(a,a));lo+=x;hi+=z
    return lo,hi


def branch(d):
    fields(d,['mode','terms','p','c','radius','s_max']); t=terms(d['terms'])
    p,c,r,smax=(rat(d[k]) for k in ('p','c','radius','s_max'))
    if abs(p)>24 or p.denominator>12: raise ValueError('p outside supported rational range')
    if not (0<r<abs(c) and 0<smax<=1): raise ValueError('require 0<radius<abs(c), 0<s_max<=1')
    q,L,g=rescale(t,p)
    h=leading(g)
    if sum(a*c**n for n,a in h.items())!=0: raise ValueError('c is not an exact leading root')
    residual=defaultdict(F)
    for (k,n),a in g.items(): residual[k]+=a*c**n
    residual={k:v for k,v in residual.items() if v}
    if 0 in residual: raise AssertionError('leading residual')
    k=min(residual,default=1); K=sum((abs(a)*smax**(j-k) for j,a in residual.items()),F(0))
    deriv={(j,n-1):a*n for (j,n),a in g.items() if n}
    lo,hi=evaluate_interval(deriv,(F(0),smax),(c-r,c+r))
    m=lo if lo>0 else -hi if hi<0 else F(0)
    admissible=m>0 and K*smax**k<=m*r
    result={'status':'UNIFORM_BRANCH_CERTIFIED' if admissible else 'INCONCLUSIVE_CERTIFICATE', 'p':str(p),'q':str(q),'s_relation':f'epsilon=s^{L}', 's_max':str(smax),'epsilon_max':str(smax**L),'leading_coefficient':str(c),'y_interval':[str(c-r),str(c+r)],'residual_order_in_s':k,'residual_constant':str(K),'derivative_interval':[str(lo),str(hi)],'derivative_abs_lower_bound':str(m),'residual_at_s_max_bound':str(K*smax**k),'endpoint_margin':str(m*r),'existence_uniqueness_in_stated_interval':admissible}
    if admissible:
        result.update(y_error_constant=str(K/m), y_error_power_in_s=k, relative_leading_error_constant=str(K/(m*abs(c))), relative_error_at_s_max_bound=str(K*smax**k/(m*abs(c))))
    return result


def trim(a):
    a=list(a)
    while len(a)>1 and not a[-1]: a.pop()
    return a or [F(0)]


def deriv2(a): return trim([i*(i-1)*a[i] for i in range(2,len(a))])


def add(a,b): return trim([(a[i] if i<len(a) else F(0))+(b[i] if i<len(b) else F(0)) for i in range(max(len(a),len(b)))])


def boundary(d):
    fields(d,['mode','delta','forcing','left','right','order'])
    delta,a,b=(rat(d[k]) for k in ('delta','left','right'))
    if not 0<delta<=1: raise ValueError('require 0<delta<=1')
    order=integer(d['order'],0,16,'order')
    if not isinstance(d['forcing'],list) or not 1<=len(d['forcing'])<=31: raise ValueError('forcing has 1..31 coefficients, increasing powers of x')
    f=trim([rat(x) for x in d['forcing']]); cur=f[:]; p=f[:]
    for _ in range(order):
        cur=[delta**2*v for v in deriv2(cur)];p=add(p,cur)
    # (I-delta^2*d^2/dx^2)p-f=-delta^(2m+2)*f^(2m+2).
    residual=[-delta**2*v for v in deriv2(cur)]
    assert trim(add(add(p,[-delta**2*v for v in deriv2(p)]),[-x for x in f]))==trim(residual)
    A=a-p[0]; B=b-sum(p); bound=sum(abs(x) for x in residual)
    return {'status':'EXACT_BOUNDARY_MATCHED_SOLUTION' if bound==0 else 'UNIFORM_BVP_ERROR_CERTIFIED','model':'-delta^2*u_second+u=f on [0,1], Dirichlet ends','delta':str(delta),'order':order,'outer_polynomial':[str(x) for x in p],'boundary_mismatch':[str(A),str(B)],'q':'exp(-1/delta)','left_layer_amplitude_formula':'(A-q*B)/(1-q^2)','right_layer_amplitude_formula':'(B-q*A)/(1-q^2)','approximation':'p(x)+left_amp*exp(-x/delta)+right_amp*exp(-(1-x)/delta)','residual_polynomial':[str(x) for x in trim(residual)],'uniform_absolute_error_upper_bound':str(bound),'uniform_norm':'sup on [0,1]','proof':'exact boundary matching, homogeneous layer functions, scalar maximum principle'}


def solve(d):
    if not isinstance(d,dict):raise ValueError('expected object')
    mode=d.get('mode')
    if mode=='balances':return balances(d)
    if mode=='branch':return branch(d)
    if mode=='boundary_layer':return boundary(d)
    raise ValueError('unsupported mode')


def load(text):
    if len(text)>MAX_INPUT: raise ValueError('input too large')
    def pairs(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def bad(_):raise ValueError('nonfinite number')
    return json.loads(text,object_pairs_hook=pairs,parse_constant=bad)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');a=p.parse_args()
    try:
        if a.input:
            with Path(a.input).open(encoding='utf-8') as f:text=f.read(MAX_INPUT+1)
        else:text=sys.stdin.read(MAX_INPUT+1)
        print(json.dumps(solve(load(text)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError,OverflowError,RecursionError,ImportError) as e:
        print(json.dumps({'status':'INVALID_OR_UNSUPPORTED_INPUT','error':str(e)}));return 2
    return 0

if __name__=='__main__':sys.exit(main())
