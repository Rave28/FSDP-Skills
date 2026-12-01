#!/usr/bin/env python3
"""Conditional exact contrasts for a shared affine gain and quadratic nuisance.
No hardware access; see references/coded-coefficient-reference.md.
"""
import argparse
import itertools
import json
import sys
from fractions import Fraction as F
from pathlib import Path
from measurement import number, vec, require, fields, dot, as_strings, unique_pairs, MAX_BYTES

MAX_READS = 12


def solve_rows(rows, targets):
    """Solve row equations with several RHS; set free variables to zero."""
    n = len(rows[0]); k = len(targets[0])
    a = [list(map(F, r))+list(map(F, b)) for r,b in zip(rows,targets)]
    pivots=[]; i=0
    for j in range(n):
        p=next((p for p in range(i,len(a)) if a[p][j]),None)
        if p is None: continue
        a[i],a[p]=a[p],a[i]
        d=a[i][j]; a[i]=[x/d for x in a[i]]
        for p in range(len(a)):
            if p!=i and a[p][j]:
                d=a[p][j]; a[p]=[x-d*y for x,y in zip(a[p],a[i])]
        pivots.append(j);i+=1
        if i==len(a): break
    if any(not any(row[:n]) and any(row[n:]) for row in a): return None
    ans=[[F(0)]*n for _ in range(k)]
    for row,p in enumerate(pivots):
        for col in range(k): ans[col][p]=a[row][n+col]
    assert all(dot(w,r)==b[c] for c,w in enumerate(ans) for r,b in zip(rows,targets))
    return tuple(ans)


def compile_weights(t,v,z,unknown_voltage_offset=False):
    n=len(t)
    require(type(unknown_voltage_offset) is bool,'unknown_voltage_offset must be boolean')
    require(1<=n<=MAX_READS and len(v)==len(z)==n,'need 1..12 aligned readings')
    require(all(x<y for x,y in zip(t,t[1:])),'times must be strictly increasing')
    require(all(x>0 for x in v),'positive commanded voltage levels required')
    require(all(x in (0,1) for x in z),'reference state must be 0 or 1')
    # Mirror settings about t=0: choose symmetric weights so odd moments vanish.
    if t==[-x for x in reversed(t)] and v==v[::-1] and z==z[::-1]:
        ids=list(range(n//2,n));tt=[t[i] for i in ids];vv=[v[i] for i in ids];zz=[z[i] for i in ids]
        rows=[[F(1)]*len(ids),[x*x for x in tt],vv,[x*y for x,y in zip(zz,vv)]]
        rhs=[(0,0),(0,0),(1,0),(0,1)]
        if unknown_voltage_offset:rows.append(zz);rhs.append((0,0))
        wu=solve_rows(rows,rhs)
        if wu is None:return None
        return tuple([ww[ids.index(max(i,n-1-i))]/(1 if i==n-1-i else 2) for i in range(n)] for ww in wu)
    r=[x*y for x,y in zip(z,v)]
    columns=[[F(1)]*n,t,[x*x for x in t],v,[x*y for x,y in zip(t,v)],r,[x*y for x,y in zip(t,r)]]
    rhs=[(0,0),(0,0),(0,0),(1,0),(0,0),(0,1),(0,0)]
    if unknown_voltage_offset:
        columns.extend([z,[x*y for x,y in zip(t,z)]]);rhs.extend([(0,0),(0,0)])
    return solve_rows(columns,rhs)


def estimate(w,u,y,radii,q):
    n=len(y)
    require(1<=n<=MAX_READS and len(w)==len(u)==len(radii)==n,'invalid aligned vectors')
    require(all(x>=0 for x in radii),'negative error radius')
    require(len(q)==2 and 0<q[0]<=q[1],'positive ordered reference interval required')
    N,D=dot(w,y),dot(u,y)
    errD=sum(abs(a)*b for a,b in zip(u,radii))
    base={'numerator':str(N),'denominator':str(D),'denominator_interval':as_strings([D-errD,D+errD])}
    if D-errD<=0:return {**base,'status':'DENOMINATOR_NOT_POSITIVE'}
    lo=hi=None; lw=hw=None; count=0
    # Ratio of affine functions of the same reading errors; extrema on vertices
    # when the denominator is positive. Q is an independently bounded scalar.
    for e in itertools.product(*[(-r,r) if r else (F(0),) for r in radii]):
        k=(N-dot(w,e))/(D-dot(u,e))
        for qv in sorted(set(q)):
            g=qv*k;count+=1
            if lo is None or g<lo:lo,lw=g,{'errors':as_strings(e),'reference':str(qv)}
            if hi is None or g>hi:hi,hw=g,{'errors':as_strings(e),'reference':str(qv)}
    base.update(raw_interval=as_strings([lo,hi]),lower_witness=lw,upper_witness=hw,vertices_checked=count)
    if hi<=0:return {**base,'status':'NO_POSITIVE_TARGET_IN_OUTER_BOX'}
    return {**base,'status':'CONDITIONAL_OUTER_INTERVAL','nominal_estimate':str((q[0]+q[1])/2*N/D),
            'interval':as_strings([max(F(0),lo),hi]),
            'scope':'exact extrema over the declared unfiltered residual/reference box; outer bound for full physical record, zero is a closure endpoint, no feasibility/coverage/physical performance claim'}


def run(d):
    fields(d,'times voltage reference_on readings error_radius reference_interval unknown_voltage_offset')
    t=vec(d['times']);n=len(t);require(1<=n<=MAX_READS,'need 1..12 readings')
    v=vec(d['voltage'],n);z=vec(d['reference_on'],n);y=vec(d['readings'],n);r=vec(d['error_radius'],n);q=vec(d['reference_interval'],2)
    require(all(x>=0 for x in r) and 0<q[0]<=q[1],'invalid error/reference bounds')
    wu=compile_weights(t,v,z,d['unknown_voltage_offset'])
    if wu is None:return {'status':'NO_LINEAR_COEFFICIENT_CONTRAST','scope':'no pair of linear contrasts for the stated lifted model and time origin; not a nonlinear nonidentifiability proof'}
    w,u=wu
    return {'target_weights':as_strings(w),'reference_weights':as_strings(u),**estimate(w,u,y,r,q)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');args=p.parse_args()
    try:
        if args.input and args.input!='-':
            with Path(args.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input exceeds 2 MiB')
        print(json.dumps(run(json.loads(raw,object_pairs_hook=unique_pairs)),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,RecursionError,OSError) as exc:
        print('INPUT_ERROR: '+str(exc),file=sys.stderr);return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
