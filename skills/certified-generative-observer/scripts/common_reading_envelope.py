#!/usr/bin/env python3
"""Exact common-reading envelope for a declared rational family.

Requires SymPy. Does not infer physical admissibility or optimize the setting.
Readings/query are rational JSON integers/strings; union endpoints may be
uniquely isolated real algebraic roots. See the associated reference.
"""
import argparse
from functools import cmp_to_key
import json
import re
from pathlib import Path
import sympy as s

x, h = s.symbols('x h', real=True)


def rational(v):
    if isinstance(v, bool) or not isinstance(v, (int, str)):
        raise ValueError('use integer or rational string, not float or bool')
    token = str(v)
    if not re.fullmatch(r'[+-]?\d+(?:/[1-9]\d*|\.\d+)?', token):
        raise ValueError('invalid exact rational: ' + token)
    return s.Rational(token)


def analyze(readings, h_interval, query):
    """Return polynomial, exact candidate parameters and pointwise envelope.

    Premise: R_h(x)=P_h(x)/(1+h*x)^d; d=len(readings)-1 and deg_x(P)<=d.
    The supplied interval is the entire admitted parameter set for this call.
    Treat returned Min/Max expressions as exact symbolic values, not estimates.
    """
    if not isinstance(readings, (list, tuple)) or len(readings)<2:
        raise ValueError('at least two readings required')
    if any(not isinstance(row,(list,tuple)) or len(row)!=2 for row in readings):
        raise ValueError('readings must be pairs')
    pts=[(rational(a),rational(b)) for a,b in readings]
    nodes=[a for a,_ in pts]
    if len(set(nodes))!=len(nodes) or any(a<=0 for a in nodes):
        raise ValueError('distinct positive settings required')
    if not isinstance(h_interval,(list,tuple)) or len(h_interval)!=2:
        raise ValueError('one closed parameter interval required')
    lo,hi=map(rational,h_interval)
    q=rational(query)
    if lo<0 or hi<lo or q<0:
        raise ValueError('ordered nonnegative h interval and query required')
    d=len(pts)-1
    # Lagrange interpolation: uniquely determined in x at each h.
    P=s.expand(sum(r*(1+h*a)**d*s.prod((x-b)/(a-b) for b in nodes if b!=a)
                   for a,r in pts))
    A_prime=s.expand(s.diff(P.subs(x,0),h))
    K=s.prod((x-a)/(-a) for a in nodes)
    residual=s.expand((1+h*x)*s.diff(P,h)-d*x*P-A_prime*K)
    if residual!=0:
        raise ArithmeticError('derivative factor certificate failed')
    candidates=[lo]
    if lo!=hi:
        if A_prime!=0:
            candidates.extend(r for r in s.Poly(A_prime,h).real_roots(multiple=True)
                              if bool(lo<r<hi))
        candidates.append(hi)
    candidates=list(dict.fromkeys(candidates))
    Rq=P.subs(x,q)/(1+h*q)**d
    vals=[s.simplify(Rq.subs(h,c)) for c in candidates]
    return {'degree':d,'numerator':P,'A_prime':A_prime,
            'candidate_parameters':candidates,'candidate_values':vals,
            'lower':s.Min(*vals),'upper':s.Max(*vals),
            'derivative_factor_residual':residual}


def compare(a, b):
    """Compare real algebraic numbers; stop rather than guess an ordering."""
    delta = s.simplify(a - b)
    if delta.is_zero is True:
        return 0
    if delta.is_negative is True:
        return -1
    if delta.is_positive is True:
        return 1
    raise ValueError('algebraic order unresolved; use an exact domain proof')


