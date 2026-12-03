"""Rational Laplacian spectral gap bounds and finite augmentation design."""
from fractions import Fraction as F
from itertools import combinations
from exact_io import cli, arr, keys, integer, q


def psd(M):
    """Exact Schur congruence: return pivots or a negative quadratic witness."""
    n=len(M)
    if not n: return True, []
    for i in range(n):
        if M[i][i]<0: return False,[F(j==i) for j in range(n)]
    # Zero diagonal with nonzero off-diagonal implies non-PSD.
    for i in range(n):
        if M[i][i]==0:
            for j in range(n):
                if M[i][j]:
                    a=M[i][j]; v=[F(0)]*n
                    v[i]=1; v[j]=-a/(1+M[j][j]); return False,v
    piv=next((i for i in range(n) if M[i][i]>0),None)
    if piv is None:return True,[F(0)]*n
    ids=[i for i in range(n) if i!=piv]; a=M[piv][piv]; c=[M[piv][i] for i in ids]
    S=[[M[i][j]-M[i][piv]*M[piv][j]/a for j in ids] for i in ids]
    ok,w=psd(S)
    if ok:return True,[a]+w
    v=[F(0)]*n
    for i,b in zip(ids,w):v[i]=b
    v[piv]=-sum(x*y for x,y in zip(c,w))/a
    return False,v


def lap(n,edges):
    L=[[F(0) for _ in range(n)] for _ in range(n)]
    for i,j,w in edges:
        L[i][i]+=w;L[j][j]+=w;L[i][j]-=w;L[j][i]-=w
    return L


def null_vector(M):
    A=[r[:] for r in M];n=len(A);piv=[];row=0
    for j in range(n):
        k=next((i for i in range(row,n) if A[i][j]),None)
        if k is None:continue
        A[row],A[k]=A[k],A[row];a=A[row][j];A[row]=[v/a for v in A[row]]
        for i in range(n):
            if i!=row and A[i][j]:
                a=A[i][j];A[i]=[v-a*w for v,w in zip(A[i],A[row])]
        piv.append(j);row+=1
    f=next((j for j in range(n) if j not in piv),None)
    if f is None:return None
    x=[F(0)]*n;x[f]=F(1)
    for i,j in enumerate(piv):x[j]=-A[i][f]
    return x


def test_gap(L,g):
    n=len(L); k=n-1
    M=[[L[i][j]-L[i][k]-L[k][j]+L[k][k]-g*(1+(i==j)) for j in range(k)] for i in range(k)]
    ok,w=psd(M)
    if ok:
        out={'at_least':True,'schur_pivots':w}
        if 0 in w:
            v=null_vector(M);assert v is not None
            x=v+[-sum(v)];assert all(sum(a*b for a,b in zip(row,x))==g*t for row,t in zip(L,x))
            out['exact_gap']=g;out['mean_zero_eigenvector']=x
        return out
    x=w+[-sum(w)]
    ray=sum(x[i]*L[i][j]*x[j] for i in range(n) for j in range(n))/sum(t*t for t in x)
    assert ray<g
    return {'at_least':False,'mean_zero_witness':x,'rayleigh':ray}


def bracket(L,steps):
    lo=F(0); hi=2*max(L[i][i] for i in range(len(L)))
    # The upper bound is the elementary row-sum bound on every eigenvalue.
    for _ in range(steps):
        if hi==lo:break
        m=(lo+hi)/2
        t=test_gap(L,m)
        if 'exact_gap' in t:return [m,m]
        if t['at_least']:lo=m
        else:hi=m
    return [lo,hi]


def solve(d):
    keys(d,['n','edges','threshold'],['increments','budget','bisections'])
    n=integer(d['n'],2,20); threshold=q(d['threshold']); steps=integer(d.get('bisections',16),0,40)
    if threshold<0:raise ValueError('nonnegative threshold required')
    def edge(r):
        i,j,w=arr(r,3);i=integer(i,0,n-1);j=integer(j,0,n-1);w=q(w)
        if i==j or w<=0:raise ValueError('positive non-loop weight required')
        return i,j,w
    es=[edge(r) for r in arr(d['edges'])]; inc=[edge(r) for r in arr(d.get('increments',[]))]
    if len(es)>190 or len(inc)>12:raise ValueError('edge menu limit')
    budget=integer(d.get('budget',len(inc)),0,len(inc)); L=lap(n,es)
    baseline={'test':test_gap(L,threshold),'bracket':bracket(L,steps)}
    examined=0; winners=[]; cuts=[]
    for k in range(budget+1):
        for ids in combinations(range(len(inc)),k):
            A=lap(n,es+[inc[i] for i in ids]); t=test_gap(A,threshold);examined+=1
            if t['at_least']:winners.append({'selected':list(ids),'test':t,'bracket':bracket(A,steps)})
            else:cuts.append({'selected':list(ids),'test':t})
        if winners:break
    return {'status':'MINIMUM_CARDINALITY_DESIGN' if winners else 'NO_DESIGN_IN_MENU','threshold':threshold,'baseline':baseline,'examined':examined,'designs':winners,'rejected_design_witnesses':cuts,'scope':'undirected positive-weight combinatorial Laplacian; menu cardinality; exact mean-zero Rayleigh test'}

if __name__=='__main__':cli(solve)
