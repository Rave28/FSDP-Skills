#!/usr/bin/env python3
"""Exact finite rational certificates for one freely selectable unit reference.
No physical model admission, numerical relaxation, or noisy-measurement claim.
"""
import itertools
import json
import sys
from fractions import Fraction as Q
from pathlib import Path
from two_target_reference import rational, vector, dot

REGIME = 'exact_finite_unit_targets_residual_euclidean_ball'
MAX_TARGETS = 8
MAX_DIMENSION = 16


def linear_solve(matrix, rhs):
    """Return an exact solution of a nonsingular square system, else None."""
    rows = [[Q(x) for x in row] + [Q(b)] for row,b in zip(matrix,rhs)]
    n = len(rows)
    for j in range(n):
        pivot = next((i for i in range(j,n) if rows[i][j]),None)
        if pivot is None:
            return None
        rows[j],rows[pivot] = rows[pivot],rows[j]
        p = rows[j][j]
        rows[j] = [x/p for x in rows[j]]
        for i in range(n):
            if i != j and rows[i][j]:
                a = rows[i][j]
                rows[i] = [x-a*y for x,y in zip(rows[i],rows[j])]
    return [row[-1] for row in rows]


def project_convex_hull(points):
    """Enumerate affine-independent active supports; certify global projection.

    A minimal convex representation of the closest point has affinely
    independent support. Its equality-constrained Gram system is nonsingular.
    We only accept a nonnegative combination satisfying ALL support inequalities.
    """
    m, n = len(points), len(points[0])
    gram = [[dot(p,q) for q in points] for p in points]
    for k in range(1,min(m,n+1)+1):
        for ids in itertools.combinations(range(m),k):
            matrix = [[gram[i][j] for j in ids]+[-1] for i in ids]
            matrix.append([1]*k+[0])
            sol = linear_solve(matrix,[0]*k+[1])
            if sol is None or any(w<0 for w in sol[:-1]):
                continue
            weights = [Q(0)]*m
            for i,w in zip(ids,sol[:-1]):
                weights[i]=w
            c = tuple(sum((w*p[j] for w,p in zip(weights,points)),Q(0))
                      for j in range(n))
            d2 = dot(c,c)
            if all(dot(c,p)>=d2 for p in points):
                return weights,c,d2
    raise ArithmeticError('no projection certificate: internal computation failure')


def solve(data):
    if not isinstance(data,dict) or data.get('regime') != REGIME:
        raise ValueError('unsupported regime')
    try:
        r2 = rational(data['r_squared'])
        s2 = rational(data.get('s_squared','0'))
        raw = data['targets']
    except KeyError as e:
        raise ValueError('missing required input') from e
    if r2 < 0 or s2 < 0 or s2 > r2:
        raise ValueError('incompatible squared radii/outcome')
    if not isinstance(raw,(list,tuple)) or not 1 <= len(raw) <= MAX_TARGETS:
        raise ValueError('target count outside exact helper scope (1..8)')
    if any(not isinstance(g,list) or not 1 <= len(g) <= MAX_DIMENSION for g in raw):
        raise ValueError('dimension outside exact helper scope (1..16)')
    gs = [vector(g) for g in raw]
    n = len(gs[0])
    if any(len(g)!=n or dot(g,g)!=1 for g in gs):
        raise ValueError('equal-dimensional exact unit target vectors required')
    certs = []
    best = None
    for tail in itertools.product((-1,1),repeat=len(gs)-1):
        signs = (1,)+tail
        signed = [tuple(s*x for x in g) for s,g in zip(signs,gs)]
        weights,c,d2 = project_convex_hull(signed)
        certs.append({'signs':list(signs),'weights':list(map(str,weights)),
                      'closest_point':list(map(str,c)), 'distance_squared':str(d2)})
        if best is None or d2>best[0]:
            best = (d2,c,signs)
    d2,c,signs = best
    # A finite union of proper hyperplanes cannot cover the nonzero span.
    # Hence for finitely many unit targets the global best d2 is positive.
    if d2<=0 or d2>1:
        raise ArithmeticError('invalid global projection certificate')
    projections2 = [dot(g,c)**2/d2 for g in gs]
    if min(projections2)!=d2:
        raise ArithmeticError('attainment certificate failed')
    return {'regime':REGIME,'projection_floor_squared':str(d2),
            'direction':list(map(str,c)), 'direction_norm_squared':str(d2),
            'selected_signs':list(signs),
            'optimum_worst_squared':str(r2*(1-d2)),
            'conditional_worst_squared':str((r2-s2)*(1-d2)),
            'conditional_marginal_squared':[str((r2-s2)*(1-q)) for q in projections2],
            'sign_certificates':certs}


if __name__=='__main__':
    p = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'examples/multi-target-reference.json'
    print(json.dumps(solve(json.loads(p.read_text())),indent=2))
