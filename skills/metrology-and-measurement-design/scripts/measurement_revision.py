"""Exact small-model continuous revision certificates; standard library only.

A z <= b with fixed A. Guard multipliers are normalized nonnegative Farkas
certificates. A positive margin excludes the declared feasible set, not an
unadmitted physical model. No network, settings writes or instrument access.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from dataclasses import dataclass

class SearchLimit(RuntimeError):
    pass

def q(x):
    if isinstance(x,bool) or not isinstance(x,(int,str,F)):
        raise ValueError('use exact integers or rational strings')
    return F(x)

def vector(xs,n=None):
    v=tuple(map(q,xs))
    if n is not None and len(v)!=n:raise ValueError('vector dimension mismatch')
    return v

def matrix(rows,n=None):
    m=tuple(vector(r) for r in rows)
    if not m or (n is not None and len(m)!=n) or any(len(r)!=len(m[0]) for r in m):
        raise ValueError('nonempty rectangular matrix required')
    return m

def dot(a,b):
    return sum((x*y for x,y in zip(a,b)),F(0))

def independent_solution(columns,rhs):
    # Overdetermined independent-column equality solve (exact elimination).
    n,k=len(rhs),len(columns)
    a=[[columns[j][i] for j in range(k)]+[rhs[i]] for i in range(n)]
    for j in range(k):
        p=next((i for i in range(j,n) if a[i][j]),None)
        if p is None:return None
        a[j],a[p]=a[p],a[j]
        v=a[j][j];a[j]=[x/v for x in a[j]]
        for i in range(n):
            if i!=j and a[i][j]:
                v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[j])]
    if any(not any(r[:k]) and r[k] for r in a):return None
    return tuple(a[j][k] for j in range(k))

def normalized_guards(A,max_candidates):
    # lambda >= 0, A^T lambda=0, sum lambda=1. Enumerate BFS supports.
    if not A:return ()
    m,d=len(A),len(A[0]);k=min(m,d+1)
    if sum(comb(m,i) for i in range(1,k+1))>max_candidates:
        raise SearchLimit('support enumeration exceeds declared bound')
    cols=[r+(F(1),) for r in A]; rhs=(F(0),)*d+(F(1),)
    out=set()
    for size in range(1,k+1):
        for ids in combinations(range(m),size):
            ans=independent_solution([cols[i] for i in ids],rhs)
            if ans is None or any(x<=0 for x in ans):continue
            v=[F(0)]*m
            for i,x in zip(ids,ans):v[i]=x
            out.add(tuple(v))
    return tuple(sorted(out))

@dataclass(frozen=True,init=False)
class GuardSystem:
    A: tuple
    guards: tuple
    def __init__(self,A,max_candidates=200000):
        A=matrix(A)
        object.__setattr__(self,'A',A)
        object.__setattr__(self,'guards',normalized_guards(A,max_candidates))
    def state(self,b):return GuardState(self,b)
    def extend_columns(self,extra,max_candidates=200000):
        """Add unrestricted nuisance variables; derive from old convex hull.

        Same rows, new columns only. The mapped family spans the new
        normalized certificate polytope, but can contain nonvertices.
        """
        E=matrix(extra,len(self.A)); A=tuple(a+e for a,e in zip(self.A,E))
        G=self.guards
        if G:
            cols=tuple(zip(*E))
            projected=tuple(tuple(dot(v,c) for c in cols) for v in G)
            mixes=normalized_guards(projected,max_candidates)
            guards=tuple(sorted({tuple(dot(alpha,c) for c in zip(*G)) for alpha in mixes}))
        else:guards=()
        for v in guards:
            if sum(v)!=1 or min(v)<0 or any(dot(v,c) for c in zip(*A)):
                raise AssertionError('invalid mapped guard')
        result=object.__new__(GuardSystem)
        object.__setattr__(result,'A',A);object.__setattr__(result,'guards',guards)
        return result

class GuardState:
    def __init__(self,system,b):
        self.system=system;self.b=vector(b,len(system.A))
        self._margins=[-dot(v,self.b) for v in system.guards]
        self._index=tuple(tuple(i for i,v in enumerate(system.guards) if v[j]) for j in range(len(self.b)))
        self.last_touched=len(self._margins)
    @property
    def margins(self):return tuple(self._margins)
    @property
    def witnesses(self):return tuple(v for v,m in zip(self.system.guards,self._margins) if m>0)
    @property
    def excluded(self):return any(m>0 for m in self._margins)
    def tightening_threshold(self,direction):
        """For b(t)=b-t*direction, t>=0, return (infimum, strict) or None.

        The caller must separately restrict t to physically admitted values.
        True means t must strictly exceed the infimum, not just attain it.
        """
        d=vector(direction,len(self.b))
        if any(v<0 for v in d):raise ValueError('not a nonnegative tightening direction')
        if self.excluded:return F(0),False
        thresholds=[]
        for w,m in zip(self.system.guards,self._margins):
            rate=dot(w,d)
            if rate>0:thresholds.append(-m/rate)
        return (min(thresholds),True) if thresholds else None
    def revise(self,b):
        b=vector(b,len(self.b)); touched=set()
        for j,(old,new) in enumerate(zip(self.b,b)):
            if old==new:continue
            for i in self._index[j]:
                self._margins[i]-=self.system.guards[i][j]*(new-old);touched.add(i)
        self.b=b;self.last_touched=len(touched)

@dataclass(frozen=True,init=False)
class Measurement:
    p: tuple
    B: tuple
    H: tuple
    systems: tuple
    def __init__(self,p,B,H=None,max_candidates=200000):
        p=vector(p);n=len(p)
        if not n or not any(p) or any(s not in (-1,0,1) for s in p):
            raise ValueError('at least one active known polarity required')
        B=matrix(B,n);H=matrix(H if H is not None else [()]*n,n)
        object.__setattr__(self,'p',p);object.__setattr__(self,'B',B);object.__setattr__(self,'H',H)
        systems=tuple(GuardSystem(self._rows(sign),max_candidates) for sign in (1,-1))
        object.__setattr__(self,'systems',systems)
    def _sign_rows(self,sign):
        return [(i,s) for i,p in enumerate(self.p) for s in ((sign*p,) if p else (1,-1))]
    def _rows(self,sign):
        d=len(self.B[0]);h=len(self.H[0]);rows=[]
        for i,s in self._sign_rows(sign):rows.append(tuple(-s*x for x in self.B[i]+self.H[i]))
        for j in range(h):
            for s in (1,-1):rows.append((F(0),)*d+tuple(F(s if k==j else 0) for k in range(h)))
        return rows
    def rhs(self,y,r,rho=()):
        y=vector(y,len(self.p));r=vector(r,len(self.p));rho=vector(rho,len(self.H[0]))
        if any(x<0 for x in r+rho):raise ValueError('negative error radius')
        return tuple(tuple(r[i]-s*y[i] for i,s in self._sign_rows(sign))+tuple(v for v in rho for _ in (1,-1)) for sign in (1,-1))
    def state(self,y,r,rho=()):return MeasurementState(self,y,r,rho)

class MeasurementState:
    def __init__(self,design,y,r,rho):
        self.design=design
        self.positive,self.negative=(g.state(b) for g,b in zip(design.systems,design.rhs(y,r,rho)))
    @property
    def classification(self):
        a,b=self.positive.excluded,self.negative.excluded
        if a and b:return 'INCONSISTENT_RELAXATION'
        if a:return 'POSITIVE_CONDITIONAL'
        if b:return 'NEGATIVE_CONDITIONAL'
        return 'UNRESOLVED'
    def revise(self,y,r,rho=()):
        a,b=self.design.rhs(y,r,rho)
        self.positive.revise(a);self.negative.revise(b)

def envelope(upper_gain,input_radius,output_radius):
    """Valid outer box only: do not infer the bounds from component labels."""
    U=vector(upper_gain);D=vector(input_radius,len(U));e=vector(output_radius,len(U))
    if any(x<=0 for x in U) or any(x<0 for x in D+e):raise ValueError('invalid radius/gain bound')
    return tuple(u*d+v for u,d,v in zip(U,D,e))
