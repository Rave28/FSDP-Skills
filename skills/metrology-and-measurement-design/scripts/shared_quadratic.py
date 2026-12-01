"""Exact quadratic target range over a declared joint affine-ratio polytope.

This module evaluates supplied rational geometry, not the validity of a
measurement model or the physical compatibility of the supplied vertices.
"""
from fractions import Fraction as F
from itertools import combinations, product
import json
import re
from pathlib import Path
import sys

MAX_VERTICES = 128
MAX_INPUT_BYTES = 262144


def rational(v):
    if isinstance(v, bool) or not isinstance(v, (int, str, F)):
        raise ValueError('use exact integers or rational strings, not floats or bools')
    if isinstance(v, str) and (len(v) > 512 or not re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+)?', v)):
        raise ValueError('expected a bounded integer or numerator/denominator string')
    try:
        return F(v)
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError('invalid rational') from exc


def rows(values, width, limit):
    if not isinstance(values, (list, tuple)) or not 1 <= len(values) <= limit:
        raise ValueError('invalid number of records')
    if any(not isinstance(v, (list, tuple)) or len(v) != width for v in values):
        raise ValueError('invalid record width')
    return [tuple(rational(x) for x in v) for v in values]


def quadratic_range(vertices, alpha=-4, beta=0, gamma=0):
    """Range of y*y+alpha*x+beta*y+gamma, x=A/C,y=B/C.

    `vertices` generates the ENTIRE admitted convex hull of (A,B,C).
    C must have one strict sign over that hull. Returns exact Fraction endpoints,
    original convex-combination witnesses, and the separate-axis relaxation.
    A supplied vertex list may describe an outer set rather than physical truth.
    """
    vs = rows(vertices, 3, MAX_VERTICES)
    alpha, beta, gamma = map(rational, (alpha,beta,gamma))
    cmin, cmax = min(v[2] for v in vs), max(v[2] for v in vs)
    result = {'denominator_range': (cmin,cmax),
              'physical_compatibility_checked': False,
              'vertex_count': len(vs)}
    if cmin <= 0 <= cmax:
        return {**result, 'status': 'UNRESOLVED_DENOMINATOR'}
    points = [(a/c,b/c) for a,b,c in vs]
    def value(x,y):
        return y*y+alpha*x+beta*y+gamma
    # Every candidate is a point on a segment in the joint image.
    # The min can be chosen on the boundary even when alpha is zero.
    candidates = [(value(x,y),i,i,F(0)) for i,(x,y) in enumerate(points)]
    min_rec, max_rec = min(candidates), max(candidates)
    for i,j in combinations(range(len(points)),2):
        x,y = points[i]; X,Y = points[j]
        dx,dy = X-x,Y-y
        if not dy:
            continue
        t = -(2*y*dy+alpha*dx+beta*dy)/(2*dy*dy)
        if 0 < t < 1:
            rec = (value(x+t*dx,y+t*dy),i,j,t)
            if rec[0] < min_rec[0]: min_rec = rec
    def witness(rec):
        _,i,j,t = rec
        # Image weights must be pulled back through the common denominator.
        if i == j:
            ids, weights = (i,), (F(1),)
        else:
            raw = ((1-t)/vs[i][2], t/vs[j][2])
            norm = sum(raw)
            ids, weights = (i,j), tuple(w/norm for w in raw)
        triple = tuple(sum(vs[i][k]*w for i,w in zip(ids,weights)) for k in range(3))
        return {'indices':ids, 'weights':weights, 'triple':triple}
    xmin,xmax = min(p[0] for p in points),max(p[0] for p in points)
    ymin,ymax = min(p[1] for p in points),max(p[1] for p in points)
    ys = [ymin*ymin+beta*ymin,ymax*ymax+beta*ymax]
    yc = -beta/2
    if ymin <= yc <= ymax:
        ys.append(yc*yc+beta*yc)
    xs = [alpha*xmin,alpha*xmax]
    return {**result,'status':'EXACT_DECLARED_RANGE','range':(min_rec[0],max_rec[0]),
            'separate_axis_range':(min(ys)+min(xs)+gamma,max(ys)+max(xs)+gamma),
            'minimum_witness':witness(min_rec),'maximum_witness':witness(max_rec)}


def balanced_reference_gap(ratios, k):
    """Three equally spaced compensated reference levels, ratio-box model.

    The physical gap is k^2*((B/C)^2-4*A/C) with C>0 and real gap>=0.
    `range` is the signed relaxed range; `nonnegative_range` intersects it
    with the required nonnegative target. Endpoint witnesses apply to the
    signed range, not a newly clipped endpoint or the complete physical model.
    """
    r = rows(ratios,2,3)
    k = rational(k)
    if len(r)!=3 or any(lo>hi for lo,hi in r) or k<=0:
        raise ValueError('expected three ordered intervals and positive known k')
    vs=[]
    for A,r1,r2 in product(*r):
        C=(r2-2*r1+A)/2;B=r1-A-C
        vs.append((A,B,C))
    cs=[v[2] for v in vs]
    if max(cs)<=0:
        return {'status':'INCOMPATIBLE_POSITIVE_CURVATURE','denominator_range':(min(cs),max(cs)),
                'physical_compatibility_checked':False}
    out=quadratic_range(vs)
    if 'range' not in out: return out
    scale=k*k
    out['scale']=scale
    for key in ('range','separate_axis_range'):
        out[key]=tuple(scale*v for v in out[key])
    lo,hi=out['range']
    if hi<0:
        out['status']='INCONSISTENT_NONNEGATIVE_TARGET'
        return out
    out['nonnegative_range']=(max(F(0),lo),hi)
    out['status']='CONDITIONAL_NONNEGATIVE_RANGE'
    return out


def jsonable(obj):
    if isinstance(obj,F):return str(obj)
    if isinstance(obj,dict):return {k:jsonable(v) for k,v in obj.items()}
    if isinstance(obj,(tuple,list)):return [jsonable(v) for v in obj]
    return obj


def unique_keys(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key')
        d[k]=v
    return d


def main(argv):
    if len(argv)!=2:
        print('usage: python shared_quadratic.py INPUT.json',file=sys.stderr);return 2
    try:
        with Path(argv[1]).open('rb') as f: raw=f.read(MAX_INPUT_BYTES+1)
        if len(raw)>MAX_INPUT_BYTES:raise ValueError('input too large')
        d=json.loads(raw,object_pairs_hook=unique_keys)
        if not isinstance(d,dict):raise ValueError('expected JSON object')
        mode=d.get('mode')
        if mode=='joint_vertices' and set(d)<={'mode','vertices','alpha','beta','gamma'} and 'vertices' in d:
            out=quadratic_range(d['vertices'],d.get('alpha',-4),d.get('beta',0),d.get('gamma',0))
        elif mode=='balanced_reference' and set(d)=={'mode','ratios','k'}:
            out=balanced_reference_gap(d['ratios'],d['k'])
        else:raise ValueError('invalid mode or input fields')
        print(json.dumps(jsonable(out),indent=2,sort_keys=True))
        return 0 if out['status'] in ('EXACT_DECLARED_RANGE','CONDITIONAL_NONNEGATIVE_RANGE') else 3
    except (ValueError,OSError,UnicodeError,TypeError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}));return 2

if __name__=='__main__':raise SystemExit(main(sys.argv))
