"""Exact worst-case scalar target error for centered bounded-state, fixed-readout designs.

One centered prior aggregate band and one offered scalar readout, rational data,
independent full-interval final reading error, static state. No physical admission.
"""
import argparse
import json
from fractions import Fraction as F
from itertools import combinations, product

MAX_DIM = 8
MAX_CANDIDATES = 32


def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, F)):
        raise ValueError('Use exact integers, rational strings or Fraction objects')
    try:
        return F(x)
    except (ValueError, ZeroDivisionError, TypeError) as exc:
        raise ValueError('Invalid rational') from exc


def dot(a,b):
    return sum((x*y for x,y in zip(a,b)), F(0))


def vector(v,n):
    if not isinstance(v,(list,tuple)) or len(v)!=n:
        raise ValueError('Vector dimension mismatch')
    return tuple(map(rational,v))


def intersection(p,q):
    a,b,c=p;d,e,f=q; det=a*e-b*d
    if det:
        return (c*e-b*f)/det,(a*f-c*d)/det
    return None


def certify(radii, a, delta, c, h, eta):
    """Return matched primal/dual certificates for the uniform minimax radius.

    x denotes deviation from a known center. |x_i|<=r_i, |a*x|<=delta,
    y=h*x+e with |e|<=eta. The target is c*x. Add back known center
    offsets when using actual coordinates. No arbitrary asymmetry, correlated
    measurement errors, uncertain gain, state changes or timing are modeled.
    """
    if not isinstance(radii,(list,tuple)) or not 1<=len(radii)<=MAX_DIM:
        raise ValueError('Supported dimension is 1 through 8')
    n=len(radii); r=vector(radii,n);a=vector(a,n);c=vector(c,n);h=vector(h,n)
    delta,eta=rational(delta),rational(eta)
    if min(r+(delta,eta))<0: raise ValueError('Bounds must be nonnegative')
    # Minimize the convex piecewise-affine dual at a vertex of its line
    # arrangement. The coordinate axes ensure pointed cells, even in degeneracies.
    lines=[(F(1),F(0),F(0)),(F(0),F(1),F(0))]
    lines.extend((u,v,t) for u,v,t in zip(a,h,c) if u or v)
    def upper(pair):
        l,m=pair
        return delta*abs(l)+eta*abs(m)+sum(s*abs(t-l*u-m*v) for s,t,u,v in zip(r,c,a,h))
    points=set()
    for l1,l2 in combinations(lines,2):
        p=intersection(l1,l2)
        if p is not None: points.add(p)
    lam,mu=min(points,key=lambda p:(upper(p),p));R=upper((lam,mu))
    # Reconstruct an attained witness. A vertex has at most two coordinates
    # away from their box boundaries. Enumerate those free indices and active
    # independent slab rows; zero radii and duplicate rows cause no problem.
    rows=(a,h); limits=(delta,eta); witness=None
    for k in range(min(2,n)+1):
        if witness is not None: break
        for free in combinations(range(n),k):
            if witness is not None: break
            fixed=tuple(i for i in range(n) if i not in free)
            for signs in product((-1,1),repeat=len(fixed)):
                if witness is not None: break
                d=[F(0)]*n
                for i,s in zip(fixed,signs): d[i]=r[i]*s
                for active in combinations(range(2),k):
                    if witness is not None: break
                    for sides in product((-1,1),repeat=k):
                        rhs=[limits[j]*s-dot(rows[j],d) for j,s in zip(active,sides)]
                        if k==1:
                            v=rows[active[0]][free[0]]
                            if not v: continue
                            vals=(rhs[0]/v,)
                        elif k==2:
                            vals=intersection(tuple(rows[active[0]][i] for i in free)+(rhs[0],),tuple(rows[active[1]][i] for i in free)+(rhs[1],))
                            if vals is None: continue
                        else: vals=()
                        candidate=d.copy()
                        for i,v in zip(free,vals): candidate[i]=v
                        if any(abs(v)>b for v,b in zip(candidate,r)): continue
                        if abs(dot(a,candidate))>delta or abs(dot(h,candidate))>eta: continue
                        if dot(c,candidate)==R:
                            witness=tuple(candidate);break
    if witness is None: raise ArithmeticError('No matching primal witness; no certificate issued')
    return {'radius':R,'width':2*R,'witness':witness,'multipliers':(lam,mu),
            'estimator_gain':mu,'common_record_errors':(-dot(h,witness),dot(h,witness))}


def compare(radii,a,delta,c,candidates):
    """Select all offered single-readout minimizers; keep no-read baseline."""
    if not isinstance(candidates,dict) or not 1<=len(candidates)<=MAX_CANDIDATES:
        raise ValueError('Provide 1 through 32 offered candidates')
    baseline=certify(radii,a,delta,c,[0]*len(radii),0)
    results={}
    for key,value in candidates.items():
        if not isinstance(key,str) or not key or not isinstance(value,(list,tuple)) or len(value)!=2:
            raise ValueError('Candidate must have a name and (row,error bound)')
        results[key]=certify(radii,a,delta,c,*value)
    best=min(v['radius'] for v in results.values())
    return {'baseline':baseline,'candidates':results,
            'best':tuple(sorted(k for k,v in results.items() if v['radius']==best)),
            'strict_improvement':best<baseline['radius']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True);args=p.parse_args()
    with open(args.input,encoding='utf-8') as f: data=json.load(f)
    print(json.dumps(compare(**data),default=str,indent=2,sort_keys=True))

if __name__=='__main__': main()
