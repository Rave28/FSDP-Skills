#!/usr/bin/env python3
"""Exact benign conservative compartment routing; no real-world calibration."""
from fractions import Fraction as F
from sympy import Matrix,Rational
from exact_io import arr,vec,integer,keys,cli,q

def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def mv(M,x):return [dot(r,x) for r in M]
def add(a,b):return [x+y for x,y in zip(a,b)]
def div(a,b):return a/b if b else None

def model(d):
    R=arr(d['retention']);n=integer(len(R),1,8)
    R=[vec(r,n,True) for r in R]; e=vec(d['export'],n,True); l=vec(d['loss'],n,True)
    for j in range(n):
        if sum(R[i][j] for i in range(n))+e[j]+l[j]!=1: raise ValueError('each origin column plus export and loss must sum to one')
    return R,e,l,n

def trace(M,initial,inputs):
    R,e,l,n=M;x=initial;stocks=[x];exports=[];losses=[];err=[];initial_total=sum(x);added=F(0)
    for u in inputs:
        y=add(x,u);added+=sum(u); ex=dot(e,y);lo=dot(l,y);x=mv(R,y)
        exports.append(ex);losses.append(lo);stocks.append(x)
        err.append(initial_total+added-sum(x)-sum(exports)-sum(losses))
    return {'stocks':stocks,'exports':exports,'losses':losses,'conservation_residuals':err}

def series(d):
    keys(d,['mode','retention','export','loss','initial_water','initial_material','water_inputs','material_inputs'])
    M=model(d); n=M[3]
    W=arr(d['water_inputs']);T=integer(len(W),1,40);L=arr(d['material_inputs'],T)
    w=vec(d['initial_water'],n,True);m=vec(d['initial_material'],n,True)
    W=[vec(v,n,True) for v in W];L=[vec(v,n,True) for v in L]
    a=trace(M,w,W);b=trace(M,m,L)
    # Same well-mixed fractional routing applies to solvent and inert material.
    for ws,ms in zip(a['stocks'],b['stocks']):
        if any(v==0 and z>0 for v,z in zip(ws,ms)):raise ValueError('positive dissolved material in zero-water stock')
    for ws,ms,wi,mi in zip(a['stocks'],b['stocks'],W,L):
        if any(v==0 and z>0 for v,z in zip(add(ws,wi),add(ms,mi))):raise ValueError('positive dissolved material before routing in dry compartment')
    return {'status':'EXACT_CONSERVATIVE_LEDGER','water':a,'material':b,
        'export_concentrations':[div(z,v) for v,z in zip(a['exports'],b['exports'])],
        'cumulative_export_water':sum(a['exports']),'cumulative_export_material':sum(b['exports']),
        'flow_weighted_export_concentration':div(sum(b['exports']),sum(a['exports'])),
        'scope':'Known simultaneous fractional routing, added before transport, perfectly mixed inert material; loss/export remove same fractions of each quantity.'}

def response(d):
    keys(d,['mode','retention','export','loss','steps','sources','nominal','observations','target'],['observed'])
    M=model(d);n=M[3];T=integer(d['steps'],1,40);src=arr(d['sources']);p=integer(len(src),1,16)
    pulses=[];ids=set()
    for s in src:
        keys(s,['step','node']);t=integer(s['step'],-1,T-1);j=integer(s['node'],0,n-1)
        if (t,j) in ids:raise ValueError('duplicate source pulse')
        ids.add((t,j));z=[F(0)]*n;u=[[F(0)]*n for _ in range(T)]
        if t==-1:z[j]=F(1)
        else:u[t][j]=F(1)
        pulses.append(trace(M,z,u))
    nominal=vec(d['nominal'],p,True)
    if any(v<=0 for v in nominal):raise ValueError('response mode requires a strictly positive feasible nominal source vector')
    def read(r):
        kind=r.get('kind') if type(r) is dict else None
        if kind=='stock':
            keys(r,['kind','step','node']);t=integer(r['step'],0,T);j=integer(r['node'],0,n-1)
            return [z['stocks'][t][j] for z in pulses]
        if kind in ('export','loss','cumulative_export'):
            keys(r,['kind','step']);t=integer(r['step'],0,T-1)
            if kind=='cumulative_export':return [sum(z['exports'][:t+1]) for z in pulses]
            return [z['exports' if kind=='export' else 'losses'][t] for z in pulses]
        raise ValueError('unknown observation kind')
    observations=arr(d['observations']);
    if len(observations)>40:raise ValueError('too many observations')
    A=[read(r) for r in observations];c=read(d['target']);y=[dot(r,nominal) for r in A]
    if 'observed' in d and vec(d['observed'],len(A))!=y:raise ValueError('supplied nominal is not compatible with supplied observation')
    def sm(x):return Rational(x.numerator,x.denominator)
    def fr(x):return F(int(x.p),int(x.q))
    X=Matrix([[sm(v) for v in row] for row in A]) if A else Matrix.zeros(0,p);C=Matrix([[sm(v) for v in c]])
    out={'response_rows':A,'target_row':c,'observation_values':y,'nominal_target':dot(c,nominal),
         'observation_status':'SUPPLIED_EXACT_VALUES' if 'observed' in d else 'SYNTHETIC_NOMINAL_SCENARIO',
         'scope':'Known routing and fixed listed pulse locations/times; no unknown loss law or continuous hydraulics.'}
    if X.col_join(C).rank()==X.rank():
        if not A: decoder=[]
        else:
            sol,params=X.T.gauss_jordan_solve(C.T)
            decoder=[fr(v.subs({s:0 for s in params})) for v in sol]
        assert [sum(decoder[i]*A[i][j] for i in range(len(A))) for j in range(p)]==c
        out.update(status='IDENTIFIED_LINEAR_TARGET',decoder=decoder,target_value=dot(decoder,y));return out
    v=next([fr(a) for a in b] for b in X.nullspace() if (C*b)[0]!=0)
    eps=min(nominal[j]/(2*abs(v[j])) for j in range(p) if v[j]!=0)
    lo=[x-eps*z for x,z in zip(nominal,v)];hi=[x+eps*z for x,z in zip(nominal,v)]
    assert all(z>=0 for z in lo+hi) and [dot(r,lo) for r in A]==[dot(r,hi) for r in A]==y and dot(c,lo)!=dot(c,hi)
    out.update(status='NONIDENTIFIED_WITH_NONNEGATIVE_WITNESSES',rival_sources=[lo,hi],rival_targets=[dot(c,lo),dot(c,hi)])
    return out

def run(d):
    if d.get('mode')=='ledger':return series(d)
    if d.get('mode')=='response':return response(d)
    raise ValueError('unknown mode')
if __name__=='__main__':cli(run)
