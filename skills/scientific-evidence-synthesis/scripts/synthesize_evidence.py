#!/usr/bin/env python3
"""Exact bounded affine evidence synthesis; no statistical or causal inference by itself."""
import argparse
import itertools
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

MAX_BYTES=2*1024*1024
MAX_BASES=100000

class Limit(Exception):pass

def require(ok,msg):
    if not ok:raise ValueError(msg)

def fields(x,keys):require(type(x) is dict and set(x)==set(keys.split()),'expected fields: '+keys)
def rational(v):
    require(type(v) in (int,str) and len(str(v))<=48,'use a bounded exact integer/fraction/plain decimal')
    require(re.fullmatch(r'-?[0-9]{1,13}(?:/[0-9]{1,9}|\.[0-9]{1,9})?',str(v)) is not None,'invalid rational syntax')
    try:q=F(v)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid finite rational') from None
    require(abs(q.numerator)<=10**12 and q.denominator<=10**6,'rational outside bounds')
    return q

def ident(s):
    require(type(s) is str and s.strip()==s and 0<len(s)<=128,'invalid identifier')
    return s

def basis(s):require(type(s) is str and bool(s.strip()) and len(s)<=2048,'supply source/premise basis')
def rows(x,maximum,minimum=0):
    require(type(x) is list and minimum<=len(x)<=maximum,'invalid list length')
    require(all(type(r) is dict and 'id' in r for r in x),'row id required')
    ids=[ident(r['id']) for r in x];require(len(set(ids))==len(ids),'duplicate id')
    return x

def interval(r):
    lo,hi=rational(r['lower']),rational(r['upper']);require(lo<=hi,'reversed interval');return lo,hi

def vector(x,n):
    require(type(x) is list and len(x)==n,'coefficient dimension mismatch');return tuple(map(rational,x))

def dot(a,x):return sum((u*v for u,v in zip(a,x)),F(0))
def strings(x):return [str(v) for v in x]
def neg(a):return tuple(-x for x in a)

def prepare(m):
    fields(m,'variables evidence targets candidates ablate')
    vs=rows(m['variables'],4,1);n=len(vs)
    require(type(m['ablate']) is bool,'ablate must be boolean')
    box=[]
    for i,r in enumerate(vs):
        fields(r,'id lower upper');lo,hi=interval(r);a=tuple(F(j==i) for j in range(n));box.extend([(a,hi),(neg(a),-lo)])
    es=[]
    for r in rows(m['evidence'],12):
        fields(r,'id coefficients lower upper basis');basis(r['basis']);a=vector(r['coefficients'],n);lo,hi=interval(r)
        es.append((r['id'],[(a,hi),(neg(a),-lo)]))
    ts=[]
    for r in rows(m['targets'],6,1):
        fields(r,'id coefficients');ts.append((r['id'],vector(r['coefficients'],n)))
    cs=[]
    for r in rows(m['candidates'],8):
        fields(r,'id coefficients error basis');basis(r['basis']);err=rational(r['error']);require(err>=0,'negative error')
        cs.append((r['id'],vector(r['coefficients'],n),err))
    return [r['id'] for r in vs],box,es,ts,cs


def linear_system(eq,n):
    a=[list(row)+[b] for row,b in eq]
    for j in range(n):
        k=next((i for i in range(j,n) if a[i][j]),None)
        if k is None:return None
        a[j],a[k]=a[k],a[j];p=a[j][j];a[j]=[v/p for v in a[j]]
        for i in range(n):
            if i!=j and a[i][j]:
                p=a[i][j];a[i]=[u-p*v for u,v in zip(a[i],a[j])]
    return tuple(r[-1] for r in a)

class Enumerator:
    def __init__(self,n,box,max_bases):self.n=n;self.box=box;self.max=max_bases;self.used=0
    def vertices(self,es):
        # Same row with different bounds: keep the strongest halfspace. Zero rows are decided directly.
        tight={}
        for a,b in itertools.chain(self.box,*(cs for _,cs in es)):
            if not any(a):
                if b<0:return []
                continue
            tight[a]=min(b,tight.get(a,b))
        hs=list(tight.items());count=math.comb(len(hs),self.n)
        if count>self.max-self.used:raise Limit('basis enumeration budget')
        self.used+=count;vertices=set()
        for eq in itertools.combinations(hs,self.n):
            x=linear_system(eq,self.n)
            if x is not None and x not in vertices and all(dot(a,x)<=b for a,b in hs):vertices.add(x)
        return sorted(vertices)


