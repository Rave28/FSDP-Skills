#!/usr/bin/env python3
"""Exact minimax positive exponential rank reduction on a uniform index grid.
Input is a strict interior even-order moment record; not an arbitrary noisy fit.
Uses rational arithmetic and a certified cyclic self-adjoint realization instead
of floating root/weight recovery. See references/rank-reduction.md.
"""
import json, sys
from math import comb
from pathlib import Path
import sympy as S

def rational(x):
    if type(x) is not int and not isinstance(x,str):raise ValueError('exact rational string or integer required')
    try:q=S.Rational(x)
    except (TypeError,ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e
    if q.is_Rational is not True:raise ValueError('finite rational required')
    return q

def pd(A):
    return all(A[:j,:j].det()>0 for j in range(1,A.rows+1))

def data(c, keys):
    if not isinstance(c,dict) or set(c)!=keys:raise ValueError('unexpected or missing fields')
    m,r=c['m'],c['r']
    if type(m) is not int or type(r) is not int or not (0<=m<=16 and 1<=r<=8):raise ValueError('m=0..16, r=1..8 required')
    if not isinstance(c['support'],list) or len(c['support'])!=2:raise ValueError('two support endpoints required')
    l,u=map(rational,c['support'])
    if not 0<=l<u<=1:raise ValueError('require 0<=l<u<=1; support is OPEN')
    return m,r,l,u

def matstr(M):return [[str(M[i,j]) for j in range(M.cols)] for i in range(M.rows)]

def solve(c):
    m,r,l,u=data(c,{'m','r','support','raw'})
    if not isinstance(c['raw'],list) or len(c['raw'])!=m+2*r+1:raise ValueError('wrong number of raw readings')
    y=list(map(rational,c['raw'])); s=[sum((-1)**j*comb(m,j)*y[k+j] for j in range(m+1)) for k in range(2*r+1)]
    H=S.Matrix(r+1,r+1,lambda i,j:s[i+j]); G=S.Matrix(r,r,lambda i,j:(l+u)*s[i+j+1]-l*u*s[i+j]-s[i+j+2])
    if not pd(H) or not pd(G):raise ValueError('strict positive Hankel and support-localizing matrices required; outside scoped solver')
    v=S.Matrix([(-1)**i for i in range(r+1)]); p=H.inv()*v; alpha=1/(v.T*p)[0]; delta=alpha/2**m
    t=[z-alpha*(-1)**k for k,z in enumerate(s)]; Hp=S.Matrix(r+1,r+1,lambda i,j:t[i+j]);A=Hp[:r,:r];B=Hp[:r,1:r+1];T=A.inv()*B
    e=S.eye(r)[:,0];I=S.eye(r);w=(I-T)**(-m)*e
    assert pd(A) and pd(B-l*A) and pd(u*A-B) and A*T==(A*T).T
    assert Hp*p==S.zeros(r+1,1) and Hp.rank()==r
    powers=[e]
    for k in range(1,len(y)):powers.append(T*powers[-1])
    assert S.Matrix.hstack(*powers[:r]).det()!=0
    assert all((e.T*A*powers[k])[0]==t[k] for k in range(2*r+1))
    epart=[(powers[k].T*A*w)[0] for k in range(len(y))]
    # Exact background polynomial determined by the first m corrected raw readings.
    residual=[z-delta*(-1)**k-epart[k] for k,z in enumerate(y)]
    poly=list(S.Matrix(m,m,lambda i,j:i**j).inv()*S.Matrix(residual[:m])) if m else []
    fit=[epart[k]+sum(co*k**j for j,co in enumerate(poly)) for k in range(len(y))]
    assert all(y[k]-fit[k]==delta*(-1)**k for k in range(len(y)))
    return {'status':'EXACT_STRICT_INTERIOR_RANK_REDUCTION','m':m,'r':r,'rank':r,'support_open':[str(l),str(u)],'distance':str(delta),'moment_shift':str(alpha),'moments':list(map(str,s)),'corrected_moments':list(map(str,t)), 'annihilator':list(map(str,p/p[-1])),'metric':matstr(A),'multiplication':matstr(T),'polynomial_monomial':list(map(str,poly)),'attaining_raw_fit':list(map(str,fit)),'scope':'matrix realization: e0^T A T^k (I-T)^(-m) e0 + P(k); spectrum strictly inside declared support; positive weights and exactly r distinct modes. No physical admission.'}

def robust_vertices(c):
    m,r,l,u=data(c,{'m','r','support','vertices'})
    if not isinstance(c['vertices'],list) or not 1<=len(c['vertices'])<=256:raise ValueError('1..256 explicitly supplied raw-record vertices required')
    results=[solve({'m':m,'r':r,'support':[str(l),str(u)],'raw':y}) for y in c['vertices']]
    ds=[rational(x['distance']) for x in results];z=min(ds)
    return {'status':'EXACT_MIN_OVER_DECLARED_CONVEX_HULL','distance':str(z),'minimizing_vertices':[i for i,d in enumerate(ds) if d==z],'vertex_results':results,'scope':'strict cone at every supplied vertex, complete convex hull assumed supplied; not an inferred error distribution or a guarantee outside that hull'}

def main():
    if len(sys.argv)!=2:raise SystemExit('usage: rank_reduction.py INPUT.json')
    c=json.loads(Path(sys.argv[1]).read_text());result=robust_vertices(c) if isinstance(c,dict) and 'vertices' in c else solve(c); print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
