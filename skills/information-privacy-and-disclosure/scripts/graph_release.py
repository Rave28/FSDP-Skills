"""Exact graph-constrained binary release with primal/dual optimality proof."""
from fractions import Fraction as F
from itertools import combinations
from exact_io import cli, keys, arr, integer, q, vec
from privacy import audit


def linear_solve(A,b):
    n = len(b)
    M = [[F(x) for x in row]+[F(y)] for row,y in zip(A,b)]
    for j in range(n):
        k = next((i for i in range(j,n) if M[i][j]),None)
        if k is None:
            return None
        M[j],M[k] = M[k],M[j]
        v = M[j][j]
        M[j] = [x/v for x in M[j]]
        for i in range(n):
            if i!=j and M[i][j]:
                v=M[i][j]
                M[i]=[x-v*y for x,y in zip(M[i],M[j])]
    return tuple(row[-1] for row in M)


def dot(a,b):
    return sum((x*y for x,y in zip(a,b)),F(0))


def solve(d):
    keys(d,['factor','delta','neighbors','targets','prior'])
    K,delta=q(d['factor']),q(d['delta'])
    targets=arr(d['targets']); n=len(targets)
    if not 2<=n<=4 or any(type(t) is not int or t not in (0,1) for t in targets) or K<1 or not 0<=delta<=1:
        raise ValueError('2..4 states, binary targets, factor >=1, delta in [0,1]')
    prior=vec(d['prior'],n,True)
    if sum(prior)!=1:
        raise ValueError('prior must sum to one')
    edges=set()
    for e in arr(d['neighbors']):
        i,j=arr(e,2); i,j=integer(i,0,n-1),integer(j,0,n-1)
        if i==j:
            raise ValueError('adjacent states must differ')
        edges.add(tuple(sorted((i,j))))
    if not edges:
        raise ValueError('nonempty declared adjacency required')
    H=[]
    for i in range(n):
        a=tuple(F(j==i) for j in range(n))
        H.extend([(a,F(1)),(tuple(-v for v in a),F(0))])
    for i,j in sorted(edges):
        for a,b in [(i,j),(j,i)]:
            row=tuple(F(v==a)-K*(v==b) for v in range(n))
            H.extend([(row,delta),(tuple(-v for v in row),delta+K-1)])
    H=list(dict.fromkeys(H))
    c=tuple(w if t else -w for w,t in zip(prior,targets))
    const=sum(w for w,t in zip(prior,targets) if not t)
    best=None; val=None; examined=0
    for subset in combinations(H,n):
        examined += 1
        p=linear_solve([a for a,b in subset],[b for a,b in subset])
        if p is None or any(dot(a,p)>b for a,b in H):
            continue
        obj=dot(c,p)
        if best is None or obj>val:
            best,val=p,obj
    if best is None:
        raise ArithmeticError('compact feasible polytope lacks vertex')
    # A linear optimum belongs to the normal cone; find a nonnegative active basis.
    active=[(a,b) for a,b in H if dot(a,best)==b]
    cert=None
    for subset in combinations(active,n):
        A=[a for a,b in subset]
        multipliers=linear_solve(list(zip(*A)),c)
        if multipliers is not None and all(y>=0 for y in multipliers) and dot(multipliers,[b for a,b in subset])==val:
            cert={'constraints':list(subset),'multipliers':multipliers}
            break
    if cert is None:
        raise ArithmeticError('no exact nonnegative dual certificate found')
    W=[[1-p,p] for p in best]
    privacy=audit(W,sorted(edges),K)
    if privacy['minimum_delta']>delta:
        raise ArithmeticError('privacy certificate mismatch')
    return {'status':'OPTIMAL_GRAPH_BINARY_CHANNEL','probability_one':best,'channel':W,
            'accuracy':const+val,'constant_baseline':max(const,1-const),
            'dual_certificate':cert,'bases_examined':examined,'privacy':privacy,
            'scope':'declared finite synthetic adjacency and prior, binary output, correct-target utility; no disclosure, legal certification, or protection outside model'}


if __name__ == '__main__':
    cli(solve)
