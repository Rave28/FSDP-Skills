#!/usr/bin/env python3
"""Small, exact-arithmetic helpers for declared uncertainty contracts.

No network, training, auto-calibration or real-world assurance. Each statistical
claim is conditional on the sampling, policy and reference assumptions in the
bundled reference. JSON input via stdin or an explicitly supplied local file.
"""
import argparse
import bisect
import json
import re
import sys
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

MAX_ROWS = 2000
MAX_FAMILY_DIM = 12
MAX_BYTES = 8 * 1024 * 1024
OVERALL = '__overall__'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(type(obj) is dict, 'expected an object')
    require(set(required) <= obj.keys() <= set(required) | set(optional),
            'missing or unexpected fields: expected ' + ', '.join(required))


def rational(v):
    require(type(v) in (str, int) and len(str(v)) <= 64,
            'use a rational string or integer, not a float or boolean')
    require(re.fullmatch(r'-?(?:[0-9]{1,19}(?:/[0-9]{1,7}|\.[0-9]{1,18})?)', str(v)) is not None,
            'rational must be integer, fraction, or plain decimal (no exponent)')
    try:
        q = F(v)
    except (ValueError, ZeroDivisionError):
        raise ValueError('invalid finite rational') from None
    require(abs(q.numerator) <= 10**18 and q.denominator <= 10**6,
            'rational outside supported magnitude or denominator')
    return q


def probability(v, interior=False):
    p = rational(v)
    require(0 < p < 1 if interior else 0 <= p <= 1,
            'probability outside required range')
    return p


def rows_list(v):
    require(type(v) is list and 0 < len(v) <= MAX_ROWS,
            'expected 1..2000 audit units')
    return v


def identifier(x):
    require(type(x) is str and bool(x.strip()) and len(x) <= 128,
            'identifier must be a nonempty string of at most 128 characters')
    return x


def names(v):
    require(type(v) is list and 0 < len(v) <= MAX_FAMILY_DIM,
            'expected 1..12 declared names')
    result = [identifier(x) for x in v]
    require(len(set(result)) == len(result) and OVERALL not in result,
            'duplicate or reserved name')
    return result


