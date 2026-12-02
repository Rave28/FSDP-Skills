#!/usr/bin/env python3
"""Exact finite Bernoulli-group upper/lower tail bounds via a supplied rational tilt."""
import json,sys,re
from fractions import Fraction as F
from math import prod


def check(ok,msg):
    if not ok:raise ValueError(msg)


def fields(x,keys):check(type(x) is dict and set(x)==set(keys.split()),'unexpected/missing fields')


def rat(x):
    check(type(x) in (str,int) and re.fullmatch(r'-?[0-9]{1,4}(?:/[0-9]{1,4}|\.[0-9]{1,4})?',str(x)) is not None,'expected bounded rational')
    try:y=F(x)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid rational') from None
    check(abs(y.numerator)<=1000 and y.denominator<=1000,'rational outside input bound');return y


def analyze(d):
    fields(d,'groups k ell z');g=d['groups'];k,ell=d['k'],d['ell'];z=rat(d['z'])
    check(type(g) is list and 1<=len(g)<=12 and z>=1,'invalid groups or tilt')
    groups=[]
    for row in g:
        fields(row,'n p');n=row['n'];p=rat(row['p']);check(type(n) is int and n>=1 and 0<=p<=1,'invalid group')
        groups.append((n,p))
    N=sum(n for n,p in groups);check(N<=512 and type(k) is int and type(ell) is int and 0<=k<=ell<=N,'unsupported count or bounds')
    q=[z*p/(1-p+z*p) for n,p in groups]
    normal=prod((1-p+z*p)**n for n,p in groups)
    mu=sum(n*t for (n,p),t in zip(groups,q));var=sum(n*t*(1-t) for (n,p),t in zip(groups,q))
    mn=sum(n for n,p in groups if p==1);mx=sum(n for n,p in groups if p>0)
    status='TILT_INTERVAL_CERTIFICATE'
    if k<=mn:lower=upper=F(1);mass=None;status='EXACT_CERTAIN'
    elif k>mx:lower=upper=F(0);mass=None;status='EXACT_IMPOSSIBLE'
    elif k==mx:lower=upper=prod(p**n for n,p in groups if p>0);mass=None;status='EXACT_SUPPORT_ENDPOINT'
    else:
        dist=min(mu-k+1,ell+1-mu)
        mass=max(F(0),1-var/dist**2) if dist>0 else F(0)
        lower=normal*mass/z**ell;upper=min(F(1),normal/z**k)
        check(0<=lower<=upper<=1,'internal invalid bounds')
    return {'status':status,'scope':'independent Bernoulli trials with declared group probabilities; supplied rational z>=1; no fitted probabilities or dependent process claims',
            'N':N,'k':k,'ell':ell,'z':str(z),'support':[mn,mx], 'tilted_probabilities':[str(t) for t in q],
            'tilted_mean':str(mu),'tilted_variance':str(var),'normalizer':str(normal),'interval_mass_lower':None if mass is None else str(mass),
            'lower':str(lower),'upper':str(upper),'limit':'nonoptimal supplied tilt; zero lower bound is inconclusive unless exact impossible'}


def unique_json(pairs):
    d={}
    for k,v in pairs:check(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    try:
        with open(sys.argv[1],'rb') as f:raw=f.read(1048577)
        check(len(raw)<=1048576,'input too large');print(json.dumps(analyze(json.loads(raw,object_pairs_hook=unique_json)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,IndexError,OverflowError,RecursionError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
