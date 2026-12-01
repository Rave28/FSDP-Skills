#!/usr/bin/env python3
"""Exact finite-world discrimination under one shared affine calibration block.
No instrument calls. Product bounded reading errors, a common gain/offset within
one world, independent admissible calibration in rival worlds. No drift.
"""
from fractions import Fraction as F
from itertools import combinations
import json, sys, re


def rat(x):
    if type(x) is int: q=F(x)
    elif type(x) is str and len(x)<=80 and re.fullmatch(r'[+-]?(?:\d+(?:\.\d+)?|\d+/[1-9]\d*)',x): q=F(x)
    else: raise ValueError('expected integer or rational string')
    if abs(q.numerator)>10**12 or q.denominator>10**6: raise ValueError('rational magnitude limit')
    return q


def interval(x):
    if type(x) is not list or len(x)!=2: raise ValueError('expected two endpoints')
    l,u=map(rat,x)
    if l>u: raise ValueError('reversed bounds')
    return l,u


def model(x):
    if type(x) is not dict or set(x)!={'signals','targets','gain','offset','epsilon'}: raise ValueError('invalid model fields')
    rows=x['signals']; targets=x['targets']; eps=x['epsilon']
    if type(rows) is not list or not 1<=len(rows)<=12 or type(eps) is not list or not 1<=len(eps)<=10: raise ValueError('1..12 worlds, 1..10 readings')
    if type(targets) is not list or len(targets)!=len(rows) or any(type(t) not in (int,str,bool) or t=='' for t in targets): raise ValueError('invalid targets')
    if any(type(row) is not list or len(row)!=len(eps) for row in rows): raise ValueError('nonrectangular signal matrix')
    gain=interval(x['gain']); offset=interval(x['offset']); eps=tuple(map(rat,eps))
    if gain[0]<=0 or min(eps)<0: raise ValueError('require positive gain, nonnegative error')
    return {'signals':tuple(tuple(map(rat,r)) for r in rows),'targets':tuple(targets),'gain':gain,'offset':offset,'epsilon':eps}


def selection(m,s):
    s=tuple(s)
    if any(type(i) is not int or not 0<=i<len(m['epsilon']) for i in s) or len(set(s))!=len(s): raise ValueError('invalid reading indices')
    return tuple(sorted(s))


def check_world(m,j):
    if type(j) is not int or not 0<=j<len(m['signals']): raise ValueError('invalid world index')


def clip(poly,A,B,C):
    """Intersect an exact convex polygon (possibly point or segment) with Ax+By<=C."""
    if not poly: return []
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        fp=A*p[0]+B*p[1]-C; fq=A*q[0]+B*q[1]-C
        if fp<=0: out.append(p)
        if (fp<0 and fq>0) or (fp>0 and fq<0):
            t=fp/(fp-fq); out.append(tuple(x+t*(y-x) for x,y in zip(p,q)))
    return list(dict.fromkeys(out))


def pair_overlap(m,j,k,s):
    """Return one exact common record with two physical calibration witnesses or None."""
    check_world(m,j); check_world(m,k); s=selection(m,s)
    l,u=m['gain']; bl,bu=m['offset']; D=bu-bl
    # For each record i, d belongs to interval L_i(a,a')..U_i(a,a').
    lows=[(F(0),F(0),-D)]; ups=[(F(0),F(0),D)]
    for i in s:
        f=m['signals'][j][i]; g=m['signals'][k][i]; e=2*m['epsilon'][i]
        lows.append((-f,g,-e)); ups.append((-f,g,e))
    poly=list(dict.fromkeys([(l,l),(u,l),(u,u),(l,u)]))
    for A,B,C in lows:
        for X,Y,Z in ups:
            poly=clip(poly,A-X,B-Y,Z-C)
            if not poly: return None
    a,ap=poly[0]
    d=max(A*a+B*ap+C for A,B,C in lows)
    assert d<=min(A*a+B*ap+C for A,B,C in ups)
    b=bl+max(d,F(0)); bp=bl+max(-d,F(0))
    assert bl<=b<=bu and bl<=bp<=bu and b-bp==d
    record=[]
    for i in s:
        p=a*m['signals'][j][i]+b; q=ap*m['signals'][k][i]+bp
        assert abs(p-q)<=2*m['epsilon'][i]
        record.append((p+q)/2)
    return {'a':a,'ap':ap,'b':b,'bp':bp,'indices':list(s),'record':record}


