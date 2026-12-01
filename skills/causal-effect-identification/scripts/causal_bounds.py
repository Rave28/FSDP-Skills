#!/usr/bin/env python3
"""Exact binary causal response-type bounds under explicitly declared models.

All input tables are exact population masses, NOT sampled counts or evidence
that the causal assumptions hold. Standard library only; no external effects.
"""
import argparse
from collections import deque
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import re
import sys

TYPES = tuple(product((0, 1), repeat=4))  # D(0), D(1), Y(0), Y(1)
OBJECTIVES = {
    'ate': lambda t: t[3]-t[2],
    'benefit': lambda t: int(t[3]>t[2]),
    'harm': lambda t: int(t[3]<t[2]),
    'complier': lambda t: int(t[0]<t[1]),
    'defier': lambda t: int(t[0]>t[1]),
}
MAX_INPUT = 65536


def need(ok, message):
    if not ok:
        raise ValueError(message)


def fields(d, required, optional=()):
    need(type(d) is dict and set(required)<=d.keys()<=set(required)|set(optional),
         'missing or unexpected fields')


def probability(x):
    need(type(x) in (str,int), 'use exact rational strings or integers, not floats or booleans')
    s=str(x)
    need(len(s)<=40 and re.fullmatch(r'[0-9]{1,13}(?:/[0-9]{1,13}|\.[0-9]{1,12})?',s),
         'expected bounded nonnegative rational; no exponent')
    try:v=F(x)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid probability') from None
    need(0<=v<=1 and v.denominator<=10**12,'probability outside [0,1] or denominator too large')
    return v


def table(x):
    need(type(x) is list and len(x)==4,'table needs four entries in order 00,01,10,11')
    a=list(map(probability,x));need(sum(a)==1,'each table must sum to one exactly')
    return a


def interval(x):
    need(type(x) is list and len(x)==2,'expected closed two-endpoint interval')
    a,b=map(probability,x);need(a<=b,'inverted interval');return a,b


def cell(t,z):
    d=t[z];return 2*d+t[2+d]


def encode(w):
    return {''.join(map(str,t)):str(v) for t,v in sorted(w.items()) if v}


def sign(lo,hi):
    if lo>0:return 'positive'
    if hi<0:return 'negative'
    if lo==hi==0:return 'zero'
    return 'unresolved_strict_sign'


def pack(lo,hi,wl,wh):
    return {'interval':[str(lo),str(hi)],'lower_witness':encode(wl),'upper_witness':encode(wh)}


def verify(w,a,b,mono):
    # Independent reconstruction of both given marginal tables from a world.
    if sum(w.values())!=1 or any(v<0 or (mono and t[0]>t[1]) for t,v in w.items()):
        raise RuntimeError('invalid constructed world')
    for z,target in enumerate((a,b)):
        got=[sum(v for t,v in w.items() if cell(t,z)==j) for j in range(4)]
        if got!=target:raise RuntimeError('constructed world does not reproduce inputs')


class Edge:
    def __init__(self,u,v,cap,cost):
        self.u=u;self.v=v;self.cap=cap;self.cost=cost;self.rev=None


def add(edges,u,v,cap,cost):
    e=Edge(u,v,cap,cost);r=Edge(v,u,F(0),-cost);e.rev=r;r.rev=e
    edges.extend((e,r));return e


def distances(edges,source=None):
    # With implicit zero super-source when source is None, also certifies
    # absence of any negative residual cycle (including disconnected ones).
    d=[0]*10 if source is None else [None]*10
    if source is not None:d[source]=0
    for _ in range(9):
        changed=False
        for e in edges:
            if e.cap>0 and d[e.u] is not None:
                w=d[e.u]+e.cost
                if d[e.v] is None or w<d[e.v]:d[e.v]=w;changed=True
        if not changed:break
    for e in edges:
        if e.cap>0 and d[e.u] is not None and (d[e.v] is None or d[e.v]>d[e.u]+e.cost):
            raise RuntimeError('negative residual cycle or invalid shortest distances')
    return d


