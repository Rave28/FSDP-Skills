#!/usr/bin/env python3
"""Exact proof-oriented polynomial closure for finite seeds and total affine maps.
Standard library only; no arbitrary symbolic code execution or guard reasoning.
"""
import argparse
import itertools
import json
import re
import sys
from fractions import Fraction as F
from math import prod
from collections import deque


def check(ok,msg):
    if not ok: raise ValueError(msg)


def fields(x,names):
    check(type(x) is dict and set(x)==set(names.split()),'unexpected/missing fields: '+names)


def rat(x):
    check(type(x) in (str,int) and re.fullmatch(r'-?[0-9]{1,7}(?:/[0-9]{1,7}|\.[0-9]{1,6})?',str(x)) is not None,'expected bounded exact rational')
    try: y=F(x)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid rational') from None
    check(abs(y.numerator)<=10**6 and y.denominator<=10**6,'rational outside supported input bound')
    return y


def name(x):
    check(type(x) is str and 0<len(x)<=80 and x==x.strip(),'invalid name')
    return x


def listof(x,lo,hi):
    check(type(x) is list and lo<=len(x)<=hi,'list length outside supported bounds')
    return x


def unique(xs):
    check(len(xs)==len(set(xs)),'duplicate name')
    return xs


def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def matvec(A,v):return [dot(a,v) for a in A]
def rowmat(v,A):return [dot(v,c) for c in zip(*A)]
def strings(v):return [str(x) for x in v]


class Basis:
    """Exact echelon rows and change-of-basis coefficients in insertion order."""
    def __init__(self,m):self.m=m;self.raw=[];self.ech=[]
    def reduce(self,v):
        r=list(v);c=[F(0)]*len(self.raw)
        for i,w,k in self.ech:
            a=r[i]
            if a:
                r=[x-a*y for x,y in zip(r,w)]
                for j,z in enumerate(k):c[j]+=a*z
        return r,c
    def add(self,v):
        r,c=self.reduce(v)
        if not any(r):return False
        i=next(j for j,x in enumerate(r) if x);a=r[i]
        self.raw.append(list(v));self.ech.append((i,[x/a for x in r],[-x/a for x in c]+[1/a]))
        return True
    def coords(self,v):
        r,c=self.reduce(v);check(not any(r),'internal closure failure');return c
    def null(self):
        pivots={i for i,_,_ in self.ech};out=[]
        for j in range(self.m):
            if j in pivots:continue
            v=[F(0)]*self.m;v[j]=F(1)
            for i,w,_ in reversed(self.ech):v[i]=-dot(w,v)
            out.append(v)
        return out


def multiply(p,q):
    r={}
    for a,v in p.items():
        for b,w in q.items():
            k=tuple(i+j for i,j in zip(a,b));r[k]=r.get(k,F(0))+v*w
    return {k:v for k,v in r.items() if v}


def lift(A,b,mons):
    n=len(b);zero=(0,)*n
    forms=[]
    for row,t in zip(A,b):
        p={zero:t}
        for j,a in enumerate(row):p[tuple(int(k==j) for k in range(n))]=a
        forms.append({k:v for k,v in p.items() if v})
    M=[]
    for powers in mons:
        p={zero:F(1)}
        for f,k in zip(forms,powers):
            for _ in range(k):p=multiply(p,f)
        M.append([p.get(e,F(0)) for e in mons])
    return M


def feature(x,mons):return [prod((a**k for a,k in zip(x,p)),start=F(1)) for p in mons]


def parse(d):
    fields(d,'variables degree initial transitions targets')
    vs=unique([name(x) for x in listof(d['variables'],1,4)]);n=len(vs)
    deg=d['degree'];check(type(deg) is int and 0<=deg<=3,'degree must be 0..3')
    mons=sorted((p for p in itertools.product(range(deg+1),repeat=n) if sum(p)<=deg),key=lambda p:(sum(p),p))
    index={p:i for i,p in enumerate(mons)}
    seeds=[[rat(x) for x in listof(row,n,n)] for row in listof(d['initial'],1,8)]
    maps={}
    for t in listof(d['transitions'],1,4):
        fields(t,'name matrix offset');nm=name(t['name']);check(nm not in maps,'duplicate transition name')
        A=[[rat(x) for x in listof(row,n,n)] for row in listof(t['matrix'],n,n)];b=[rat(x) for x in listof(t['offset'],n,n)]
        maps[nm]=(A,b,lift(A,b,mons))
    targets={}
    for t in listof(d['targets'],0,16):
        fields(t,'name terms');nm=name(t['name']);check(nm not in targets,'duplicate target name');seen=set();r=[F(0)]*len(mons)
        for term in listof(t['terms'],0,len(mons)):
            fields(term,'powers coefficient');p=tuple(listof(term['powers'],n,n));check(all(type(x) is int and 0<=x<=deg for x in p) and p in index,'invalid monomial or degree');check(p not in seen,'duplicate monomial');seen.add(p);r[index[p]]=rat(term['coefficient'])
        targets[nm]=r
    return vs,mons,seeds,maps,targets