def feasible_reading(m,j,reading):
    """Exact observed-record compatibility; eliminate b and intersect intervals for a."""
    check_world(m,j); s=selection(m,reading.keys()); l,u=m['gain']; bl,bu=m['offset']
    lows=[(F(0),bl)]; ups=[(F(0),bu)]
    for i in s:
        y=reading[i]; f=m['signals'][j][i]; e=m['epsilon'][i]
        lows.append((-f,y-e)); ups.append((-f,y+e))
    for A,C in lows:
        for X,Z in ups:
            p,q=A-X,Z-C
            if p==0 and q<0: return None
            if p>0: u=min(u,q/p)
            elif p<0: l=max(l,q/p)
            if l>u: return None
    a=l;b=max(A*a+C for A,C in lows)
    assert b<=min(A*a+C for A,C in ups)
    return {'a':a,'b':b}


def classify(m,reading):
    if type(reading) is not dict or any(type(k) is not str or re.fullmatch(r'0|[1-9]\d?',k) is None for k in reading): raise ValueError('reading keys are decimal indices')
    reading={int(i):rat(y) for i,y in reading.items()}; selection(m,reading)
    witnesses={j:w for j in range(len(m['signals'])) if (w:=feasible_reading(m,j,reading)) is not None}
    result={'compatible':list(witnesses),'witnesses':witnesses}
    labels={(type(m['targets'][j]),m['targets'][j]) for j in witnesses}
    if not labels: return {'status':'INCONSISTENT_DATA',**result}
    if len(labels)==1: return {'status':'IDENTIFIED','target':next(iter(labels))[1],**result}
    return {'status':'AMBIGUOUS',**result}


def different(x,y): return type(x) is not type(y) or x!=y


def design(m,existing=()):
    """Minimum fixed additional readings, uniformly over future records. Existing readings
    are included in the design but their realized values are NOT conditioned on here."""
    existing=selection(m,existing); n=len(m['epsilon']); rem=tuple(i for i in range(n) if i not in existing)
    pairs=[(j,k) for j,k in combinations(range(len(m['targets'])),2) if different(m['targets'][j],m['targets'][k])]
    cores={}; calls=0
    for j,k in pairs:
        # Convex gain box and shared-offset slabs: all slabs contain origin.
        # Helly certificate: <=3 new readings relative to existing constraints.
        cs=[]
        for size in range(min(3,len(rem))+1):
            for s in combinations(rem,size):
                ss=frozenset(s)
                if any(c<=ss for c in cs): continue
                calls+=1
                if pair_overlap(m,j,k,existing+s) is None: cs.append(ss)
        if not cs:
            calls+=1; w=pair_overlap(m,j,k,existing+rem)
            if w is None: raise RuntimeError('certificate theorem violated')
            return {'status':'IMPOSSIBLE_IN_DECLARED_CLASS','minimum':None,'rival_pair':[j,k],'witness':w,'pair_checks':calls}
        cores[j,k]=cs
    tested=0
    for size in range(len(rem)+1):
        for s in combinations(rem,size):
            tested+=1; ss=frozenset(s)
            if all(any(c<=ss for c in cs) for cs in cores.values()):
                return {'status':'MINIMUM_FOUND','minimum':size,'additional':list(s),'existing':list(existing),'pair_checks':calls,'tested_subsets':tested,'cores':{f'{j},{k}':[sorted(c) for c in cs] for (j,k),cs in cores.items()}}
    raise RuntimeError('inconsistent core cover')


def unique(pairs):
    r={}
    for k,v in pairs:
        if k in r: raise ValueError('duplicate JSON key')
        r[k]=v
    return r


def main():
    try:
        if len(sys.argv)!=2: raise ValueError('usage: shared_calibration.py case.json')
        with open(sys.argv[1],'rb') as f: raw=f.read(1024*1024+1)
        if len(raw)>1024*1024: raise ValueError('input size limit')
        x=json.loads(raw,object_pairs_hook=unique); mode=x['mode']; m=model(x['model'])
        if mode=='classify' and set(x)=={'mode','model','reading'}: result=classify(m,x['reading'])
        elif mode=='design' and set(x)=={'mode','model','existing'} and type(x['existing']) is list: result=design(m,x['existing'])
        else: raise ValueError('invalid command fields')
        print(json.dumps(result,default=str,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError,AttributeError) as e:
        print('INPUT_ERROR:',e,file=sys.stderr); return 2
    return 0

if __name__=='__main__': sys.exit(main())