def conformal(d):
    fields(d, ('scores', 'alpha'), ('mode',))
    alpha = probability(d['alpha'], interior=True)
    scores = []
    uncertain = 0
    for v in rows_list(d['scores']):
        if type(v) is list:
            require(0 < len(v) <= 100, 'empty or oversized compatible score set')
            uncertain += len(v) > 1
            scores.append(max(rational(s) for s in v))
        else:
            scores.append(rational(v))
    n = len(scores)
    kq = (n+1)*(1-alpha)
    k = -(-kq.numerator // kq.denominator)
    return {'status': 'CONDITIONAL_SPLIT_CONFORMAL_THRESHOLD', 'n': n,
            'alpha': str(alpha), 'rank': k,
            'threshold': str(sorted(scores)[k-1]) if k <= n else None,
            'threshold_kind': 'FINITE' if k <= n else 'POSITIVE_INFINITY',
            'uncertain_score_rows': uncertain,
            'marginal_coverage_lower_under_assumptions': str(F(k, n+1)),
            'assumptions': 'fixed score; exchangeable true calibration and test scores; conservative score sets contain true calibration scores; inclusive threshold; no per-instance or conditional guarantee'}


@lru_cache(maxsize=256)
def binom_le(n, k, p):
    """Exact binomial lower tail; no floating-point decision boundary."""
    require(type(n) is int and 0 <= n <= MAX_ROWS and type(k) is int,
            'invalid binomial counts')
    require(0 <= p <= 1, 'invalid binomial probability')
    if k < 0:
        return F(0)
    if k >= n or p == 0:
        return F(1)
    if p == 1:
        return F(0)
    a, b = p.numerator, p.denominator
    c = b-a
    term = c**n
    total = term
    for i in range(k):
        term = term*(n-i)*a // ((i+1)*c)
        total += term
    return F(total, b**n)


def audit(d):
    fields(d, ('policies','groups','risk_limit','coverage_floor','failure_budget','rows'), ('mode',))
    policies, groups = names(d['policies']), names(d['groups'])
    r = probability(d['risk_limit'], interior=True)
    c = probability(d['coverage_floor'], interior=True)
    delta = probability(d['failure_budget'], interior=True)
    rows = rows_list(d['rows'])
    family_size = 2*len(policies)*(len(groups)+1)
    eta = delta/family_size
    counts = {(p,g):[0,0,0,0] for p in policies for g in [OVERALL]+groups}
    ids = set()
    for row in rows:
        fields(row, ('id','group','outcomes'))
        id_ = identifier(row['id'])
        require(id_ not in ids, 'duplicate audit unit id')
        ids.add(id_)
        g = identifier(row['group'])
        require(g in groups, 'undeclared group')
        fields(row['outcomes'], policies)
        for p in policies:
            state = row['outcomes'][p]
            require(type(state) is str and state in ('ok','error','unknown','abstain'),
                    'invalid policy outcome; classify all offered units explicitly')
            for scope in (OVERALL,g):
                x = counts[p,scope]
                x[0] += 1
                x[1] += state != 'abstain'
                x[2] += state == 'error'
                x[3] += state == 'unknown'
    results = []
    eligible = []
    for p in policies:
        passes = True
        for g in [OVERALL]+groups:
            n,m,e,u = counts[p,g]
            pe = binom_le(m,e+u,r) if m else None
            pc = 1-binom_le(n,m-1,c) if n else None
            risk_ok = pe is not None and pe <= eta
            coverage_ok = pc is not None and pc <= eta
            passes &= risk_ok and coverage_ok
            results.append({'policy':p,'group':g,'n':n,'accepted':m,
                            'errors_lower':e,'errors_upper':e+u,'unknown_accepted':u,
                            'empirical_coverage':str(F(m,n)) if n else None,
                            'empirical_accepted_error_interval':[str(F(e,m)),str(F(e+u,m))] if m else None,
                            'risk_pvalue_upper_approx':float(pe) if pe is not None else None,
                            'coverage_pvalue_approx':float(pc) if pc is not None else None,
                            'risk_criterion_met':risk_ok,'coverage_criterion_met':coverage_ok})
        if passes:
            eligible.append(p)
    return {'status':'CONDITIONAL_CRITERIA_MET' if eligible else 'NO_POLICY_MEETS_DECLARED_TESTS',
            'risk_limit':str(r),'coverage_floor':str(c),'failure_budget':str(delta),
            'family_size':family_size,'per_test_budget':str(eta),'eligible_policies':eligible,
            'results':results,
            'assumptions':'complete i.i.d. offered units with valid binary reference losses; all policies, groups, targets and audit design fixed independently of audit labels and units; no adaptive repeated audit or deployment shift; unknown accepted outcomes pessimistically counted as errors; simultaneous Bonferroni tests, not individual or posterior guarantees'}


def shift(d):
    fields(d, ('risk_upper','coverage_lower','tv_upper'), ('mode',))
    r=probability(d['risk_upper']); c=probability(d['coverage_lower']); t=probability(d['tv_upper'])
    require(c > 0,'positive source coverage lower bound required')
    return {'status':'CONDITIONAL_TV_TRANSPORT_BOUND',
            'target_risk_upper':str(min(F(1),r+t/c)),
            'target_coverage_lower':str(max(F(0),c-t)),
            'positive_coverage_guaranteed':c>t,
            'assumptions':'same fixed policy and loss event, valid source bounds, justified TV bound on joint offered-unit law (including truth, not just features); risk conditional on positive target acceptance; no TV estimation here'}


def probability_audit(d):
    fields(d, ('bins','rows'), ('mode',))
    require(type(d['bins']) is list and 2<=len(d['bins'])<=101, 'expected 2..101 bin edges')
    bins=[probability(x) for x in d['bins']]
    require(bins[0]==0 and bins[-1]==1 and all(a<b for a,b in zip(bins,bins[1:])),
            'bin edges must strictly increase from 0 to 1')
    n=len(rows_list(d['rows']))
    stats=[[0,F(0),0,0] for _ in bins[:-1]]
    blo=bhi=F(0)
    ids=set()
    for row in d['rows']:
        fields(row,('id','p','label'))
        id_=identifier(row['id']); require(id_ not in ids,'duplicate audit unit id');ids.add(id_)
        p=probability(row['p']);y=row['label']
        require(y is None or (type(y) is int and y in (0,1)),'label must be 0, 1 or null')
        k=min(len(bins)-2,bisect.bisect_right(bins,p)-1)
        a=stats[k];a[0]+=1;a[1]+=p;a[2]+=y==1;a[3]+=y is None
        losses=[(p-z)**2 for z in ((0,1) if y is None else (y,))]
        blo+=min(losses);bhi+=max(losses)
    out=[]
    for i,(m,ps,k,u) in enumerate(stats):
        out.append({'edges':[str(bins[i]),str(bins[i+1])], 'right_closed':i==len(stats)-1,
                    'count':m,'unknown':u,'mean_probability':str(ps/m) if m else None,
                    'frequency_bounds':[str(F(k,m)),str(F(k+u,m))] if m else None})
    return {'status':'DESCRIPTIVE_FINITE_SAMPLE_BOUNDS', 'n':n,'bins':out,
            'brier_lower':str(blo/n),'brier_upper':str(bhi/n),
            'assumptions':'unknown binary labels may vary independently for sharpness; shared label constraints can narrow bounds; these are realized sample ranges, not confidence intervals or population calibration tests'}


def run(d):
    require(type(d) is dict and type(d.get('mode')) is str,'declare mode')
    modes={'conformal':conformal,'policy-audit':audit,'shift':shift,'probability-audit':probability_audit}
    require(d['mode'] in modes,'unknown mode')
    return modes[d['mode']](d)


def unique_json(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate JSON key')
        d[k]=v
    return d


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',nargs='?',help='JSON file; default stdin')
    args=parser.parse_args()
    try:
        if args.input:
            with Path(args.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input exceeds 8 MiB')
        d=json.loads(raw,object_pairs_hook=unique_json)
        print(json.dumps(run(d),indent=2,allow_nan=False))
    except (ValueError,TypeError,OSError,OverflowError,RecursionError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':
    sys.exit(main())
