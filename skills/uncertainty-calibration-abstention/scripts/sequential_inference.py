#!/usr/bin/env python3
"""Exact finite-prefix anytime-valid evidence for bounded observations and Bernoulli means."""
import json,sys,math
from fractions import Fraction as F
from pathlib import Path
import re


def q(v):
    if isinstance(v,bool) or not isinstance(v,(int,str)) or not re.fullmatch(r"-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?",str(v)):raise ValueError('use integer or rational string')
    return F(v)


def seq(raw,binary=False):
    if not isinstance(raw,list) or not 1<=len(raw)<=256:raise ValueError('1..256 observations required')
    X=[q(v) for v in raw]
    if any(not 0<=x<=1 or binary and x not in (0,1) for x in X):raise ValueError('observations outside admitted domain')
    return X


def test(d,alpha):
    mu=q(d['null_mean']);X=seq(d['observations']);
    if not 0<mu<1:raise ValueError('null_mean must lie strictly in (0,1)')
    raw=d.get('bet_fractions',['1/4','1/2','3/4']);adaptive=d.get('adaptive',True)
    if type(adaptive)!=bool or not isinstance(raw,list) or len(raw)>16 or not (raw or adaptive):raise ValueError('invalid strategy list')
    fs=[q(x) for x in raw]
    if any(not 0<=x<=1 for x in fs):raise ValueError('bet fractions must be in [0,1]')
    E=[F(1)]*(len(fs)+int(adaptive));peak=F(1);first=None;past=F(0);trace=[]
    for t,x in enumerate(X,1):
        l=[a/mu for a in fs]
        if adaptive:
            # Uses only past outcomes; zero initial stake. Bounded Kelly-style bet.
            m=past/(t-1) if t>1 else mu
            l.append(max(F(0),min(1/mu,(m-mu)/(mu*(1-mu)))))
        E=[e*(1+a*(x-mu)) for e,a in zip(E,l)]
        value=sum(E)/len(E);peak=max(peak,value)
        if first is None and value>=1/alpha:first=t
        trace.append({'t':t,'e_value':value,'running_max':peak,'bets':l})
        past+=x
    return {'status':'REJECTED_AT_SOME_PREFIX' if first is not None else 'NOT_REJECTED','alpha':alpha,'null_mean_upper':mu,'first_crossing':first,'anytime_p_upper':min(F(1),1/peak),'final_e':value,'max_e':peak,'trace':trace,'scope':'conditional mean <= null_mean at each time, bounded adapted observations; fixed mixture and predictable bets; actual acquisition assumptions not verified by path'}


def likelihood(p,s,n):return p**s*(1-p)**(n-s)


def interval(s,n,alpha,bits):
    # Uniform Beta(1,1) mixture of Bernoulli likelihood ratios.
    m=F(1,(n+1)*math.comb(n,s));cut=alpha*m;hat=F(s,n)
    if s==0:lo=F(0)
    else:
        a,b=F(0),hat
        for _ in range(bits):
            c=(a+b)/2
            if likelihood(c,s,n)>=cut:b=c
            else:a=c
        lo=a  # outer bracket, including possibly excluded values
    if s==n:hi=F(1)
    else:
        a,b=hat,F(1)
        for _ in range(bits):
            c=(a+b)/2
            if likelihood(c,s,n)>=cut:a=c
            else:b=c
        hi=b
    return lo,hi


def confidence(d,alpha):
    X=seq(d['observations'],True);bits=d.get('bisection_bits',24)
    if type(bits)!=int or not 1<=bits<=32:raise ValueError('bisection_bits must be 1..32')
    s=0;lo=F(0);hi=F(1);trace=[]
    for n,x in enumerate(X,1):
        s+=int(x);a,b=interval(s,n,alpha,bits);lo=max(lo,a);hi=min(hi,b)
        trace.append({'t':n,'successes':s,'outer_prefix_interval':[a,b],'outer_running_intersection':[lo,hi] if lo<=hi else None})
    return {'status':'CONFIDENCE_SEQUENCE_OUTER' if lo<=hi else 'EMPTY_RUNNING_INTERSECTION','alpha':alpha,'outer_interval':[lo,hi] if lo<=hi else None,'trace':trace,'scope':'binary observations with common constant conditional success probability; simultaneous over time; rational outer brackets; no stationarity or sampling guarantee inferred from supplied path'}


def solve(d):
    if type(d) is not dict:raise ValueError('expected object')
    mode=d.get('mode')
    if mode=='test':required={'mode','observations','null_mean'};optional={'alpha','bet_fractions','adaptive'}
    elif mode=='confidence':required={'mode','observations'};optional={'alpha','bisection_bits'}
    else:raise ValueError('unknown mode')
    if not required<=set(d)<=required|optional:raise ValueError('missing or unsupported fields for sequential mode')
    a=q(d.get('alpha','1/20'))
    if not 0<a<1:raise ValueError('alpha must be in (0,1)')
    return {'test':test,'confidence':confidence}[d['mode']](d,a)

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('one JSON path or stdin expected')
        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('rb') as fh:raw=fh.read(1000001)
        else:raw=sys.stdin.buffer.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),default=str,indent=2))
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OSError,UnicodeError,RecursionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
