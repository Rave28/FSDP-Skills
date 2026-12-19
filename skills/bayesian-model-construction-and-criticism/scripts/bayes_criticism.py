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


def _rref_pivots(a):
    """Pivot column indices of the exact reduced row echelon form of a."""
    m=[row[:] for row in a]; n=len(m); p=len(m[0]) if n else 0
    pivots=[]; r=0
    for c in range(p):
        pivot=next((i for i in range(r,n) if m[i][c]!=0),None)
        if pivot is None: continue
        m[r],m[pivot]=m[pivot],m[r]
        scale=m[r][c]; m[r]=[x/scale for x in m[r]]
        for i in range(n):
            if i!=r and m[i][c]!=0:
                factor=m[i][c]; m[i]=[x-factor*y for x,y in zip(m[i],m[r])]
        pivots.append(c); r+=1
        if r==n: break
    return pivots


def _inverse(a):
    """Exact inverse of a square rational matrix by Gauss-Jordan elimination."""
    n=len(a)
    m=[row[:]+[F(int(i==j)) for j in range(n)] for i,row in enumerate(a)]
    for c in range(n):
        pivot=next((i for i in range(c,n) if m[i][c]!=0),None)
        if pivot is None: raise ArithmeticError('singular exact matrix')
        m[c],m[pivot]=m[pivot],m[c]
        scale=m[c][c]; m[c]=[x/scale for x in m[c]]
        for i in range(n):
            if i!=c and m[i][c]!=0:
                factor=m[i][c]; m[i]=[x-factor*y for x,y in zip(m[i],m[c])]
    return [row[n:] for row in m]


def contrast(obj):
    # Exact rational arithmetic with the standard library only: no sympy needed.
    fields(obj, ['A','d','variance'])
    a,d,v = obj['A'],obj['d'],obj['variance']
    if not isinstance(a,list) or not 1 <= len(a) <= 80 or not isinstance(a[0],list):
        raise ValueError('A requires 1..80 rows')
    n,p = len(a),len(a[0])
    if p>20 or any(not isinstance(row,list) or len(row)!=p for row in a):
        raise ValueError('A must be rectangular with 0..20 columns')
    if not isinstance(d,list) or not isinstance(v,list) or len(d)!=n or len(v)!=n:
        raise ValueError('d and variance must match A rows')
    A=[[rational(x) for x in row] for row in a]
    D=[rational(x) for x in d]; V=[rational(x) for x in v]
    if any(x<=0 for x in V): raise ValueError('known diagonal variances must be positive')
    piv=_rref_pivots(A) if p else []
    if piv:
        C=[[row[c] for c in piv] for row in A]; k=len(piv)
        gram=[[sum(C[i][x]*C[i][y]/V[i] for i in range(n)) for y in range(k)] for x in range(k)]
        gram_inv=_inverse(gram)
        rhs=[sum(C[i][x]*D[i]/V[i] for i in range(n)) for x in range(k)]
        coef=[sum(gram_inv[x][y]*rhs[y] for y in range(k)) for x in range(k)]
        resid=[D[i]-sum(C[i][x]*coef[x] for x in range(k)) for i in range(n)]
    else:
        resid=D[:]
    w=[resid[i]/V[i] for i in range(n)]
    delta=sum(w[i]*D[i] for i in range(n))
    var=sum(w[i]*w[i]*V[i] for i in range(n))
    if any(sum(A[i][c]*w[i] for i in range(n))!=0 for c in range(p)) or var!=delta or delta<0:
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