def explore(d):
    vs,mons,seeds,maps,targets=parse(d);m=len(mons);Z=[feature(x,mons) for x in seeds]
    # Forward reachable feature span, each generator a genuine reached state.
    V=Basis(m);fq=deque();fw=[]
    def forward(v,i,w):
        if V.add(v):fq.append((v,i,w));fw.append({'seed':i,'word':list(w),'features':strings(v)})
    for i,z in enumerate(Z):forward(z,i,())
    while fq:
        v,i,w=fq.popleft()
        for a,(_,_,M) in maps.items():forward(matvec(M,v),i,w+(a,))
    invariants=V.null()
    # Backward pullback closure with original goal and chronological word.
    W=Basis(m);bq=deque();lemmas=[];origins=[]
    def backward(r,n,w):
        if W.add(r):bq.append((r,n,w));origins.append((n,w));lemmas.append({'target':n,'word':list(w),'coefficients':strings(r)})
    for n,r in targets.items():backward(r,n,())
    rank0=len(W.raw)
    while bq:
        r,n,w=bq.popleft()
        for a,(_,_,M) in maps.items():backward(rowmat(r,M),n,(a,)+w)
    # Closure witness plus concrete counterexample for each failing target.
    failures=[];target_status={}
    for n,r in targets.items():
        if all(dot(r,v)==0 for v in V.raw):target_status[n]='PROVED_ALL_WORDS';continue
        target_status[n]='REFUTED';found=None
        for f,v in zip(fw,V.raw):
            if dot(r,v)!=0:found=f;break
        check(found is not None,'missing witness')
        x=seeds[found['seed']][:]
        for a in found['word']:
            A,b,_=maps[a];x=[y+t for y,t in zip(matvec(A,x),b)]
        val=dot(r,feature(x,mons));check(val!=0,'invalid concrete witness')
        failures.append({'target':n,'seed':found['seed'],'word':found['word'],'final_state':strings(x),'value':str(val)})
    # Cross-check both directions of exact reasoning on this input.
    proved=not failures
    check(proved==all(dot(r,z)==0 for r in W.raw for z in Z),'internal proof disagreement')
    extra=[]
    if proved:
        span=Basis(m)
        for r in W.raw:span.add(r)
        for r in invariants:
            if span.add(r):extra.append(strings(r))
    return {'status':'TARGET_REFUTED' if failures else 'ALL_TARGETS_PROVED' if targets else 'NO_TARGETS_DISCOVERY_ONLY','scope':'finite explicit seeds; all finite words of total affine maps over rational/real states; polynomial degree bound; not a general theorem prover','variables':vs,'monomials':[list(p) for p in mons],'target_rank':rank0,'closure_rank':len(W.raw),'reachable_span_rank':len(V.raw),'target_status':target_status,'lemmas':lemmas,'invariants':[strings(r) for r in invariants],'additional_invariants':extra,'counterexamples':failures,'certificate':{'target_coordinates':{n:strings(W.coords(r)) for n,r in targets.items()},'base_values':[[str(dot(r,z)) for z in Z] for r in W.raw],'pullback_coordinates':{a:[strings(W.coords(rowmat(r,M))) for r in W.raw] for a,(_,_,M) in maps.items()},'reachable_basis':fw,'seed_coordinates':[strings(V.coords(z)) for z in Z],'forward_coordinates':{a:[strings(V.coords(matvec(M,v))) for v in V.raw] for a,(_,_,M) in maps.items()}}}


def unique_json(pairs):
    d={}
    for k,v in pairs:check(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');a=p.parse_args()
    try:
        if a.input:
            with open(a.input,'rb') as f:raw=f.read(1048577)
        else:raw=sys.stdin.buffer.read(1048577)
        check(len(raw)<=1048576,'input exceeds 1 MiB');d=json.loads(raw,object_pairs_hook=unique_json);print(json.dumps(explore(d),indent=2))
    except (ValueError,TypeError,KeyError,OSError,RecursionError,OverflowError) as e:print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
