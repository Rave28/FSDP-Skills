"""Exact componentwise certificates for entrywise uncertain linear systems."""
import sympy as sp
from exact_io import arr, vec, integer, keys, q, cli

def rational(v):
    f=q(v); return sp.Rational(f.numerator,f.denominator)
def matrix(x,m,n,nonneg=False):
    a=sp.Matrix([[rational(v) for v in arr(row,n)] for row in arr(x,m)])
    if nonneg and any(v<0 for v in a): raise ValueError('negative radius')
    return a
def vector(x,n,nonneg=False): return matrix([[v] for v in arr(x,n)],n,1,nonneg)
def ab(a):return a.applyfunc(abs)
def out(a):return [[str(a[i,j]) for j in range(a.cols)] for i in range(a.rows)]
def flat(a):return list(map(str,a))
def run(d):
    keys(d,['A','b','x'],['A_radius','b_radius','R','target','dual','scale'])
    n=integer(len(arr(d['A'])),1,12); A=matrix(d['A'],n,n); b=vector(d['b'],n); x=vector(d['x'],n)
    D=matrix(d.get('A_radius',[[0]*n for _ in range(n)]),n,n,True); h=vector(d.get('b_radius',[0]*n),n,True)
    if 'R' in d: R=matrix(d['R'],n,n)
    else:
        if A.det()==0:return {'status':'NOT_CERTIFIED','reason':'nominal matrix singular'}
        R=A.inv()
    I=sp.eye(n); M=ab(I-R*A)+ab(R)*D; r=b-A*x; v=ab(R*r)+ab(R)*(h+D*ab(x)); ones=sp.ones(n,1)
    if 'scale' in d:
        s=vector(d['scale'],n)
        if any(t<=0 for t in s):raise ValueError('scale must be positive')
    elif max(M*ones)<1: s=ones
    elif (I-M).det()!=0:s=(I-M).inv()*ones
    else:s=ones
    if any(t<=0 for t in s):return {'status':'NOT_CERTIFIED','reason':'no positive comparison scaling found','comparison_matrix':out(M)}
    gamma=max((M*s)[i]/s[i] for i in range(n))
    if gamma>=1:return {'status':'NOT_CERTIFIED','reason':'contraction not established','weighted_norm':str(gamma),'comparison_matrix':out(M)}
    B=(I-M).inv()*v
    assert all(t>=0 for t in B) and B==v+M*B
    result={'status':'CERTIFIED_UNIQUE_ALL_BOX_MATRICES','R':out(R),'comparison_matrix':out(M),'scale':flat(s),'weighted_norm':str(gamma),'nominal_residual':flat(r),'component_error_bound':flat(B),'solution_intervals':[[str(x[i]-B[i]),str(x[i]+B[i])] for i in range(n)],'scope':'exact entrywise box; no probabilistic or floating point execution guarantee'}
    if 'target' in d:
        c=vector(d['target'],n); z=vector(d['dual'],n) if 'dual' in d else R.T*c
        mid=(c.T*x)[0]; rad=(ab(c).T*B)[0]; dualmid=mid+(z.T*r)[0]; dualrad=(ab(c-A.T*z).T*B+ab(z).T*(h+D*(ab(x)+B)))[0]
        lo=max(mid-rad,dualmid-dualrad); hi=min(mid+rad,dualmid+dualrad); assert lo<=hi
        result['target']={'direct':[str(mid-rad),str(mid+rad)],'dual':[str(dualmid-dualrad),str(dualmid+dualrad)],'intersection':[str(lo),str(hi)],'dual_vector':flat(z),'dual_residual':flat(c-A.T*z)}
    elif 'dual' in d:raise ValueError('dual needs target')
    return result
if __name__=='__main__':cli(run)
