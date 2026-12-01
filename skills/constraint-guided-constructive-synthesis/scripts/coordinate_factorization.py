"""Exact minimal linear sufficient coordinates of rational polynomial maps."""
import sympy as sp
from coordinate_io import arr,integer,keys,q,cli

def rat(v):
    f=q(v);return sp.Rational(f.numerator,f.denominator)
def terms(poly,vars):
    if not vars:return [{'powers':[],'coefficient':str(poly)}] if poly else []
    p=sp.Poly(poly,*vars)
    return [{'powers':list(exps),'coefficient':str(c)} for exps,c in p.terms() if c]
def rows(M):return [[str(t) for t in row] for row in M.tolist()]
def run(d):
    keys(d,['variables','polynomials']);names=arr(d['variables']);n=integer(len(names),1,6)
    if any(type(s)!=str or not s.isidentifier() or len(s)>40 for s in names) or len(set(names))!=n:raise ValueError('invalid variables')
    x=sp.symbols('x0:'+str(n));P=[];coefrows=[]
    raw=arr(d['polynomials']);integer(len(raw),1,8)
    for pp in raw:
        dct={};integer(len(arr(pp)),0,120)
        for t in pp:
            keys(t,['powers','coefficient']);e=tuple(integer(v,0,4) for v in arr(t['powers'],n));c=rat(t['coefficient'])
            if sum(e)>4:raise ValueError('degree exceeds four')
            dct[e]=dct.get(e,0)+c
        P.append(sum((c*sp.prod(xx**k for xx,k in zip(x,e)) for e,c in dct.items()),sp.S(0)))
        # Each row is the coefficient vector of a monomial in the gradient.
        gr={}
        for e,c in dct.items():
            for j,k in enumerate(e):
                if k:
                    z=list(e);z[j]-=1;z=tuple(z);r=gr.setdefault(z,[0]*n);r[j]+=c*k
        coefrows.extend(gr[e] for e in sorted(gr))
    G=sp.Matrix(coefrows) if coefrows else sp.zeros(0,n)
    rref,piv=G.rref();r=len(piv);B=rref[:r,:];R=sp.zeros(n,r)
    for i,j in enumerate(piv):R[j,i]=1
    assert B*R==sp.eye(r)
    z=sp.symbols('z0:'+str(r));Z=sp.Matrix(r,1,z);X=sp.Matrix(x)
    reduced=[sp.expand(p.subs(dict(zip(x,R*Z)),simultaneous=True)) for p in P]
    for p,f in zip(P,reduced):assert sp.expand(p-f.subs(dict(zip(z,B*X)),simultaneous=True))==0
    null=G.nullspace()
    return {'status':'EXACT_MINIMUM_LINEAR_COORDINATES','original_dimension':n,'coordinate_dimension':r,'coordinate_matrix':rows(B),'right_inverse':rows(R),'gradient_coefficient_matrix':rows(G),'pivot_columns':list(piv),'invariant_directions':[list(map(str,v)) for v in null],'reduced_polynomials':[terms(f,z) for f in reduced],'scope':'global polynomial identity; minimal rank among linear sufficient maps on any nonempty open original domain; transformed feasible domain must preserve original correlations; no dynamic closure claim'}
if __name__=='__main__':cli(run)
