"""Sharp finite-horizon raw bounds for exact positive decays plus one polynomial.
Use the principal-profile helper; never treat forbidden endpoints as physical lifts.
"""
import json
import sys
from fractions import Fraction as F
from math import comb
from positive_moment_envelope import exact, moment, solve as moment_envelope


def nodes(rows):
    return [(F(q),F(w)) for q,w in rows]


def raw_series(prefix, profile, m, n):
    """Inverse of (I-E)^m; also defined for limiting transformed profiles."""
    y=list(prefix)
    for i in range(n-m+1):
        d=moment(profile,i)
        y.append((-1)**m*(d-sum((-1)**j*comb(m,j)*y[i+j] for j in range(m))))
    return y


def lift(prefix,profile,m):
    if any(not 0<q<1 or w<=0 for q,w in profile):
        raise ValueError('original positive finite-amplitude profile requires interior decay factors')
    b=[(q,w/(1-q)**m) for q,w in profile]
    residual=[prefix[i]-moment(b,i) for i in range(m)]
    coeff=[sum((-1)**(j-i)*comb(j,i)*residual[i] for i in range(j+1)) for j in range(m)]
    return {'polynomial_newton':list(map(str,coeff)),
            'components':[[str(q),str(w)] for q,w in b]}


def solve(data):
    required={'order','readings','support','indices'}
    if type(data)!=dict or not required<=set(data) or set(data)-required-{'boundary'}:
        raise ValueError('input fields')
    m=data['order']; indices=data['indices']
    if type(m)!=int or not 0<=m<=16:
        raise ValueError('order must be an integer in 0..16')
    if type(data['readings'])!=list or len(data['readings'])!=m+3:
        raise ValueError('require exactly m+3 equally spaced raw readings')
    if type(indices)!=list or not indices or any(type(n)!=int or not m+3<=n<=m+1000 for n in indices):
        raise ValueError('target indices must be in m+3..m+1000')
    if type(data['support'])!=list or len(data['support'])!=2:
        raise ValueError('two support endpoints required')
    l,u=map(exact,data['support']); boundary=data.get('boundary','open')
    if not 0<=l<u<=1 or boundary not in ('open','closed') or (boundary=='closed' and not 0<l<u<1):
        raise ValueError('original decay support must lie in (0,1); endpoints 0,1 may only be open')
    y=list(map(exact,data['readings'])); prefix=y[:m]
    d=[sum((-1)**j*comb(m,j)*y[i+j] for j in range(m+1)) for i in range(3)]
    scope='exact finite positive decay mixture; common polynomial of degree < order; finite horizon'
    base={'moments':list(map(str,d)),'scope':scope}
    if d[0]<=0:
        return dict(base,status='INCONSISTENT')
    r=moment_envelope(dict(moments=base['moments'],support=list(map(str,(l,u))),powers=[3],boundary=boundary))
    if r['status']=='INCONSISTENT':
        return dict(base,status='INCONSISTENT')
    keys=('upper_profile','lower_profile') if m%2 else ('lower_profile','upper_profile')
    profiles=[nodes(r[k]) for k in keys]
    ys=[raw_series(prefix,p,m,max(indices)) for p in profiles]
    if any(a[:m+3]!=y for a in ys):
        raise ArithmeticError('moment-to-original reconstruction failed')
    attainable=r['profiles_admissible']
    bounds=[dict(index=n,lower=str(ys[0][n]),upper=str(ys[1][n]),
                 lower_attained=attainable,upper_attained=attainable) for n in indices]
    return dict(base,status=r['status'],bounds=bounds,
                attaining_models=dict(zip(('lower','upper'),(lift(prefix,p,m) for p in profiles))) if attainable else None,
                approximating_models=[dict(zip(('lower','upper'),(lift(prefix,nodes(a[k]),m) for k in keys)))
                                      for a in r['interior_approximants']],
                transformed_profiles=dict(zip(('raw_lower','raw_upper'),(r[k] for k in keys))))


if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: raw_moment_envelope.py INPUT.json')
    try:
        with open(sys.argv[1],encoding='utf-8') as f:r=solve(json.load(f))
        print(json.dumps(r,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError) as e:raise SystemExit(f'INVALID_INPUT: {e}')
