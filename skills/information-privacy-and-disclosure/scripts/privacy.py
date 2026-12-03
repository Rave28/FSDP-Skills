"""Finite declared-channel privacy audit and exact binary mechanism design."""
from fractions import Fraction as F
from itertools import combinations, product
from exact_io import cli, keys, arr, integer, q, vec


def audit(W,edges,K):
    results=[]
    for i,j in edges:
        for a,b in ((i,j),(j,i)):
            dif=[x-K*y for x,y in zip(W[a],W[b])];event=[k for k,x in enumerate(dif) if x>0]
            delta=sum((dif[k] for k in event),F(0))
            results.append({'from':a,'to':b,'delta':delta,'maximizing_event':event})
    return {'minimum_delta':max((r['delta'] for r in results),default=F(0)),'directed_witnesses':results}


def channel(rows,n=None,m=None):
    W=[vec(r,m,True) for r in arr(rows,n)]
    if not 1<=len(W)<=16 or not W or not 1<=len(W[0])<=128 or any(len(r)!=len(W[0]) or sum(r)!=1 for r in W):raise ValueError('invalid channel row or normalization')
    return W


def solve(d):
    mode=d.get('mode');K=q(d.get('factor'))
    if K<1:raise ValueError('privacy factor >=1')
    if mode=='binary_design':
        keys(d,['mode','factor','delta','prior_one']);delta=q(d['delta']);p=q(d['prior_one'])
        if not 0<=delta<=1 or not 0<=p<=1:raise ValueError('probability out of range')
        # x=P(Y=1|0), y=P(Y=1|1). Full binary adjacency in both directions.
        H=[(-1,0,0),(1,0,1),(0,-1,0),(0,1,1),(1,-K,delta),(-K,1,delta),(-1,K,delta+K-1),(K,-1,delta+K-1)]
        V=set()
        for (a,b,c),(e,f,g) in combinations(H,2):
            z=a*f-b*e
            if z:
                x=F(c*f-b*g)/z;y=F(a*g-c*e)/z
                if all(i*x+j*y<=k for i,j,k in H):V.add((x,y))
        x,y=max(sorted(V),key=lambda v:(1-p)*(1-v[0])+p*v[1]);W=[[1-x,x],[1-y,y]]
        return {'status':'OPTIMAL_BINARY_CHANNEL','channel':W,'accuracy':(1-p)*(1-x)+p*y,'constant_baseline':max(p,1-p),'vertices':sorted(V),'privacy':audit(W,[(0,1)],K),'scope':'two abstract neighboring records, fixed prior, binary correct-label utility; no deployment claim'}
    if mode=='audit':
        keys(d,['mode','factor','channel','neighbors'],['delta_limit']);W=channel(d['channel'])
    elif mode=='transcript':
        keys(d,['mode','factor','first','second_by_first','neighbors'],['delta_limit']);A=channel(d['first']);n=len(A);m=len(A[0]);B=[channel(t,n) for t in arr(d['second_by_first'],m)];k=len(B[0][0]);
        if any(len(b[0])!=k for b in B) or m*k>128:raise ValueError('transcript size or second output alphabet')
        W=[[A[i][j]*B[j][i][l] for j in range(m) for l in range(k)] for i in range(n)]
    else:raise ValueError('unknown mode')
    n=len(W);edges=[]
    for i,j in arr(d['neighbors']):
        i=integer(i,0,n-1);j=integer(j,0,n-1)
        if i==j:raise ValueError('neighbor must be distinct')
        edges.append((i,j))
    if not edges:raise ValueError('nonempty adjacency required')
    cap=q(d.get('delta_limit',0))
    if not 0<=cap<=1:raise ValueError('delta_limit outside [0,1]')
    out=audit(W,edges,K);out.update({'status':'PRIVACY_BOUND_VERIFIED' if out['minimum_delta']<=cap else 'PRIVACY_BOUND_VIOLATED','factor':K,'delta_limit':cap,'channel':W,'scope':'exact supplied finite channel and adjacency only; no claim on real records or side channels'})
    if mode=='transcript':
        out['first_marginal']=audit(A,edges,K);out['second_marginal']=audit([[sum(A[i][j]*B[j][i][l] for j in range(m)) for l in range(k)] for i in range(n)],edges,K);out['conditional_second']=[audit(b,edges,K) for b in B]
    return out

if __name__=='__main__':cli(solve)