def optimize(a,b,types,cost):
    # Source 8 -> four z=0 cells -> four z=1 cells -> sink 9.
    # Parallel arcs retain distinct response types with the same observables.
    edges=[];arc={}
    for j,v in enumerate(a):add(edges,8,j,v,0)
    for j,v in enumerate(b):add(edges,j+4,9,v,0)
    for t in types:arc[t]=add(edges,cell(t,0),cell(t,1)+4,F(1),cost(t))
    sent=F(0)
    for _ in range(512):
        if sent==1:break
        d=distances(edges,8)
        if d[9] is None:
            left=[j for j in range(4) if d[j] is not None]
            right=[j for j in range(4) if d[j+4] is not None]
            lm=sum((a[j] for j in left),F(0));rm=sum((b[j] for j in right),F(0))
            if not lm>rm or any(cell(t,0) in left and cell(t,1) not in right for t in types):
                raise RuntimeError('invalid cut certificate')
            return {'status':'INCONSISTENT_MODEL','cut':{'left_cells':left,'right_cells':right,'left_mass':str(lm),'right_mass':str(rm)}}
        # Recover a simple shortest path using only tight residual edges;
        # BFS avoids predecessor cycles when several paths tie.
        prev={8:None};queue=deque([8])
        while queue and 9 not in prev:
            u=queue.popleft()
            for e in edges:
                if e.u==u and e.cap>0 and e.v not in prev and d[e.v]==d[u]+e.cost:
                    prev[e.v]=e;queue.append(e.v)
        if 9 not in prev:raise RuntimeError('shortest path witness missing')
        path=[];u=9
        while u!=8:
            e=prev[u];path.append(e);u=e.u
        amount=min(e.cap for e in path)
        if amount<=0:raise RuntimeError('nonpositive augmentation')
        for e in path:e.cap-=amount;e.rev.cap+=amount
        sent+=amount
    if sent!=1:return {'status':'SEARCH_LIMIT','reason':'augmentation cap; no bounds returned'}
    p=distances(edges)  # optimality certificate, no negative residual cycles
    if any(e.cap>0 and e.cost+p[e.u]-p[e.v]<0 for e in edges):raise RuntimeError('invalid cost certificate')
    world={t:e.rev.cap for t,e in arc.items() if e.rev.cap}
    value=sum((v*cost(t) for t,v in world.items()),F(0))
    return {'status':'OPTIMAL','world':world,'value':value,'potentials':p}


def summary(a,b,mono):
    dx=sum(b[2:])-sum(a[2:]);dy=b[1]+b[3]-a[1]-a[3]
    return {'first_stage':str(dx),'assignment_effect':str(dy),
            'wald_ratio':str(dy/dx) if dx else None,
            'late':str(dy/dx) if mono and dx>0 else None}


def iv(d):
    fields(d,('mode','arm0','arm1','monotone'))
    a,b=table(d['arm0']),table(d['arm1']);mono=d['monotone']
    need(type(mono) is bool,'monotone must be a JSON boolean')
    types=[t for t in TYPES if not mono or t[0]<=t[1]]
    result={}
    for name,obj in OBJECTIVES.items():
        lo=optimize(a,b,types,obj)
        if lo['status']!='OPTIMAL':return lo
        hi=optimize(a,b,types,lambda t:-obj(t))
        if hi['status']!='OPTIMAL':return hi
        for x in (lo,hi):verify(x['world'],a,b,mono)
        row=pack(lo['value'],-hi['value'],lo['world'],hi['world'])
        row['lower_potentials']=lo['potentials'];row['upper_potentials']=hi['potentials']
        result[name]=row
    return {'status':'EXACT_MODEL_BOUNDS','monotone':mono,'bounds':result,
            'ate_sign':sign(*map(F,result['ate']['interval'])),**summary(a,b,mono),
            'scope':'exact common-population arm laws; binary consistency, randomized/independent Z, exclusion, no interference; monotonicity only when selected; no sampling uncertainty'}