def endpoint(value):
    """A rational or a uniquely isolated distinct real root, never eval input."""
    if not isinstance(value, dict):
        return rational(value)
    if set(value) != {'polynomial', 'isolation'}:
        raise ValueError('endpoint requires polynomial and isolation')
    coeffs, interval = value['polynomial'], value['isolation']
    if not isinstance(coeffs, (list, tuple)) or not 2 <= len(coeffs) <= 17:
        raise ValueError('endpoint polynomial degree must be 1..16')
    coeffs = list(map(rational, coeffs))
    if coeffs[0] == 0:
        raise ValueError('endpoint polynomial needs nonzero leading coefficient')
    if not isinstance(interval, (list, tuple)) or len(interval) != 2:
        raise ValueError('two rational isolation bounds required')
    lo, hi = map(rational, interval)
    if lo >= hi:
        raise ValueError('strictly ordered isolation bounds required')
    poly = s.Poly.from_list(coeffs, h)
    roots = [r for r, _ in poly.real_roots(multiple=False)
             if compare(lo, r) < 0 and compare(r, hi) < 0]
    if len(roots) != 1:
        raise ValueError('isolation must contain exactly one distinct real root')
    return roots[0]


def normalize_intervals(intervals):
    if not isinstance(intervals, (list, tuple)) or not intervals:
        raise ValueError('nonempty finite interval union required')
    pairs = []
    for interval in intervals:
        if not isinstance(interval, (list, tuple)) or len(interval) != 2:
            raise ValueError('each closed interval needs two endpoints')
        lo, hi = map(endpoint, interval)
        if compare(lo, s.S.Zero) < 0 or compare(hi, lo) < 0:
            raise ValueError('ordered nonnegative parameter intervals required')
        pairs.append([lo, hi])
    pairs.sort(key=cmp_to_key(lambda a, b: compare(a[0], b[0])))
    merged = []
    for lo, hi in pairs:
        if merged and compare(lo, merged[-1][1]) <= 0:
            if compare(hi, merged[-1][1]) > 0:
                merged[-1][1] = hi
        else:
            merged.append([lo, hi])
    return merged


def analyze_union(readings, h_intervals, query):
    """Exact extrema and continuous images of admitted closed components.

    Component images can overlap or leave gaps; lower/upper are only their hull.
    Algebraic endpoints use rational polynomial coefficients (descending order)
    and an open rational interval isolating a unique distinct real root.
    """
    intervals = normalize_intervals(h_intervals)
    # Reuse the existing family construction, validation and factor certificate.
    out = analyze(readings, [0, 0], query)
    d, P, A_prime = (out[k] for k in ('degree', 'numerator', 'A_prime'))
    q = rational(query)
    roots = [] if A_prime == 0 else [r for r, _ in s.Poly(A_prime, h).real_roots(multiple=False)]
    Rq = P.subs(x, q)/(1+h*q)**d
    components, params, values = [], [], []
    for lo, hi in intervals:
        candidates = [lo]
        if compare(lo, hi) < 0:
            candidates.extend(r for r in roots if compare(lo, r) < 0 and compare(r, hi) < 0)
            candidates.append(hi)
        vals = [s.simplify(Rq.subs(h, c)) for c in candidates]
        ordered = sorted(vals, key=cmp_to_key(compare))
        components.append({'h_interval': [lo, hi], 'candidate_parameters': candidates,
                           'candidate_values': vals, 'lower': ordered[0], 'upper': ordered[-1]})
        params.extend(candidates)
        values.extend(vals)
    ordered = sorted(values, key=cmp_to_key(compare))
    return {**out, 'candidate_parameters': params, 'candidate_values': values,
            'lower': ordered[0], 'upper': ordered[-1], 'components': components}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fixture',type=Path)
    a=p.parse_args()
    data=json.loads(a.fixture.read_text())
    if ('h_interval' in data) == ('h_intervals' in data):
        p.error('supply exactly one of h_interval or h_intervals')
    if 'h_interval' in data:
        out=analyze(data['readings'],data['h_interval'],data['query'])
    else:
        out=analyze_union(data['readings'],data['h_intervals'],data['query'])
    def convert(v):
        if isinstance(v, dict):
            return {k:convert(w) for k,w in v.items()}
        if isinstance(v,list):
            return [convert(i) for i in v]
        return str(v)
    print(json.dumps({**{k:convert(v) for k,v in out.items()},
        'scope':('Exact pointwise envelope on supplied interval; ' if 'h_interval' in data else 'Exact pointwise envelope on supplied interval union; ') + 'no physical admission, global design optimization or method-effect claim.'},indent=2))

if __name__=='__main__':main()
