"""Exact finite benign mixture design under shared bounded affine uncertainty.

All physical coefficients and hard observation bands are caller-supplied.
No material compatibility, recipe, or physical safety inference is made.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from input_util import (cli, distinct, integer, interval, items, need, q,
                        unique_text)
from formulation import compositions


MAX_RESPONSE_WORK = 500_000


def dot(a, b):
    return sum((x*y for x, y in zip(a, b)), F(0))


def solve_square(active, dim):
    """Exact pivoted elimination; return None for singular active sets."""
    a = [list(row) + [b] for row, b in active]
    for j in range(dim):
        pivot = next((i for i in range(j, dim) if a[i][j]), None)
        if pivot is None:
            return None
        a[j], a[pivot] = a[pivot], a[j]
        p = a[j][j]
        a[j] = [x/p for x in a[j]]
        for i in range(dim):
            if i != j and a[i][j]:
                p = a[i][j]
                a[i] = [x-p*y for x, y in zip(a[i], a[j])]
    return tuple(row[-1] for row in a)


def vertices(constraints, dim):
    """Enumerate all feasible intersections of dim independent active faces."""
    found = set()
    for active in combinations(constraints, dim):
        point = solve_square(active, dim)
        if point is not None and point not in found and all(dot(a, point) <= b for a,b in constraints):
            found.add(point)
    return sorted(found)


def solve(d):
    need(d['mode'] == 'coupled_design', 'unknown mode')
    need(d['scope'] == 'benign_nonreactive_model', 'only benign nonreactive modeled mixtures')
    names = unique_text(d['components'], 2, 5)
    n = len(names)
    den = integer(d['denominator'], 1, 32)
    grid_size = comb(den+n-1, n-1)
    need(grid_size <= 50_000, 'lattice exceeds limit')
    bounds = [interval(v) for v in items(d.get('fraction_bounds', [[0,1]]*n), n, n)]
    need(all(0 <= lo <= hi <= 1 for lo,hi in bounds), 'invalid fraction bounds')
    primitives = distinct(d['primitives'], lo=1, hi=3)
    dim = len(primitives)
    constraints = []
    for i,p in enumerate(primitives.values()):
        lo,hi = interval(p['bounds'])
        row = tuple(F(int(k == i)) for k in range(dim))
        constraints.extend([(row,hi),(tuple(-t for t in row),-lo)])
    observations = distinct(d.get('observations', []), lo=0, hi=8)
    for obs in observations.values():
        w = tuple(map(q, items(obs['weights'], dim, dim)))
        c = q(obs['offset'])
        lo,hi = interval(obs['interval'])
        constraints.extend([(w,hi-c),(tuple(-t for t in w),c-lo)])
    pairs = list(combinations(range(n), 2))
    props = []
    for name,p in distinct(d['properties'], lo=1, hi=6).items():
        pure = items(p['pure'], n, n)
        pair = items(p['pair'], len(pairs), len(pairs))
        coeff = [tuple(map(q, items(v, dim+1, dim+1))) for v in pure+pair]
        lower = q(p['lower']) if 'lower' in p else None
        upper = q(p['upper']) if 'upper' in p else None
        need(lower is not None or upper is not None, 'missing property target')
        need(lower is None or upper is None or lower <= upper, 'reversed property band')
        scale = q(p['scale'])
        need(scale > 0, 'margin scale must be positive')
        props.append((name,coeff,lower,upper,scale))
    vs = vertices(constraints, dim)
    def world(v):
        return dict(zip(primitives, v))
    result = {'scope':'exact admitted bounded affine uncertainty and finite mixture grid; not actual material properties',
              'uncertainty_vertices':[world(v) for v in vs],
              'active_sets_checked':comb(len(constraints), dim)}
    if not vs:
        return {**result, 'status':'INCONSISTENT_EVIDENCE'}
    # Bound work before enumeration; do not return an incomplete optimum.
    work = len(props) * len(vs) * (n+len(pairs)) * (grid_size + dim + 1)
    if work > MAX_RESPONSE_WORK:
        return {**result, 'status':'SEARCH_LIMIT', 'work_estimate':work, 'work_limit':MAX_RESPONSE_WORK}
    # Precompute each admissible world's coefficient vector for all properties.
    prepared = [(name, [[c[0]+dot(c[1:],z) for c in coeff] for z in vs],lo,hi,scale)
                for name,coeff,lo,hi,scale in props]
    valid = feasible = 0
    best = None
    best_margin = None
    for counts in compositions(den,n):
        x = [F(c,den) for c in counts]
        if not all(lo <= v <= hi for v,(lo,hi) in zip(x,bounds)):
            continue
        valid += 1
        monomials = x + [x[i]*x[j] for i,j in pairs]
        response_intervals = {}
        witnesses = {}
        margins = []
        for name,coeffs,lo,hi,scale in prepared:
            vals = [dot(c,monomials) for c in coeffs]
            lower,upper = min(vals),max(vals)
            response_intervals[name] = [lower,upper]
            witnesses[name] = {'lower':world(vs[vals.index(lower)]),
                               'upper':world(vs[vals.index(upper)])}
            if lo is not None:
                margins.append((lower-lo)/scale)
            if hi is not None:
                margins.append((hi-upper)/scale)
        margin = min(margins)
        feasible += int(margin >= 0)
        if best_margin is None or margin > best_margin:
            best_margin = margin
            best = {'fractions':dict(zip(names,x)), 'response_intervals':response_intervals,
                    'bound_witnesses':witnesses}
    result.update(lattice_points=valid, robust_feasible_count=feasible)
    if best is None:
        return {**result, 'status':'NO_ADMISSIBLE_LATTICE_POINT'}
    return {**result, 'status':'ROBUST_FEASIBLE' if feasible else 'NO_ROBUST_FEASIBLE_LATTICE_POINT',
            'best_margin':best_margin, 'best':best}


if __name__ == '__main__':
    cli(solve)