def observational(d):
    fields(d,('mode','joint'));p=table(d['joint'])
    worlds=[];values=[]
    for upper in (False,True):
        w={}
        for j,v in enumerate(p):
            x,y=divmod(j,2);t=(x,y if x==0 else int(not upper),y if x==1 else int(upper))
            w[t]=v
        worlds.append(w);values.append(sum(v*(t[2]-t[1]) for t,v in w.items()))
    m0=sum(p[:2]);m1=sum(p[2:]);lo,hi=values
    return {'status':'EXACT_MODEL_BOUNDS','ate':pack(lo,hi,*worlds),'ate_sign':sign(lo,hi),
            'association':str(p[3]/m1-p[1]/m0) if m0 and m1 else None,
            'scope':'binary consistency and no interference only; arbitrary joint assignment and potential outcomes; observational witness keys D,Y(0),Y(1)'}


def bridge(d):
    fields(d,('mode','arm0','arm1'),('never_y1','always_y0'))
    a,b=table(d['arm0']),table(d['arm1'])
    n=b[:2];al=a[2:];c0=[a[i]-b[i] for i in range(2)];c1=[b[i+2]-a[i+2] for i in range(2)]
    if min(c0+c1)<0:
        return {'status':'INCONSISTENT_MODEL','reason':'monotone IV requires nonnegative complier outcome cell masses','complier_y0':list(map(str,c0)),'complier_y1':list(map(str,c1))}
    N,A,C=sum(n),sum(al),sum(c0)
    if C!=sum(c1):raise RuntimeError('complier mass mismatch')
    need(N>0 or 'never_y1' not in d,'never-taker conditional mean undefined for zero mass')
    need(A>0 or 'always_y0' not in d,'always-taker conditional mean undefined for zero mass')
    nl,nu=interval(d.get('never_y1',[0,1]));alow,au=interval(d.get('always_y0',[0,1]))
    def world(vn,va):
        w={}
        def add_stratum(d0,d1,m0,m1,mass):
            if mass:
                for y0,y1 in product((0,1),repeat=2):w[d0,d1,y0,y1]=m0[y0]*m1[y1]/mass
        add_stratum(0,0,n,[N*(1-vn),N*vn],N)
        add_stratum(1,1,[A*(1-va),A*va],al,A)
        add_stratum(0,1,c0,c1,C)
        verify(w,a,b,True);return w
    const=c1[1]-c0[1]+al[1]-n[1]
    lo=const+N*nl-A*au;hi=const+N*nu-A*alow
    wl,wh=world(nl,au),world(nu,alow)
    if sum(v*OBJECTIVES['ate'](t) for t,v in wl.items())!=lo or sum(v*OBJECTIVES['ate'](t) for t,v in wh.items())!=hi:
        raise RuntimeError('bridge endpoint mismatch')
    return {'status':'EXACT_MODEL_BOUNDS','ate':pack(lo,hi,wl,wh),'ate_sign':sign(lo,hi),
            'stratum_mass':{'never':str(N),'always':str(A),'complier':str(C)},
            'known_term':str(const),'never_y1':list(map(str,(nl,nu))) if N else None,
            'always_y0':list(map(str,(alow,au))) if A else None,
            'width':str(hi-lo),**summary(a,b,True),
            'scope':'monotone binary IV model; additionally supplied bounds on original strata missing potential-outcome means are assumed valid and jointly admissible; no sampling or transport validation'}


def solve(d):
    need(type(d) is dict and type(d.get('mode')) is str,'declare mode')
    f={'iv':iv,'observational':observational,'monotone-bridge':bridge}.get(d['mode'])
    need(f is not None,'unknown mode');return f(d)


def unique(pairs):
    d={}
    for k,v in pairs:need(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');args=p.parse_args()
    try:
        if args.input:
            with Path(args.input).open('rb') as f:raw=f.read(MAX_INPUT+1)
        else:raw=sys.stdin.buffer.read(MAX_INPUT+1)
        need(len(raw)<=MAX_INPUT,'input exceeds 64 KiB')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),indent=2,allow_nan=False))
    except (ValueError,TypeError,OSError,RecursionError,OverflowError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
