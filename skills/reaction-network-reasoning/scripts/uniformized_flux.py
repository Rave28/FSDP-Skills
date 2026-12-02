"""Outward rational flux certificates for bounded-rate stationary tracer models.
Nonempty output is an outer bound, not a witness of CTMC compatibility.
"""
import json
import re
import sys
from fractions import Fraction as F
from functools import lru_cache
from math import comb


def number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError('use rational strings or integers')
    s = str(value)
    if len(s)>80 or not re.fullmatch(r'-?\d+(?:/\d+|\.\d+)?',s):
        raise ValueError('invalid bounded rational literal')
    try:
        return F(s)
    except ZeroDivisionError as exc:
        raise ValueError('zero denominator') from exc


@lru_cache(maxsize=256)
def exp_bounds(x):
    """Taylor sum and geometric upper tail, rounded outwards to 24 decimals."""
    if not 0 <= x <= 16:
        raise ValueError('exponential argument outside [0,16]')
    term = total = F(1)
    for k in range(1,97):
        term *= x/k
        total += term
    nxt = term*x/97
    upper = total+nxt/(1-x/98)
    scale = 10**24
    return F(total*scale//1,scale), F(-((-upper*scale)//1),scale)


def product(a,b):
    vals=[x*y for x in a for y in b]
    return min(vals),max(vals)


def certify(data):
    keys={'mode','rate_cap','mass_cap','step','readings'}
    if not isinstance(data,dict) or set(data)!=keys:
        raise ValueError('unexpected or missing input fields')
    mode=data['mode']
    if mode not in ('cut','directed','current'):
        raise ValueError('unknown mode')
    L,M,t=(number(data[k]) for k in ('rate_cap','mass_cap','step'))
    readings=data['readings']
    if min(L,M,t)<=0 or not isinstance(readings,list) or not 1<=len(readings)<=8 or L*t*len(readings)>8:
        raise ValueError('positive parameters, 1..8 readings and Lambda*m*step<=8 required')
    signed=mode=='current'
    lower=-L*M if signed else F(0)
    upper=L*M
    obs=[]
    for reading in readings:
        if not isinstance(reading,dict) or set(reading)!={'value','error'}:
            raise ValueError('each reading must have value and error')
        v,e=number(reading['value']),number(reading['error'])
        if e<0:
            raise ValueError('negative error radius')
        lo,hi=max(-M if signed else 0,v-e),min(M,v+e)
        if lo>hi:
            return {'status':'INCONSISTENT_WITH_BOUNDS'}
        obs.append((lo,hi))
    C=[]
    prefixes=[]
    mu=L*t
    alpha=exp_bounds(mu)[1]-1
    for m,(flo,fhi) in enumerate(obs,1):
        a,b=exp_bounds(mu*m)
        C.append(product((a/(m*t),b/(m*t)),(flo,fhi)))
        # Single-time cut bound: J(1-exp(-2*Lambda*s))/(2*Lambda)<=F(s)<=s*J.
        if mode=='cut':
            lower=max(lower,flo/(m*t))
            elo=exp_bounds(2*mu*m)[0]
            if elo>1:
                upper=min(upper,2*L*fhi/(1-1/elo))
        # Poisson extrapolation on prefix 1..m; one-sided tail for nonnegative fluxes.
        dlo=dhi=F(0)
        for i,(clo,chi) in enumerate(C,1):
            w=(-1)**(i+1)*comb(m,i)
            x,y=product((F(w),F(w)),(clo,chi))
            dlo+=x; dhi+=y
        beta=alpha**m
        tail=L*M*beta/(m+1)
        if signed:
            lower=max(lower,dlo-tail); upper=min(upper,dhi+tail)
        elif m%2:
            lower=max(lower,dlo-tail); upper=min(upper,dhi)
            if mode=='cut': lower=max(lower,dlo/(1+beta))
        else:
            lower=max(lower,dlo); upper=min(upper,dhi+tail)
            if mode=='cut' and beta<1: upper=min(upper,dhi/(1-beta))
        prefixes.append((lower,upper))
        if lower>upper:
            return {'status':'INCONSISTENT_WITH_BOUNDS','prefixes':prefixes}
    return {'status':'OUTER_BOUND','interval':(lower,upper),'prefixes':prefixes}


def decimal_tick(n, digits=10):
    sign='-' if n<0 else ''
    n=abs(n); d=10**digits
    return f'{sign}{n//d}.{n%d:0{digits}d}'


def display(r):
    if 'interval' in r:
        lo,hi=r['interval']; d=10**10
        return {**r,'interval':[str(lo),str(hi)],'outward_decimal':[decimal_tick(lo*d//1),decimal_tick(-((-hi*d)//1))], 'prefixes':[[str(x),str(y)] for x,y in r['prefixes']]}
    return {**r,'prefixes':[[str(x),str(y)] for x,y in r.get('prefixes',[])]}


def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key')
        d[k]=v
    return d


if __name__=='__main__':
    try:
        if len(sys.argv)!=2: raise ValueError('usage: uniformized_flux.py input.json')
        with open(sys.argv[1],encoding='utf-8') as f:
            raw=f.read(65537)
            if len(raw)>65536: raise ValueError('input exceeds 65536 characters')
            d=json.loads(raw,object_pairs_hook=unique,parse_float=str)
        result=certify(d)
        print(json.dumps(display(result),indent=2))
        sys.exit(0 if result['status']=='OUTER_BOUND' else 3)
    except (ValueError,OSError,TypeError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','detail':str(e)}));sys.exit(2)
