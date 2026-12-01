"""Exact logical support of finite binary potential outcomes; no randomization inference."""
import itertools
import json
import sys
from pathlib import Path


def need(ok, message):
    if not ok:
        raise ValueError(message)


def support(assignment, outcomes, strata):
    need(type(assignment) is list and 1 <= len(assignment) <= 10000, 'bounded unit list')
    n = len(assignment)
    need(all(type(z) is int and z in (0, 1) for z in assignment), 'binary assignment')
    need(type(outcomes) is list and len(outcomes) == n and all(y is None or type(y) is int and y in (0, 1) for y in outcomes), 'binary factual outcomes or null')
    need(type(strata) is list and strata and all(type(g) is list and g and all(type(i) is int for i in g) for g in strata), 'nonempty stratum lists')
    need(sorted(i for g in strata for i in g) == list(range(n)), 'strata must partition actual units')
    choices = [[(a, b) for a, b in itertools.product((0, 1), repeat=2) if y is None or (a, b)[z] == y] for z, y in zip(assignment, outcomes)]
    lo = [min(c, key=lambda w: w[1]-w[0]) for c in choices]
    hi = [max(c, key=lambda w: w[1]-w[0]) for c in choices]
    ranges = [[sum(w[i][1]-w[i][0] for i in g) for w in (lo, hi)] for g in strata]
    return {'status':'EXACT_LOGICAL_SUPPORT','total_ranges':ranges,'population_total_range':[sum(r[k] for r in ranges) for k in (0,1)],'lower_witness':lo,'upper_witness':hi,'scope':'Finite binary potential outcomes under consistency and no interference only. Every integer vector in the product of ranges is attainable; not a confidence set or a population-law identification result.'}


def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'duplicate JSON key');d[k]=v
    return d

def main():
    try:
        with Path(sys.argv[1]).open('rb') as f:
            b=f.read(1024*1024+1)
        need(len(b)<=1024*1024,'input limit')
        d=json.loads(b,object_pairs_hook=unique)
        need(type(d) is dict and set(d)=={'assignment','outcomes','strata'},'input schema')
        print(json.dumps(support(**d),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,IndexError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
