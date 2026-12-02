#!/usr/bin/env python3
"""Exact finite-prior envelopes and known-variance Gaussian contrast construction."""
import json
import re
import sys
from fractions import Fraction as F


def rational(x):
    if type(x) not in (str, int) or len(str(x)) > 200 or not re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+|\.[0-9]+)?',str(x)):
        raise ValueError('supply bounded exact integers or rational strings, not floats')
    try:
        return F(x)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError('invalid rational') from e


def fields(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError('unexpected or missing fields: ' + ','.join(keys))


def fiber(obj):
    fields(obj, ['groups'])
    groups = obj['groups']
    if not isinstance(groups, list) or not 1 <= len(groups) <= 200:
        raise ValueError('1..200 nonempty likelihood classes required')
    priors, likes, vals = [], [], []
    for g in groups:
        fields(g, ['prior', 'likelihood', 'targets'])
        p, l = rational(g['prior']), rational(g['likelihood'])
        t = g['targets']
        if not isinstance(t, list) or not 1 <= len(t) <= 200:
            raise ValueError('1..200 target values per class required')
        if p < 0 or l < 0:
            raise ValueError('negative prior mass or likelihood')
        priors.append(p); likes.append(l); vals.append(list(map(rational, t)))
    if sum(priors) != 1:
        raise ValueError('prior class masses must sum to one')
    evidence = sum(p*l for p,l in zip(priors, likes))
    if evidence == 0:
        raise ValueError('zero evidence: posterior undefined')
    weights = [p*l/evidence for p,l in zip(priors, likes)]
    lo = [min(range(len(t)), key=t.__getitem__) for t in vals]
    hi = [max(range(len(t)), key=t.__getitem__) for t in vals]
    low = sum(w*t[i] for w,t,i in zip(weights, vals, lo))
    high = sum(w*t[i] for w,t,i in zip(weights, vals, hi))
    return {'status':'EXACT_CONDITIONAL_ENVELOPE','evidence':str(evidence),
            'posterior_class_masses':list(map(str,weights)), 'lower':str(low), 'upper':str(high),
            'lower_witness_indices':lo,'upper_witness_indices':hi,
            'scope':'all independent conditional priors on supplied finite classes; likelihood constant within each class; not sampling uncertainty'}


def contrast(obj):
    # Optional exact dependency. Select a basis so rank-deficient nuisance is valid.
    import sympy as sp
    fields(obj, ['A','d','variance'])
    a,d,v = obj['A'],obj['d'],obj['variance']
    if not isinstance(a,list) or not 1 <= len(a) <= 80 or not isinstance(a[0],list):
        raise ValueError('A requires 1..80 rows')
    n,p = len(a),len(a[0])
    if p>20 or any(not isinstance(row,list) or len(row)!=p for row in a):
        raise ValueError('A must be rectangular with 0..20 columns')
    if not isinstance(d,list) or not isinstance(v,list) or len(d)!=n or len(v)!=n:
        raise ValueError('d and variance must match A rows')
    def q(x):
        r=rational(x); return sp.Rational(r.numerator,r.denominator)
    A=sp.Matrix(n,p,[q(x) for row in a for x in row])
    D=sp.Matrix([q(x) for x in d]); V=[q(x) for x in v]
    if any(x<=0 for x in V): raise ValueError('known diagonal variances must be positive')
    Rinv=sp.diag(*[1/x for x in V]); R=sp.diag(*V)
    _, piv=A.rref(); C=A[:,list(piv)] if piv else sp.zeros(n,0)
    resid=D-C*(C.T*Rinv*C).inv()*C.T*Rinv*D if piv else D
    w=Rinv*resid
    delta=(w.T*D)[0]; var=(w.T*R*w)[0]
    if A.T*w!=sp.zeros(p,1) or var!=delta or delta<0:
        raise ArithmeticError('exact projection certificate failed')
    return {'status':'DISTINGUISHABLE' if delta>0 else 'NO_NUISANCE_FREE_SIGNAL',
            'weights':[str(x) for x in w], 'noncentrality_squared':str(delta),
            'variance_of_weighted_sum':str(var),'nuisance_rank':len(piv),
            'scope':'known diagonal Gaussian covariance; fixed alternative mean shift; optimal standardized signal among nuisance-annihilating linear contrasts'}


def bridge(obj):
    fields(obj, ['n','mean','tau'])
    n=obj['n']; y=rational(obj['mean']); tau=rational(obj['tau'])
    if type(n) is not int or not 1<=n<=10**9 or tau<=0: raise ValueError('positive n and tau required')
    v=F(1,n+1); m=n*v*y
    return {'status':'EXACT_GAUSSIAN_BRIDGE','observable_posterior_mean':str(m),
            'observable_posterior_variance':str(v),'plus_target_mean':str(m),'minus_target_mean':str(-m),
            'target_variance':str(tau*tau+v),'training_bayes_factor':'1',
            'scope':'mu~N(0,1); beta|mu~N(+/-mu,tau^2); iid training y~N(mu,1); data likelihood independent of beta'}


def strict_pairs(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError('duplicate JSON key: '+k)
        obj[k]=v
    return obj


def main():
    if len(sys.argv)!=2: raise ValueError('usage: bayes_criticism.py input.json')
    with open(sys.argv[1],encoding='utf-8') as f: data=json.load(f,object_pairs_hook=strict_pairs)
    if not isinstance(data,dict): raise ValueError('object required')
    mode=data.pop('mode',None)
    funcs={'fiber':fiber,'contrast':contrast,'bridge':bridge}
    if mode not in funcs: raise ValueError('mode must be fiber, contrast, or bridge')
    print(json.dumps(funcs[mode](data),indent=2))

if __name__=='__main__':
    try: main()
    except (ValueError,TypeError,KeyError,OSError,ImportError,ArithmeticError) as e:
        print('ERROR: '+str(e),file=sys.stderr);sys.exit(2)
