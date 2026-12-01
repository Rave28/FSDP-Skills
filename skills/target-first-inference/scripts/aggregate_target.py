#!/usr/bin/env python3
"""Sharp affine target range over a rational box and one shared measurement band."""
import argparse
from fractions import Fraction as Q
import json
import sys
from affine_decision import rational


def pair(value):
    if not isinstance(value,list) or len(value)!=2:
        raise ValueError('Expected [lower, upper]')
    lo,hi=map(rational,value)
    if lo>hi: raise ValueError('Reversed interval')
    return lo,hi


def dot(c,x):
    return sum((c[k]*x[k] for k in c),Q(0))


def analyze(data):
    if not isinstance(data,dict) or set(data)!={'bounds','measurement','target'}:
        raise ValueError('Expected bounds, measurement and target')
    b,m,t=data['bounds'],data['measurement'],data['target']
    if not isinstance(b,dict) or not 1<=len(b)<=128 or any(not isinstance(k,str) or not k for k in b):
        raise ValueError('Declare 1..128 named box variables')
    if not isinstance(m,dict) or set(m)!={'coeffs','interval'} or not isinstance(t,dict) or set(t)!={'coeffs','intercept'}:
        raise ValueError('Expected measurement coefficients/interval and target coefficients/intercept')
    bounds={k:pair(v) for k,v in b.items()}
    def coeffs(d):
        if not isinstance(d,dict) or set(d)-set(bounds):
            raise ValueError('Coefficient names must be declared variables')
        return {k:rational(d.get(k,0)) for k in bounds}
    a,c=coeffs(m['coeffs']),coeffs(t['coeffs']);L,U=pair(m['interval']);base=rational(t['intercept'])
    low_state={k:lo if a[k]>=0 else hi for k,(lo,hi) in bounds.items()}
    widths={k:abs(a[k])*(hi-lo) for k,(lo,hi) in bounds.items()}
    min_measure=dot(a,low_state);max_measure=min_measure+sum(widths.values(),Q(0))
    lower=max(L,min_measure);upper=min(U,max_measure)
    result={'scope':'EXACT_RATIONAL_BOX_ONE_SHARED_MEASUREMENT_BAND',
            'physical_measurement_interval':[str(min_measure),str(max_measure)],
            'limits':'Continuous box, exact coefficients, one inclusive aggregate band. No inferred coupling, nonlinear or discrete side constraints, measurement calibration or confidence guarantee.'}
    if lower>upper:
        result.update(status='INCONSISTENT_DATA',reason='Disjoint attainable measurement and observed band')
        return result
    result['compatible_measurement_interval']=[str(lower),str(upper)]

    def extremum(sign):
        # Work in nonnegative measured increments of total width |a_i|(hi_i-lo_i).
        x=dict(low_state)
        active=[k for k in bounds if widths[k]>0]
        slope={k:sign*c[k]/a[k] for k in active}
        for k,(lo,hi) in bounds.items():
            if a[k]==0: x[k]=hi if sign*c[k]>0 else lo
        # For a fixed aggregate, greedy fill descending marginal target/measurement.
        # Choose the unconstrained profitable total, clipped into the feasible band.
        desired=sum((widths[k] for k in active if slope[k]>0),Q(0))
        remaining=max(lower-min_measure,min(upper-min_measure,desired))
        for k in sorted(active,key=lambda k:(-slope[k],k)):
            inc=min(widths[k],remaining);x[k]+=inc/a[k];remaining-=inc
        if remaining!=0: raise AssertionError('Incomplete feasible allocation')
        measured=dot(a,x);value=base+dot(c,x)
        # Independent dual evaluation: each possible break point and zero.
        # For every lambda, signed target <= this bound on every compatible state.
        def dual(lam):
            return sign*base+lam*(U if lam>=0 else L)+sum((max((sign*c[k]-lam*a[k])*lo,(sign*c[k]-lam*a[k])*hi) for k,(lo,hi) in bounds.items()),Q(0))
        multipliers={Q(0),*slope.values()}
        lam=min(multipliers,key=lambda q:(dual(q),abs(q),q))
        certificate=dual(lam)
        if not L<=measured<=U or not all(lo<=x[k]<=hi for k,(lo,hi) in bounds.items()) or certificate!=sign*value:
            raise AssertionError('Primal/dual certificate mismatch')
        return value,{'state':{k:str(x[k]) for k in bounds},'measurement':str(measured),'target':str(value),'orientation':sign,'multiplier':str(lam),'oriented_dual_bound':str(certificate)}

    lo,lc=extremum(-1);hi,hc=extremum(1)
    if lo>hi: raise AssertionError('Reversed target range')
    sign=('ZERO' if lo==hi==0 else 'POSITIVE' if lo>0 else 'NEGATIVE' if hi<0 else 'NONNEGATIVE' if lo==0 else 'NONPOSITIVE' if hi==0 else 'MIXED')
    result.update(status='TARGET_IDENTIFIED' if lo==hi else 'TARGET_BOUNDED',target_interval=[str(lo),str(hi)],sign=sign,lower=lc,upper=hc)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--input',required=True);args=parser.parse_args()
    try:
        with open(args.input,encoding='utf-8') as f: result=analyze(json.load(f))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print(json.dumps({'status':'INPUT_ERROR','error':str(exc)}),file=sys.stderr);return 2
    print(json.dumps(result,indent=2));return 0


if __name__=='__main__': sys.exit(main())
