#!/usr/bin/env python3
"""Exact algebraic feasibility for a shared positive log-radius gap.
Not an analytic interpolation theorem or a Lean proof checker.
"""
import argparse,json
from fractions import Fraction as F
from pathlib import Path

def rat(v):
    if type(v) not in (str,int) or len(str(v))>128:raise ValueError('bounded exact rational required')
    try:return F(v)
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e

def solve(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=256:raise ValueError('1..256 constraints required')
    low,high=F(0),None
    lower_rows,upper_rows,impossible=[],[],[]
    for i,row in enumerate(rows):
        if not isinstance(row,dict) or set(row)!={'inner','outer','target','gap'}:raise ValueError('invalid constraint')
        p,q,t,L=(rat(row[k]) for k in ('inner','outer','target','gap'))
        if L<=0:raise ValueError('outer log-gap must be positive')
        a,b=q-t,(t-p)*L
        if a>0:
            h=b/a
            if high is None or h<high:high,upper_rows=h,[i]
            elif h==high:upper_rows.append(i)
        elif a<0:
            l=b/a
            if l>low:low,lower_rows=l,[i]
            elif l==low:lower_rows.append(i)
        elif b<0:impossible.append(i)
    feasible=not impossible and (high is None or (high>0 and low<=high))
    witness=None
    if feasible:witness=low if low>0 else (high/2 if high is not None else F(1))
    return {'status':'FEASIBLE' if feasible else 'INFEASIBLE','lower':str(low),'lower_open':low==0,'upper':None if high is None else str(high),'witness':None if witness is None else str(witness),'lower_rows':lower_rows,'upper_rows':upper_rows,'constant_conflicts':impossible,'scope':'EXACT_DECLARED_LOG_GAP_BUDGET_ONLY'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args();print(json.dumps(solve(json.loads(a.input.read_text())),indent=2,sort_keys=True))
