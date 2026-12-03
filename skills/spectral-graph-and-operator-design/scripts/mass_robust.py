"""Exact robust offered edge augmentation for weighted-mass diffusion."""
from fractions import Fraction as F
from itertools import combinations
from spectral import psd, lap, null_vector
from exact_io import cli, keys, arr, integer, q, vec


def test_mass_gap(L, masses, g):
    n = len(L)
    k = n-1
    r = [m/masses[-1] for m in masses[:-1]]
    A = [[L[i][j]-r[j]*L[i][k]-r[i]*L[k][j]+r[i]*r[j]*L[k][k]
          -g*(masses[i]*(i==j)+r[i]*r[j]*masses[-1]) for j in range(k)] for i in range(k)]
    ok, w = psd(A)
    def lift(v):
        return list(v)+[-sum(a*b for a,b in zip(r,v))]
    if ok:
        out = {'at_least':True,'schur_pivots':w}
        if 0 in w:
            v = null_vector(A)
            if v is None:
                raise ArithmeticError('singular restriction without null vector')
            x = lift(v)
            if not all(sum(a*b for a,b in zip(row,x)) == g*m*t for row,m,t in zip(L,masses,x)):
                raise ArithmeticError('generalized eigenvector certificate mismatch')
            out.update(exact_gap=g,eigenvector=x)
        return out
    x = lift(w)
    ray = sum(x[i]*L[i][j]*x[j] for i in range(n) for j in range(n))/sum(m*t*t for m,t in zip(masses,x))
    if not ray < g or sum(m*t for m,t in zip(masses,x)) != 0:
        raise ArithmeticError('invalid weighted Rayleigh witness')
    return {'at_least':False,'weighted_mean_zero_witness':x,'rayleigh':ray}


def solve(d):
    keys(d,['n','edges','masses','threshold','increments'],['budget'])
    n = integer(d['n'],2,12)
    g = q(d['threshold'])
    if g < 0:
        raise ValueError('threshold must be nonnegative')
    ms = [vec(m,n) for m in arr(d['masses'])]
    if not 1 <= len(ms) <= 8 or any(v<=0 for m in ms for v in m):
        raise ValueError('1..8 strictly positive mass vectors')
    def edge(raw):
        a,b,c = arr(raw,3)
        a,b,w = integer(a,0,n-1),integer(b,0,n-1),q(c)
        if a==b or w<=0:
            raise ValueError('positive nonloop edge required')
        return a,b,w
    es = [edge(e) for e in arr(d['edges'])]
    inc = [edge(e) for e in arr(d['increments'])]
    if len(es)>66 or len(inc)>8:
        raise ValueError('edge menu cap')
    budget = integer(d.get('budget',len(inc)),0,len(inc))
    baseline = [test_mass_gap(lap(n,es),m,g) for m in ms]
    winners = []
    certificates = []
    rejected = []
    examined = 0
    for k in range(budget+1):
        for ids in combinations(range(len(inc)),k):
            examined += 1
            L = lap(n,es+[inc[i] for i in ids])
            tests = [test_mass_gap(L,m,g) for m in ms]
            bad = next((i for i,t in enumerate(tests) if not t['at_least']),None)
            if bad is None:
                winners.append(list(ids))
                certificates.append({'selected':list(ids),'scenarios':tests})
            else:
                rejected.append({'selected':list(ids),'scenario':bad,**tests[bad]})
        if winners:
            break
    return {'status':'MINIMUM_ROBUST_CARDINALITY' if winners else 'NO_ROBUST_DESIGN',
            'minimum_cardinality':len(winners[0]) if winners else None,'designs':winners,
            'baseline':baseline,'certificates':certificates,'rejected':rejected,'examined':examined,
            'threshold':g,'scope':'one common offered edge set; fixed positive mass within each declared scenario; continuous M xdot=-Lx, weighted-centered norm; no claim for time-varying mass or unlisted scenarios'}


if __name__ == '__main__':
    cli(solve)
