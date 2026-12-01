"""Exact finite scalar Lipschitz-nuisance inference with shared affine gain.

See references/matched-nuisance-inference.md for the model and limits.
"""
from fractions import Fraction as F
from itertools import combinations
from math import lcm, gcd
from pathlib import Path
import json
import re
import sys

MAX_ROWS = 8
MAX_BYTES = 131072
NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[0-9]+)\Z')


def rational(v):
    if type(v) is int:
        if v.bit_length() > 200:
            raise ValueError('integer too large')
        return F(v)
    if type(v) is not str or len(v) > 64 or not NUMBER.fullmatch(v):
        raise ValueError('use integer or exact rational string')
    try:
        return F(v)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('invalid rational') from exc


def fields(d, expected):
    if type(d) is not dict or set(d) != set(expected):
        raise ValueError('unexpected or missing fields')


def bounds(v):
    if type(v) is not list or len(v) != 2:
        raise ValueError('bounds must have two endpoints')
    lo, hi = map(rational, v)
    if lo > hi:
        raise ValueError('reversed bounds')
    return lo, hi


def parse(d):
    fields(d, ['target_bounds','gain_bounds','reference_bounds','lipschitz','records','distances'])
    g, a, q = (bounds(d[k]) for k in ('target_bounds','gain_bounds','reference_bounds'))
    L = rational(d['lipschitz'])
    if a[0] <= 0 or L < 0:
        raise ValueError('gain must be positive; Lipschitz bound nonnegative')
    raw = d['records']
    if type(raw) is not list or not 1 <= len(raw) <= MAX_ROWS:
        raise ValueError(f'need 1 to {MAX_ROWS} records')
    rows = []
    for r in raw:
        fields(r, ['x','r','y','error'])
        row = tuple(rational(r[k]) for k in ('x','r','y','error'))
        if row[3] < 0:
            raise ValueError('negative reading error bound')
        rows.append(row)
    n = len(rows)
    ds = d['distances']
    if type(ds) is not list or len(ds) != n or any(type(r) is not list or len(r)!=n for r in ds):
        raise ValueError('distances must be square and record-aligned')
    ds = [[rational(v) for v in r] for r in ds]
    for i in range(n):
        for j in range(n):
            if ds[i][j] < 0 or ds[i][j] != ds[j][i] or (i==j and ds[i][j]!=0):
                raise ValueError('invalid pseudometric')
            if any(ds[i][j] > ds[i][k]+ds[k][j] for k in range(n)):
                raise ValueError('triangle inequality violated')
    return (g,(1/a[1],1/a[0]),q), L, rows, ds


def integer_row(a,b):
    z = [F(v) for v in (*a,b)]
    k = lcm(*(v.denominator for v in z))
    z = [int(v*k) for v in z]
    div = gcd(*z) or 1
    return tuple(v//div for v in z)


def constraints(box,L,rows,ds):
    out = set()
    for k,(lo,hi) in enumerate(box):
        a = [0,0,0]; a[k]=1
        out.add(integer_row(a,hi))
        a[k]=-1
        out.add(integer_row(a,-lo))
    for i,j in combinations(range(len(rows)),2):
        x,r,y,e = rows[i]; X,R,Y,E = rows[j]
        for sign in (-1,1):
            out.add(integer_row((-sign*(x-X), sign*(y-Y)-e-E, -sign*(r-R)), L*ds[i][j]))
    return sorted(out)


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def vertices(cs):
    # The admitted finite box makes every nonempty polyhedron compact, including
    # lower dimensional faces. Every vertex has three independent active planes.
    for a,b,c in combinations(cs,3):
        bc,ca,ab = cross(b,c),cross(c,a),cross(a,b)
        d = dot(a,bc)
        if d == 0:
            continue
        p = tuple(a[3]*bc[k]+b[3]*ca[k]+c[3]*ab[k] for k in range(3))
        if d < 0:
            d=-d; p=tuple(-v for v in p)
        if all(dot(row,p)<=row[3]*d for row in cs):
            yield tuple(F(v,d) for v in p)


def witness(p,L,rows,ds):
    g,t,q = p
    lo = [t*(y-e)-g*x-q*r for x,r,y,e in rows]
    n = [max(lo[j]-L*ds[j][i] for j in range(len(rows))) for i in range(len(rows))]
    es = [y-(g*x+q*r+n[i])/t for i,(x,r,y,e) in enumerate(rows)]
    assert all(abs(es[i])<=row[3] for i,row in enumerate(rows))
    assert all(abs(n[i]-n[j])<=L*ds[i][j] for i,j in combinations(range(len(rows)),2))
    return {'target':str(g),'gain':str(1/t),'reference':str(q),'offset':'0',
            'nuisance':list(map(str,n)), 'errors':list(map(str,es))}


def solve(d):
    box,L,rows,ds = parse(d)
    cs=constraints(box,L,rows,ds)
    low=high=None
    for p in vertices(cs):
        if low is None or p<low: low=p
        if high is None or p>high: high=p
    if low is None:
        return {'status':'INCONSISTENT','scope':'declared scalar Lipschitz model'}
    return {'status':'COMPATIBLE','scope':'declared scalar Lipschitz model',
            'target_interval':[str(low[0]),str(high[0])],
            'lower_witness':witness(low,L,rows,ds),'upper_witness':witness(high,L,rows,ds)}


def unique_object(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key')
        d[k]=v
    return d


def main(argv):
    if len(argv)!=2:
        print('usage: matched_nuisance.py MODEL.json',file=sys.stderr); return 2
    try:
        with Path(argv[1]).open('rb') as f:
            raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise ValueError('input too large')
        data=json.loads(raw,object_pairs_hook=unique_object,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite number')))
        print(json.dumps(solve(data),indent=2,sort_keys=True))
    except (OSError,ValueError,RecursionError) as exc:
        print('invalid input: '+str(exc),file=sys.stderr); return 2
    return 0


if __name__=='__main__':
    raise SystemExit(main(sys.argv))
