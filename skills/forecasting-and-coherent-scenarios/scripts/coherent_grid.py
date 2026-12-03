#!/usr/bin/env python3
"""Exact verification of small finite forecast-law LP witnesses. SciPy proposes only."""
from fractions import Fraction as F
from itertools import product
import json, sys
MAX_N = 16

def rat(x):
    if isinstance(x, bool) or not isinstance(x,(str,int)):
        raise ValueError('use exact integer or rational string, not float/bool')
    v=F(x)
    if abs(v.numerator)>10**15 or v.denominator>10**15:
        raise ValueError('input rational exceeds size limit')
    return v

def system(m,n,difference=False,weighted=None):
    coords=list(product(range(m),range(n)))
    groups=[('x',list(range(m)),lambda i,j:i),('y',list(range(n)),lambda i,j:j),('sum',list(range(m+n-1)),lambda i,j:i+j)]
    if difference: groups.append(('difference',list(range(-(n-1),m)),lambda i,j:i-j))
    if weighted is not None: groups.append(('weighted',list(range(m+weighted*(n-1))),lambda i,j:i+weighted*j))
    A=[]; labels=[]
    for name,values,key in groups:
        for v in values:
            A.append([int(key(*ij)==v) for ij in coords]);labels.append((name,v))
    return A,labels,coords

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def columns(A):return list(zip(*A))
def law(A,p):return [dot(a,p) for a in A]

def reconstruct(A,b,x):
    """Attempt exact primal recovery. Never treat numerical tolerance as exact."""
    p=[F(float(v)).limit_denominator(10**9) for v in x]
    if min(p)>=0 and law(A,p)==b:return p
    import sympy as sp
    ids=[i for i,v in enumerate(x) if v>1e-10]
    if not ids:return None
    sub=sp.Matrix([[a[i] for i in ids] for a in A]); rhs=sp.Matrix([sp.Rational(v.numerator,v.denominator) for v in b])
    try:
        sol,params=sub.gauss_jordan_solve(rhs)
    except ValueError:return None
    if params.rows:return None
    p=[F(0)]*len(x)
    for i,v in zip(ids,sol):p[i]=F(int(v.p),int(v.q))
    return p if min(p)>=0 and law(A,p)==b else None

def maximize(A,b,c):
    import numpy as np
    from scipy.optimize import linprog
    a=np.array(A,dtype=float); rhs=np.array(b,dtype=float); obj=np.array(c,dtype=float)
    r=linprog(-obj,A_eq=a,b_eq=rhs,bounds=(0,None),method='highs')
    if not r.success:
        # Separating certificate: A^T y >= 0, b^T y < 0. Correct
        # floating proposal by adding constant to X-row potentials.
        s=linprog(rhs,A_ub=-a.T,b_ub=np.zeros(len(c)),bounds=(-1,1),method='highs')
        if s.success:
            y=[F(float(v)).limit_denominator(10**9) for v in s.x]
            d=max(F(0),-min(dot(col,y) for col in columns(A)))
            # Find the first partition of columns (X rows).
            cover=[0]*len(c); k=0
            while not all(v==1 for v in cover):
                if k>=len(A):raise RuntimeError('partition missing')
                cover=[u+v for u,v in zip(cover,A[k])];k+=1
                if any(v>1 for v in cover):raise RuntimeError('partition overlap')
            for j in range(k):y[j]+=d
            if min(dot(col,y) for col in columns(A))>=0 and dot(b,y)<0:
                return {'status':'EXACT_INFEASIBLE','farkas':y,'separation':dot(b,y)}
        return {'status':'UNRESOLVED','solver_message':r.message}
    p=reconstruct(A,b,r.x)
    y=[F(float(-v)).limit_denominator(10**9) for v in r.eqlin.marginals]
    correction=max(cj-dot(col,y) for cj,col in zip(c,columns(A)))
    # Every feasible p is a probability law. A common residual correction
    # remains valid even if the floating solver returned an imperfect dual.
    outer=dot(b,y)+correction
    result={'status':'OUTER_ONLY' if p is None else 'CERTIFIED_INTERVAL','outer_upper':outer,'dual':y,'residual_correction':correction}
    if p is not None:
        inner=dot(c,p)
        if inner>outer:raise RuntimeError('certificate contradiction')
        result.update(witness=p,witness_value=inner,gap=outer-inner)
        if inner==outer:result['status']='EXACT_SHARP'
    return result

