"""Exact finite-tier synthesis for scalar adjustment after partial exact observation."""
from fractions import Fraction as F
from itertools import product
from math import prod
from exact_io import arr, vec, keys, integer, q, cli

SCOPE = ('Affine box model; tiers chosen before errors; exact selected primitive observations; '
         'one common per-unit scalar adjustment before unobserved errors are known.')


def corner(a, r):
    return [v if k >= 0 else -v for k, v in zip(a, r)]


def radius(a, r):
    return sum((abs(k)*v for k, v in zip(a, r)), F(0))


def affine(row, x):
    return F(row['offset']) + sum((F(k)*v for k, v in zip(row['coefficients'], x)), F(0))


def run(d):
    keys(d, ['design_interval','nominal','adjustment','sensitivity','limits','tiers','observed'], ['weights'])
    lo, hi = vec(d['design_interval'], 2)
    if lo > hi: raise ValueError('reversed design interval')
    n = integer(len(arr(d['tiers'])), 1, 12)
    opts = [sorted(set(vec(t, nonnegative=True))) for t in d['tiers']]
    for t in opts: integer(len(t), 1, 12)
    total = prod(map(len, opts))
    m = integer(len(arr(d['nominal'])), 1, 32)
    b, c = vec(d['nominal'], m), vec(d['adjustment'], m)
    A = [vec(t, n) for t in arr(d['sensitivity'], m)]
    limits = [vec(t, 2) for t in arr(d['limits'], m)]
    if any(l > u for l, u in limits): raise ValueError('reversed functional limit')
    w = vec(d.get('weights', [1]*n), n, True)
    if not any(w): raise ValueError('at least one positive weight')
    O = [integer(j, 0, n-1) for j in arr(d['observed'])]
    if len(set(O)) != len(O): raise ValueError('duplicate observed index')
    H = [j for j in range(n) if j not in O]
    # Bound finite enumeration explicitly; no approximate fallback or silent truncation.
    pairs = (1 + sum(v != 0 for v in c))**2
    if total > 100000 or total*(pairs+m)*max(1,n) > 4000000:
        raise ValueError('recourse work limit exceeded')
    zeros = [F(0)]*len(O)
    best = None; feasible = ties = 0; first_rejection = None
    for r in product(*opts):
        ro = [r[j] for j in O]
        lower = [{'source':'design.lower','offset':lo,'coefficients':zeros}]
        upper = [{'source':'design.upper','offset':hi,'coefficients':zeros}]
        constants = []; rejection = None
        for i, (bi, ci, ai, (L,U)) in enumerate(zip(b,c,A,limits)):
            hidden = sum((abs(ai[j])*r[j] for j in H), F(0))
            if ci == 0:
                rad = radius(ai, r)
                bound = [bi-rad, bi+rad]
                constants.append({'row':i,'interval':bound})
                if bound[0]<L or bound[1]>U:
                    sign = -1 if bound[0]<L else 1
                    rejection={'kind':'CONSTANT_ROW','row':i,'gap':L-bound[0] if sign<0 else bound[1]-U,
                               'primitive_witness':[sign*v for v in corner(ai,r)]}
                    break
                continue
            p, qv = (L+hidden-bi)/ci, (U-hidden-bi)/ci
            k = [-ai[j]/ci for j in O]
            # The sign of c determines which functional bound is lower in s.
            lower.append({'source':f'row[{i}].'+('lower' if ci>0 else 'upper'),
                          'offset':p if ci>0 else qv,'coefficients':k})
            upper.append({'source':f'row[{i}].'+('upper' if ci>0 else 'lower'),
                          'offset':qv if ci>0 else p,'coefficients':k})
        limiting = None
        if rejection is None:
            for a in lower:
                for z in upper:
                    k = [x-y for x,y in zip(a['coefficients'],z['coefficients'])]
                    gap = a['offset']-z['offset']+radius(k,ro)
                    if limiting is None or gap > limiting['gap']:
                        x = corner(k,ro)
                        limiting={'kind':'PAIR_GAP','lower':a['source'],'upper':z['source'],
                                  'gap':gap,'observed_witness':x,
                                  'lower_at_witness':affine(a,x),'upper_at_witness':affine(z,x)}
            if limiting['gap']>0: rejection=limiting
        if rejection is not None:
            if first_rejection is None: first_rejection=dict(rejection,halfwidths=r)
            continue
        feasible+=1;score=sum((a*v for a,v in zip(w,r)),F(0))
        if best is None or score>best['objective']:
            best={'objective':score,'selected_halfwidths':r,'lower':lower,'upper':upper,
                  'constant_rows':constants,'limiting_pair':limiting};ties=1
        elif score==best['objective']:ties+=1
    result={'status':'OPTIMAL_OFFERED_TIERS' if best else 'NO_FEASIBLE_OFFERED_TIERS',
            'scope':SCOPE,'observed':O,'unobserved':H,'evaluated':total,'feasible_tier_combinations':feasible}
    if best:
        result.update(best,optimal_tier_combinations=ties)
    else:
        result['example_rejection']=first_rejection
    return result


def evaluate(result, observation):
    """Evaluate a trusted result from run (or its exact serialized representation).

    This is not an authenticity checker for externally supplied policies.
    """
    if result.get('status')!='OPTIMAL_OFFERED_TIERS': raise ValueError('no feasible policy')
    O=result['observed']; x=[v if isinstance(v,F) else q(v) for v in arr(observation,len(O))]
    if any(abs(v)>F(result['selected_halfwidths'][j]) for j,v in zip(O,x)):
        raise ValueError('observation outside admitted box')
    l=max(affine(a,x) for a in result['lower']);u=min(affine(a,x) for a in result['upper'])
    if l>u: raise ValueError('invalid policy interval')
    return {'interval':[l,u],'adjustment':(l+u)/2}


if __name__=='__main__':cli(run)
