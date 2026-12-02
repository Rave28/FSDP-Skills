#!/usr/bin/env python3
"""Rational least-squares learning of a conservative nonnegative linear map."""
from fractions import Fraction as F
from itertools import product
from sympy import Matrix, Rational, zeros
from exact_io import arr,vec,integer,keys,cli

def sm(v):return Rational(v.numerator,v.denominator)
def fr(v):return F(int(v.p),int(v.q))
def out(M):return [[fr(M[i,j]) for j in range(M.cols)] for i in range(M.rows)]
def mat(rows):return Matrix([[sm(x) for x in r] for r in rows])
def dataset(d):
    X=arr(d['inputs']);n=integer(len(X),1,80);Y=arr(d['outputs'],n)
    k=integer(len(arr(X[0])),2,3);X=mat([vec(v,k,True) for v in X]).T;Y=mat([vec(v,k) for v in Y]).T
    return X,Y,k

def sse(M,X,Y):return fr(sum(v*v for v in M*X-Y))
def stochastic(M):return M.rows==M.cols and all(v>=0 for v in M) and all(sum(M[:,j])==1 for j in range(M.cols))
def validate(M,lam,G,C):
    if not stochastic(M):return False
    D=M*G-C
    return all(D[i,j]+lam[j]==0 if M[i,j]>0 else D[i,j]+lam[j]>=0 for i in range(M.rows) for j in range(M.cols))

def fit(d):
    keys(d,['mode','inputs','outputs'],['holdout_inputs','holdout_outputs'])
    X,Y,k=dataset(d);G=X*X.T;C=Y*X.T
    if X.rank()<k:return {'status':'DESIGN_RANK_DEFICIENT','rank':X.rank(),'scope':'This helper requires full row rank; it does not decide constrained uniqueness at a boundary.'}
    U=C*G.inv();E=U-Matrix.ones(k,1)*(Matrix.ones(1,k)*U-Matrix.ones(1,k))/k
    # Equality-only baseline is also the optimum of the nonnegative problem if feasible.
    tried=0;M=None;lam=None
    if stochastic(E):M=E;D=M*G-C;lam=Matrix([-D[0,j] for j in range(k)])
    else:
        for masks in product(range(1,1<<k),repeat=k):
            active=[(i,j) for j in range(k) for i in range(k) if (masks[j]>>i)&1];m=len(active)
            H=zeros(m+k,m+k);b=zeros(m+k,1)
            for a,(i,j) in enumerate(active):
                b[a]=C[i,j];H[a,m+j]=H[m+j,a]=1
                for z,(r,l) in enumerate(active):
                    if i==r:H[a,z]=G[l,j]
            for j in range(k):b[m+j]=1
            tried+=1;sol=H.inv()*b
            N=zeros(k,k)
            for a,(i,j) in enumerate(active):N[i,j]=sol[a]
            L=sol[m:,:]
            if validate(N,L,G,C):M=N;lam=L;break
    assert M is not None and validate(M,lam,G,C)
    ans={'status':'EXACT_CONSTRAINED_OPTIMUM','matrix':out(M),'column_multipliers':[fr(v) for v in lam],
        'unconstrained_matrix':out(U),'equality_only_matrix':out(E),'training_sse':{'unconstrained':sse(U,X,Y),'equality_only':sse(E,X,Y),'constrained':sse(M,X,Y)},
        'unconstrained_admissible':stochastic(U),'equality_only_admissible':stochastic(E),'active_sets_tried':tried,
        'scope':'Global unique optimum in full-rank rational column-stochastic linear map class, not evidence of true model identification or physical generalization.'}
    if ('holdout_inputs' in d)!=('holdout_outputs' in d):raise ValueError('supply both held-out inputs and outputs')
    if 'holdout_inputs' in d:
        z=arr(d['holdout_inputs']);n=integer(len(z),1,80);W=mat([vec(v,k,True) for v in z]).T;V=mat([vec(v,k) for v in arr(d['holdout_outputs'],n)]).T
        ans['holdout_sse']={'unconstrained':sse(U,W,V),'equality_only':sse(E,W,V),'constrained':sse(M,W,V)}
        ans['holdout_scope']='Caller-supplied holdout; source separation is not authenticated by this helper.'
    return ans

def verify(d):
    keys(d,['mode','inputs','outputs','matrix','column_multipliers'])
    X,Y,k=dataset(d);M=mat([vec(v,k) for v in arr(d['matrix'],k)]);lam=Matrix([sm(v) for v in vec(d['column_multipliers'],k)])
    ok=validate(M,lam,X*X.T,Y*X.T)
    return {'status':'CERTIFICATE_VALID' if ok else 'CERTIFICATE_INVALID','unique_if_valid':bool(ok and X.rank()==k),'training_sse':sse(M,X,Y)}

def compare(d):
    keys(d,['mode','matrix','reference','initial','steps'])
    k=integer(len(arr(d['matrix'])),2,3);M=mat([vec(v,k) for v in arr(d['matrix'],k)]);N=mat([vec(v,k) for v in arr(d['reference'],k)])
    if not stochastic(M) or not stochastic(N):raise ValueError('both maps must be column-stochastic')
    x=Matrix([sm(v) for v in vec(d['initial'],k,True)]);n=integer(d['steps'],0,100)
    gap=max(sum(abs(v) for v in (M-N)[:,j]) for j in range(k));mass=sum(x);a=x;b=x;hist=[]
    for t in range(n+1):
        error=sum(abs(v) for v in a-b);bound=min(2*mass,t*gap*mass)
        assert error<=bound and sum(a)==sum(b)==mass and all(v>=0 for v in a) and all(v>=0 for v in b)
        hist.append({'step':t,'prediction':[fr(v) for v in a],'reference':[fr(v) for v in b],'l1_error':fr(error),'l1_upper_bound':fr(bound)})
        a=M*a;b=N*b
    return {'status':'EXACT_ROLLOUT_BOUND','induced_l1_operator_gap':fr(gap),'history':hist,'scope':'Known reference map in same closed model, not an estimated bound for an unknown physical system.'}

def run(d):
    m=d.get('mode')
    if m=='fit':return fit(d)
    if m=='verify':return verify(d)
    if m=='compare':return compare(d)
    raise ValueError('unknown mode')
if __name__=='__main__':cli(run)