def extremes(vs,t):
    lo=min(vs,key=lambda x:dot(t,x));hi=max(vs,key=lambda x:dot(t,x));l,u=dot(t,lo),dot(t,hi)
    return {'interval':[str(l),str(u)],'width':str(u-l),'lower_world':strings(lo),'upper_world':strings(hi)}


def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
def hull(points):
    """Monotone chain; vertices of convex hull, collinear interiors removed."""
    ps=sorted(set(points))
    if len(ps)<=1:return ps
    def chain(seq):
        h=[]
        for p in seq:
            while len(h)>=2 and cross(h[-2],h[-1],p)<=0:h.pop()
            h.append(p)
        return h
    return chain(ps)[:-1]+chain(reversed(ps))[:-1]


def design(vs,t,w,err):
    # Project the full compatible polytope plus bounded measurement noise onto (reading,target).
    # Retain a lift of every projected vertex to a compatible parameter world.
    lifts={}
    for x in vs:
        for z in (-err,err):lifts.setdefault((dot(w,x)+z,dot(t,x)),x)
    hp=hull(lifts);best=None
    edges=list(zip(hp,hp[1:]+hp[:1]))
    for r in sorted({p[0] for p in hp}):
        points=[(p[1],lifts[p]) for p in hp if p[0]==r]
        for p,q in edges:
            if min(p[0],q[0])<r<max(p[0],q[0]):
                a=(r-p[0])/(q[0]-p[0]);points.append((p[1]+a*(q[1]-p[1]),tuple(x+a*(y-x) for x,y in zip(lifts[p],lifts[q]))))
        lo=min(points,key=lambda z:z[0]);hi=max(points,key=lambda z:z[0]);width=hi[0]-lo[0]
        if best is None or width>best[0]:best=(width,r,lo,hi)
    width,r,lo,hi=best
    return {'worst_remaining_width':str(width),'reading_domain':[str(min(p[0] for p in hp)),str(max(p[0] for p in hp))],
            'witness':{'reading':str(r),'target_interval':[str(lo[0]),str(hi[0])],'lower_world':strings(lo[1]),'upper_world':strings(hi[1]),'errors':[str(r-dot(w,lo[1])),str(r-dot(w,hi[1]))]},'projection_hull':[[str(a),str(b)] for a,b in hp]}


def solve(m,max_bases=MAX_BASES):
    require(type(max_bases) is int and 0<=max_bases<=MAX_BASES,'invalid enumeration budget')
    ids,box,es,ts,cs=prepare(m);en=Enumerator(len(ids),box,max_bases)
    common={'variables':ids,'scope':'bounded affine compatible-world model; all evidence bounds and shared-variable/transport premises must be independently justified; no automatic statistical, causal or field claim'}
    try:
        vs=en.vertices(es)
        if not vs:
            core=list(es)
            for row in es:
                if row in core:
                    rem=[r for r in core if r!=row]
                    if not en.vertices(rem):core=rem
            witnesses={}
            for row in core:
                vv=en.vertices([r for r in core if r!=row]);assert vv;witnesses[row[0]]=strings(vv[0])
            return {**common,'status':'INCONSISTENT_MODEL','basis_count':en.used,'conflict':{'evidence_ids':[r[0] for r in core],'deletion_witnesses':witnesses,'meaning':'inclusion-minimal conflicting evidence subset relative to fixed variable box; not proof of faulty source or minimum-cardinality core'}}
        result={id:extremes(vs,t) for id,t in ts}
        for id,t in ts:
            rr=result[id];rr['candidates']={}
            for name,w,err in cs:
                dr=design(vs,t,w,err);dr['guaranteed_width_reduction']=str(F(rr['width'])-F(dr['worst_remaining_width']));rr['candidates'][name]=dr
            if m['ablate']:rr['remove_one']={}
        if m['ablate']:
            for name,_ in es:
                vv=en.vertices([r for r in es if r[0]!=name]);assert vv
                for id,t in ts:
                    rr=extremes(vv,t);rr['width_increase']=str(F(rr['width'])-F(result[id]['width']));result[id]['remove_one'][name]=rr
        return {**common,'status':'EXACT_CONDITIONAL_BOUNDS','basis_count':en.used,'vertices':len(vs),'targets':result}
    except Limit as e:
        return {**common,'status':'SEARCH_LIMIT','reason':str(e),'basis_count':en.used}


def unique(pairs):
    r={}
    for k,v in pairs:require(k not in r,'duplicate JSON key');r[k]=v
    return r

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');p.add_argument('--max-bases',type=int,default=MAX_BASES);a=p.parse_args()
    try:
        if a.input:
            with Path(a.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input size limit')
        m=json.loads(raw,object_pairs_hook=unique)
        print(json.dumps(solve(m,a.max_bases),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError,OverflowError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