def parse(data):
    if not isinstance(data,dict):raise ValueError('object required')
    allowed={'x','y','sum','difference','weighted','weight','event','payoff'}
    if set(data)-allowed:raise ValueError('unknown field')
    if not isinstance(data.get('x'),list) or not isinstance(data.get('y'),list):raise ValueError('x,y lists required')
    m,n=len(data['x']),len(data['y'])
    if not (2<=m<=MAX_N and 2<=n<=MAX_N):raise ValueError('grid dimensions 2..16')
    wt=data.get('weight')
    if ('weighted' in data)!=('weight' in data):raise ValueError('weighted and weight must occur together')
    if 'weight' in data and (type(wt)!=int or not 2<=wt<=16):raise ValueError('weight integer 2..16')
    A,labels,coords=system(m,n,'difference' in data,wt)
    b=[]
    for name in dict.fromkeys(nm for nm,_ in labels):
        vals=data.get(name)
        if not isinstance(vals,list) or len(vals)!=sum(nm==name for nm,_ in labels):raise ValueError('bad '+name+' law length')
        r=list(map(rat,vals))
        if min(r)<0 or sum(r)!=1:raise ValueError(name+' law must be normalized nonnegative')
        b+=r
    if ('event' in data)==('payoff' in data):raise ValueError('supply exactly one event or payoff')
    if 'event' in data:
        ev=data['event']
        if not isinstance(ev,list) or any(not isinstance(v,list) or len(v)!=2 or any(type(w)!=int for w in v) or tuple(v) not in coords for v in ev):raise ValueError('event coordinates invalid')
        ids=list(map(tuple,ev))
        if len(set(ids))!=len(ids):raise ValueError('duplicate event coordinates')
        c=[F(int(ij in ids)) for ij in coords]
    else:
        z=data['payoff']
        if not isinstance(z,list) or len(z)!=m or any(not isinstance(row,list) or len(row)!=n for row in z):raise ValueError('payoff dimensions invalid')
        c=[rat(v) for row in z for v in row]
    return A,b,c,labels,coords

def solve(data):
    A,b,c,labels,coords=parse(data)
    hi=maximize(A,b,c)
    if hi['status'] in ('EXACT_INFEASIBLE','UNRESOLVED'):return {'status':hi['status'],'upper':hi,'constraint_labels':labels,'coordinates':coords}
    lo=maximize(A,b,[-v for v in c])
    if lo['status'] in ('EXACT_INFEASIBLE','UNRESOLVED'):return {'status':'UNRESOLVED','upper':hi,'lower_negative':lo,'constraint_labels':labels,'coordinates':coords}
    confirmed=hi.get('witness') is not None or lo.get('witness') is not None
    status='EXACT_SHARP' if hi['status']==lo['status']=='EXACT_SHARP' else ('FEASIBLE_OUTER_BOUNDS' if confirmed else 'COMPATIBILITY_UNRESOLVED_OUTER_ONLY')
    return {'status':status,'outer_lower':-lo['outer_upper'],'outer_upper':hi['outer_upper'],'lower_negative':lo,'upper':hi,'constraint_labels':labels,'coordinates':coords,'scope':'exact declared finite grid laws; not confidence intervals'}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: coherent_grid.py input.json')
        def no_dup(pairs):
            out={}
            for k,v in pairs:
                if k in out:raise ValueError('duplicate JSON key')
                out[k]=v
            return out
        with open(sys.argv[1]) as f:d=json.load(f,object_pairs_hook=no_dup)
        print(json.dumps(solve(d),default=str,indent=2))
    except (ValueError,TypeError,ZeroDivisionError,ImportError) as e:
        print(json.dumps({'status':'INVALID_OR_UNAVAILABLE','reason':str(e)}));sys.exit(2)
if __name__=='__main__':main()
