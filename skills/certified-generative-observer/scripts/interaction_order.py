#!/usr/bin/env python3
"""Exact interaction order for small fixed SPD rank-one update models."""
from fractions import Fraction as F
from collections import deque
import json, re, sys
from pathlib import Path


def loads(text):
    if len(text.encode()) > 1048576: raise ValueError('input exceeds 1 MiB')
    def pairs(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError('duplicate key: '+k)
            out[k]=v
        return out
    return json.loads(text,object_pairs_hook=pairs)


def num(x):
    if type(x) is int: r=F(x)
    elif type(x) is str and len(x)<=64 and re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',x):
        try: r=F(x)
        except (ZeroDivisionError,ValueError) as e: raise ValueError('invalid rational') from e
    else: raise ValueError('expected exact integer or rational string')
    if abs(r.numerator)>10**9 or r.denominator>10**9: raise ValueError('input rational exceeds limit')
    return r


def vec(x,n):
    if not isinstance(x,list) or len(x)!=n: raise ValueError('wrong vector length')
    return [num(y) for y in x]


def dot(x,y): return sum((a*b for a,b in zip(x,y)),F(0))

def mv(A,x): return [dot(row,x) for row in A]


def solve(A,Y):
    """Solve SPD A against list of RHS columns, exact elimination with positive pivots."""
    n=len(A); k=len(Y)
    M=[list(row)+[Y[j][i] for j in range(k)] for i,row in enumerate(A)]
    for i in range(n):
        pivot=M[i][i]
        if pivot<=0: raise ValueError('matrix must be SPD')
        for j in range(i+1,n):
            f=M[j][i]/pivot
            if f:
                for t in range(i+1,n+k): M[j][t]-=f*M[i][t]
            M[j][i]=F(0)
    X=[[F(0)]*n for _ in Y]
    for j in range(k):
        for i in reversed(range(n)):
            X[j][i]=(M[i][n+j]-dot(M[i][i+1:n],X[j][i+1:]))/M[i][i]
    return X


def prepare(d):
    if not isinstance(d,dict) or not {'A','columns','p','c'}<=set(d) or set(d)-{'A','columns','p','c','protected','tied_weights','witness_strengths'}: raise ValueError('invalid model fields')
    if not isinstance(d['A'],list) or not 1<=len(d['A'])<=20: raise ValueError('matrix dimension must be 1..20')
    n=len(d['A']); A=[vec(row,n) for row in d['A']]
    if any(A[i][j]!=A[j][i] for i in range(n) for j in range(i)): raise ValueError('A must be symmetric')
    if not isinstance(d['columns'],list) or len(d['columns'])>24: raise ValueError('at most 24 update columns')
    B=[vec(b,n) for b in d['columns']]; m=len(B); p=vec(d['p'],n); c=vec(d['c'],n)
    protected=d.get('protected',[])
    if not isinstance(protected,list) or any(type(i) is not int or not 0<=i<m for i in protected) or len(set(protected))!=len(protected): raise ValueError('invalid protected indices')
    weights=vec(d.get('tied_weights',[1]*m),m); strengths=vec(d.get('witness_strengths',[1]*m),m)
    if any(x<=0 for x in weights+strengths): raise ValueError('weights and witness strengths must be positive')
    x,z,*V=solve(A,[p,c]+B)
    R=[[dot(b,y) for y in V] for b in B]; u=[dot(b,x) for b in B]; v=[dot(b,z) for b in B]
    return A,B,p,c,R,u,v,weights,strengths,set(protected),dot(c,x)


def path(R,u,v,removed=()):
    bad=set(removed); targets={i for i,a in enumerate(v) if a and i not in bad}; parents={i:None for i,a in enumerate(u) if a and i not in bad}; q=deque(parents)
    while q:
        i=q.popleft()
        if i in targets:
            out=[i]
            while parents[out[-1]] is not None: out.append(parents[out[-1]])
            return out[::-1]
        for j,a in enumerate(R[i]):
            if j!=i and a and j not in bad and j not in parents: parents[j]=i;q.append(j)
    return None


def separator(R,u,v,protected):
    """Minimum number of optional columns to suppress by integral node-split min-cut."""
    m=len(R); s=2*m; t=s+1; N=t+1; M=m+1
    cap=[[0]*N for _ in range(N)]
    for i in range(m):
        cap[2*i][2*i+1]=M if i in protected else 1
        if u[i]: cap[s][2*i]=M
        if v[i]: cap[2*i+1][t]=M
        for j in range(m):
            if i!=j and R[i][j]: cap[2*i+1][2*j]=M
    flow=0
    while True:
        par={s:None}; q=deque([s])
        while q and t not in par:
            i=q.popleft()
            for j,a in enumerate(cap[i]):
                if a>0 and j not in par: par[j]=i;q.append(j)
        if t not in par:
            cut=[i for i in range(m) if 2*i in par and 2*i+1 not in par]
            if flow>=M: return None,None
            if len(cut)!=flow or any(i in protected for i in cut) or path(R,u,v,cut) is not None: raise ArithmeticError('invalid cut witness')
            return flow,cut
        j=t; f=M
        while j!=s: i=par[j]; f=min(f,cap[i][j]);j=i
        j=t
        while j!=s: i=par[j];cap[i][j]-=f;cap[j][i]+=f;j=i
        flow+=f
        if flow>=M: return None,None


def delta_reduced(R,u,v,g):
    S=[i for i,a in enumerate(g) if a]
    if not S: return F(0)
    M=[[R[i][j]+(1/g[i] if i==j else 0) for j in S] for i in S]
    y=solve(M,[[u[i] for i in S]])[0]
    return -dot([v[i] for i in S],y)


def tied(R,u,v,w):
    # v^T W(RW)^ell u, 0 <= ell < m. Cayley-Hamilton certifies all later terms.
    x=list(u); moments=[]; order=None; leading=None
    for k in range(1,len(R)+1):
        y=[a*b for a,b in zip(w,x)]; a=(-1)**k*dot(v,y); moments.append(a)
        if a and order is None: order=k;leading=a
        x=mv(R,y)
    return order,leading,moments


def evaluate(d,g):
    _,_,_,_,R,u,v,_,_,_,_=prepare(d); g=vec(g,len(R))
    if any(a<0 for a in g): raise ValueError('strengths must be nonnegative')
    return delta_reduced(R,u,v,g)


def analyze(d):
    A,B,p,c,R,u,v,w,gs,protected,base=prepare(d); P=path(R,u,v); m=len(R)
    k=None if P is None else len(P); g=[gs[i] if P is not None and i in P else F(0) for i in range(m)]
    diff=delta_reduced(R,u,v,g); coeff=None
    if P is not None:
        coeff=(-1)**k*u[P[0]]*v[P[-1]]
        for i,j in zip(P,P[1:]): coeff*=R[i][j]
        if not diff or not coeff or diff*coeff<=0: raise ArithmeticError('path witness inconsistent')
    cut,cut_nodes=separator(R,u,v,protected)
    to,tc,mom=tied(R,u,v,w)
    return {'baseline':str(base),'R':[[str(a) for a in row] for row in R],'u':list(map(str,u)),'v':list(map(str,v)), 'order':k,'path':P,'witness_strengths':list(map(str,g)), 'witness_delta':str(diff), 'leading_path_coefficient':None if coeff is None else str(coeff),'separator_size':cut,'separator':cut_nodes,'tied_order':to,'tied_leading_coefficient':None if tc is None else str(tc),'tied_coefficients_through_m':list(map(str,mom)),'scope':'Exact fixed SPD, independent nonnegative rank-one strengths; tied result only for declared weights; not physical or model-benefit evidence'}


def main():
    try:
        raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)==2 else sys.stdin.buffer.read(1048577) if len(sys.argv)==1 else None
        if raw is None or len(raw)>1048576: raise ValueError('supply one JSON path or stdin <=1 MiB')
        print(json.dumps(analyze(loads(raw.decode('utf-8'))),indent=2));return 0
    except (ValueError,ArithmeticError,OSError,UnicodeError) as e:
        print('INVALID_OR_UNRESOLVED: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
