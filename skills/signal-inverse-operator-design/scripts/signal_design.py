"""Exact minimum variance linear target recovery and finite FIR/deconvolution design."""
import sympy as S
from common import F,q,fields,vector,matrix,integer,cli

def mat(a): return S.Matrix([[S.Rational(v.numerator,v.denominator) for v in r] for r in a])
def col(a): return mat([a]).T
def frac(v): return F(int(v.p),int(v.q))
def arr(v): return [frac(x) for x in v]

def optimize(a,c,r,readings=None):
    A,C,R=mat(a),col(c),mat(r)
    m,n=A.shape
    if R!=R.T or any(R[:i,:i].det()<=0 for i in range(1,m+1)):
        raise ValueError('covariance must be symmetric positive definite')
    for z in A.nullspace():
        if (C.T*z)[0]!=0:
            z=z/(C.T*z)[0]
            return {'status':'TARGET_NOT_IDENTIFIED','null_witness':arr(z),'target_change':F(1),'rank':A.rank()}
    # Restrict to independent columns of A. Dependent constraints are consistent by the nullspace test.
    _,piv=A.rref()
    if piv:
        B=A[:,list(piv)]; d=C[list(piv),:]
        X=R.inv()*B
        lam=(B.T*X).inv()*d
        w=X*lam
        L=S.zeros(n,1)
        for k,i in enumerate(piv): L[i]=lam[k]
    else:
        w=S.zeros(m,1); L=S.zeros(n,1)
    if A.T*w!=C or R*w!=A*L: raise ArithmeticError('internal certificate failure')
    var=(w.T*R*w)[0]
    out={'status':'MINIMUM_VARIANCE_UNBIASED','weights':arr(w),'dual':arr(L),'variance':frac(var),'rank':len(piv),'certificate':'A^T w=c; Rw=A lambda; R positive definite'}
    if readings is not None: out['estimate']=frac((w.T*col(readings))[0])
    return out

def fir(d):
    fields(d,['mode','taps','constraints','covariance'],['readings'])
    m=integer(d['taps'],1,24)
    con=d['constraints']
    if not isinstance(con,list) or not 1<=len(con)<=32: raise ValueError('constraint count outside contract')
    rows=[]; c=[]
    for z in con:
        if not isinstance(z,dict): raise ValueError('invalid constraint')
        if z.get('kind')=='moment':
            fields(z,['kind','degree','value']); k=integer(z['degree'],0,12)
            rows.append([F(i**k) for i in range(m)]); c.append(q(z['value']))
        elif z.get('kind')=='quarter-frequency':
            fields(z,['kind','bin','real','imag']); k=integer(z['bin'],0,3)
            # H(omega)=sum_j w_j exp(-i omega j), omega=k*pi/2.
            phase=[(1,0),(0,-1),(-1,0),(0,1)]
            rows.extend([[F(phase[(k*j)%4][l]) for j in range(m)] for l in (0,1)])
            c.extend([q(z['real']),q(z['imag'])])
        else: raise ValueError('unknown FIR constraint')
    a=[list(v) for v in zip(*rows)]
    r=matrix(d['covariance'],m,m,24)
    y=vector(d['readings'],m,24) if 'readings' in d else None
    out=optimize(a,c,r,y)
    if out['status']=='TARGET_NOT_IDENTIFIED':
        out['status']='INCOMPATIBLE_FILTER_CONSTRAINTS'
        out['certificate']='dependent constraint rows contradict requested response values'
    else:
        w=out['weights']; phase=[(1,0),(0,-1),(-1,0),(0,1)]
        out['quarter_frequency_response']=[[sum((w[j]*phase[(k*j)%4][l] for j in range(m)),F(0)) for l in (0,1)] for k in range(4)]
    return out

def solve(d):
    if not isinstance(d,dict): raise ValueError('expected object')
    mode=d.get('mode')
    if mode=='fir': return fir(d)
    if mode=='linear':
        fields(d,['mode','operator','target','covariance'],['readings'])
        a=matrix(d['operator'],cap=24); m,n=len(a),len(a[0])
    elif mode=='deconvolution':
        fields(d,['mode','kernel','source_length','sample_indices','target','covariance'],['readings'])
        h=vector(d['kernel'],cap=24); n=integer(d['source_length'],1,24)
        ix=d['sample_indices']
        if not isinstance(ix,list) or not 1<=len(ix)<=24: raise ValueError('sample count')
        ix=[integer(i,0,n+len(h)-2) for i in ix]
        if len(set(ix))!=len(ix): raise ValueError('duplicate sample indices')
        m=len(ix); a=[[h[i-j] if 0<=i-j<len(h) else F(0) for j in range(n)] for i in ix]
    else: raise ValueError('unknown mode')
    c=vector(d['target'],n,24); r=matrix(d['covariance'],m,m,24)
    y=vector(d['readings'],m,24) if 'readings' in d else None
    return optimize(a,c,r,y)

if __name__=='__main__': cli(solve)
