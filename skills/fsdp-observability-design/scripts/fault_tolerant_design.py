"""Exact finite fixed-schedule target radius under affine drift and sparse corruption.
No physical eligibility, statistical coverage, or adaptive acquisition claim.
"""
from fractions import Fraction as F
from itertools import combinations
import argparse
import json


def rational(x):
    if isinstance(x,bool) or not isinstance(x,(int,str,F)):
        raise ValueError('use exact rational inputs')
    try:return F(x)
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e


def certify(times,excitation,errors,faults):
    t,u,e=map(lambda xs:tuple(map(rational,xs)),(times,excitation,errors))
    n=len(t)
    if not 1<=n<=12 or len(u)!=n or len(e)!=n or len(set(t))!=n or any(x<0 for x in e):
        raise ValueError('require 1..12 distinct times, matching excitation and nonnegative error bounds')
    if type(faults) is not int or not 0<=faults<=n:raise ValueError('invalid fault count')
    # A surviving triple yields a normalized contrast and exact hard-error radius.
    triples={}
    for I in combinations(range(n),3):
        i,j,k=I;w=(t[k]-t[j],t[i]-t[k],t[j]-t[i]);response=sum(v*u[l] for l,v in zip(I,w))
        if response:
            w=tuple(v/response for v in w);triples[I]=(sum(abs(v)*e[l] for l,v in zip(I,w)),w)
    certs=[]
    for J in combinations(range(n),max(0,n-2*faults)):
        choices=[(triples[I][0],I,triples[I][1]) for I in combinations(J,3) if I in triples]
        if choices:
            R,I,w=min(choices);certs.append(dict(rows=J,radius=R,triple=I,weights=w))
        else:certs.append(dict(rows=J,radius=None,triple=None,weights=None))
    worst=max(certs,key=lambda c:(c['radius'] is None,c['radius'] or F(0)))
    R=worst['radius'];J=worst['rows'];delta=F(2) if R is None else 2*R
    # Find a common-record witness by intersecting slope and intercept intervals.
    # Unbounded cases have an exact affine alias, so use zero errors there.
    h=tuple(F(0) if R is None else 2*v for v in e)
    lo=[];hi=[]
    for i,j in combinations(sorted(J,key=lambda i:t[i]),2):
        dt=t[j]-t[i];center=-delta*(u[j]-u[i])/dt;rad=(h[i]+h[j])/dt
        lo.append(center-rad);hi.append(center+rad)
    b=max(lo) if lo else F(0)
    if hi and b>min(hi):raise ArithmeticError('inconsistent slope certificate')
    a=max((-h[i]-delta*u[i]-b*t[i] for i in J),default=F(0))
    if any(abs(delta*u[i]+a+b*t[i])>h[i] for i in J):raise ArithmeticError('inconsistent intercept certificate')
    clean=tuple(delta*x+a+b*z for x,z in zip(u,t));outside=[i for i in range(n) if i not in J];first=set(outside[:faults])
    y=tuple(clean[i]/2 if i in J else clean[i] if i in first else F(0) for i in range(n))
    return dict(status='UNBOUNDED' if R is None else 'EXACT_RADIUS',radius=R,worst_rows=J,
                surviving_certificates=certs,worlds=((F(0),F(0),F(0)),(delta,a,b)),common_record=y)


def compare(times,errors,faults,schedules):
    if not isinstance(schedules,dict) or not 1<=len(schedules)<=128 or any(not isinstance(k,str) or not k for k in schedules):
        raise ValueError('require 1..128 named offered schedules')
    times,errors=tuple(times),tuple(errors)
    results={k:certify(times,u,errors,faults) for k,u in schedules.items()}
    finite=[r['radius'] for r in results.values() if r['radius'] is not None]
    best=min(finite) if finite else None
    return dict(status='EXACT_MENU_OPTIMUM' if finite else 'NO_FINITE_GUARANTEE',radius=best,
                best=[k for k,r in results.items() if r['radius']==best] if finite else [],results=results)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True);a=p.parse_args()
    with open(a.input,encoding='utf-8') as f:d=json.load(f)
    print(json.dumps(compare(d['times'],d['errors'],d['faults'],d['schedules']),default=str,indent=2))

if __name__=='__main__':main()
