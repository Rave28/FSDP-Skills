#!/usr/bin/env python3
"""Exact conditional metrology helpers; no instrument access or calibration claims."""
import argparse
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

MAX_N = 128
MAX_FACTORS = 128
MAX_BYTES = 2 * 1024 * 1024


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def fields(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), 'expected fields: '+keys)


def number(v):
    require(type(v) in (int,str) and len(str(v))<=40,'use exact integer or rational string')
    require(re.fullmatch(r'-?[0-9]{1,16}(?:/[0-9]{1,7}|\.[0-9]{1,6})?',str(v)) is not None,'invalid rational form')
    try:q=F(v)
    except ZeroDivisionError:raise ValueError("zero rational denominator") from None
    require(abs(q.numerator)<=10**15 and q.denominator<=10**6,'rational outside supported bounds')
    return q


def nonnegative(v):
    q=number(v);require(q>=0,'negative radius or uncertainty');return q


def vec(v,n=None):
    require(type(v) is list and len(v)<=MAX_N and (n is None or len(v)==n),'invalid vector length')
    return [number(x) for x in v]


def identifier(v):
    require(type(v) is str and 0<len(v)<=100 and bool(v.strip()),'invalid factor identifier')
    return v


def dot(a,b):
    require(len(a)==len(b),'vector size mismatch')
    return sum((x*y for x,y in zip(a,b)),F(0))


def as_strings(a):
    return [str(x) for x in a]


def moments(t,w):
    return [sum(w,F(0)),dot(t,w)]


def kernel_area(t,w):
    """L1 norm of Peano kernel for functions with Lipschitz first derivative."""
    require(len(t)==len(w)>0,'invalid kernel inputs')
    require(moments(t,w)==[0,0],'affine drift not cancelled')
    # Group duplicate instants. K(u)=sum_i w_i (t_i-u)_+.
    ts=sorted(set(t)); values=[sum((wi*max(ti-u,0) for ti,wi in zip(t,w)),F(0)) for u in ts]
    area=F(0)
    for a,b,ka,kb in zip(ts,ts[1:],values,values[1:]):
        x,y=abs(ka),abs(kb)
        if ka*kb>=0:area+=(b-a)*(x+y)/2
        else:area+=(b-a)*(x*x+y*y)/(2*(x+y))
    return area


def parse_factors(fs,n,key,ids):
    require(type(fs) is list and len(fs)<=MAX_FACTORS,'invalid factor list')
    out=[]
    for f in fs:
        fields(f,'id loadings '+key);i=identifier(f['id']);require(i not in ids,'duplicate factor id');ids.add(i)
        out.append((i,vec(f['loadings'],n),nonnegative(f[key])))
    return out


def support(t,w,M,bounded):
    area=kernel_area(t,w)
    parts=[{'id':i,'projection':str(dot(w,l)),'radius_contribution':str(abs(dot(w,l))*r)} for i,l,r in bounded]
    radius=M*area+sum((abs(dot(w,l))*r for i,l,r in bounded),F(0))
    return radius,area,parts


def contrast(d):
    fields(d,'mode times weights signal readings curvature bounded_factors random_factors')
    t=vec(d['times']);n=len(t);require(n>0,'no readings')
    w=vec(d['weights'],n);s=vec(d['signal'],n);M=nonnegative(d['curvature'])
    y=None if d['readings'] is None else vec(d['readings'],n)
    ids=set();bf=parse_factors(d['bounded_factors'],n,'radius',ids);rf=parse_factors(d['random_factors'],n,'sd',ids)
    gain=dot(w,s);base={'raw_signal_sensitivity':str(gain),'raw_affine_moments':as_strings(moments(t,w))}
    if gain==0:return {**base,'status':'TARGET_BLIND'}
    w=[v/gain for v in w];m=moments(t,w)
    base.update(weights=as_strings(w),affine_moments=as_strings(m))
    if m!=[0,0]:return {**base,'status':'AFFINE_DRIFT_NOT_CANCELLED'}
    B,K,parts=support(t,w,M,bf)
    variance=sum(((dot(w,l)*sd)**2 for i,l,sd in rf),F(0))
    est=dot(w,y) if y is not None else None
    return {**base,'status':'CONDITIONAL_CONTRAST','estimate':str(est) if est is not None else None,
            'curvature_kernel_area':str(K),'curvature_error_radius':str(M*K),'bounded_contributions':parts,
            'bounded_error_radius':str(B),'random_variance':str(variance),
            'random_contributions':[{'id':i,'projection':str(dot(w,l)),'variance_contribution':str((dot(w,l)*sd)**2)} for i,l,sd in rf],
            'hard_interval':as_strings([est-B,est+B]) if est is not None and variance==0 else None,
            'assumptions':'known linear signal, unrestricted affine drift plus absolutely continuous derivative with bounded second derivative a.e.; full symmetric primitive box independent of drift in admissibility, centered uncorrelated random factors with specified SD; zero projected random variance means zero a.s.; hard interval conditional on modeled bounds and zero realized random projection (a.s. under the stated moment assumptions), not a coverage interval'}


def affine_range(c,a,box):
    lo=c;hi=c
    for v,(l,u) in zip(a,box):
        lo+=min(v*l,v*u);hi+=max(v*l,v*u)
    return lo,hi


def ratio(d):
    fields(d,'mode factors numerator denominator')
    fs=d['factors'];require(type(fs) is list and len(fs)<=MAX_FACTORS,'invalid factor list');ids=[];box=[]
    for f in fs:
        fields(f,'id lower upper');i=identifier(f['id']);require(i not in ids,'duplicate factor id');ids.append(i)
        l,u=number(f['lower']),number(f['upper']);require(l<=u,'inverted box');box.append((l,u))
    N,D=d['numerator'],d['denominator']
    fields(N,'constant coefficients');fields(D,'constant coefficients')
    n,a=number(N['constant']),vec(N['coefficients'],len(box));m,b=number(D['constant']),vec(D['coefficients'],len(box))
    nr=affine_range(n,a,box);dr=affine_range(m,b,box)
    result={'numerator_interval':as_strings(nr),'denominator_interval':as_strings(dr)}
    if dr[0]<=0<=dr[1]:return {**result,'status':'DENOMINATOR_MAY_BE_ZERO'}
    # Transform signs to ensure strictly positive denominator without changing ratio.
    if dr[1]<0:n,m=-n,-m;a=[-v for v in a];b=[-v for v in b]
    # At the extremal ratio r, optimize N-rD by coordinate-wise choices.
    # All changes of these choices occur at the sorted a_i/b_i breakpoints.
    # Test one point per open interval; ties at a breakpoint are free coordinates.
    breaks=sorted({x/y for x,y in zip(a,b) if y!=0})
    trials=([breaks[0]-1]+[(x+y)/2 for x,y in zip(breaks,breaks[1:])]+[breaks[-1]+1]) if breaks else [F(0)]
    low=high=None;lw=hw=None
    for r in trials:
        for maximize in (False,True):
            z=[u if ((x-r*y)>0)==maximize else l for x,y,(l,u) in zip(a,b,box)]
            value=(n+dot(a,z))/(m+dot(b,z))
            if low is None or value<low:low,lw=value,z
            if high is None or value>high:high,hw=value,z
    hull=[v/w for v in nr for w in dr]
    return {**result,'status':'EXACT_BOX_RATIO','interval':as_strings([low,high]),
            'lower_witness':dict(zip(ids,as_strings(lw))),'upper_witness':dict(zip(ids,as_strings(hw))),
            'independent_hull_interval':as_strings([min(hull),max(hull)]),'candidate_vertices_checked':2*len(trials),
            'assumptions':'affine numerator and denominator over the same full closed primitive box, denominator of fixed nonzero sign; no probability or physical feasibility inferred'}


def calibration_band(d):
    fields(d,'mode times numerator_weights denominator_weights readings curvature bounded_factors band')
    t=vec(d['times']);n=len(t);require(n>0,'no readings')
    w=vec(d['numerator_weights'],n);v=vec(d['denominator_weights'],n);y=vec(d['readings'],n);M=nonnegative(d['curvature'])
    l,u=vec(d['band'],2);require(l<=u,'inverted target band');bf=parse_factors(d['bounded_factors'],n,'radius',set())
    mw,mv=moments(t,w),moments(t,v);base={'numerator_affine_moments':as_strings(mw),'denominator_affine_moments':as_strings(mv)}
    if mw!=[0,0] or mv!=[0,0]:return {**base,'status':'AFFINE_DRIFT_NOT_CANCELLED'}
    N,D=dot(w,y),dot(v,y);BD,DK,_=support(t,v,M,bf)
    base.update(observed_numerator=str(N),observed_denominator=str(D),denominator_interval=as_strings([D-BD,D+BD]),denominator_kernel_area=str(DK),band=as_strings([l,u]))
    if D-BD<=0:return {**base,'status':'DENOMINATOR_NOT_POSITIVE'}
    # N-rD shares the same primitive errors and drift, not independent ranges.
    wl=[x-l*z for x,z in zip(w,v)];wu=[x-u*z for x,z in zip(w,v)]
    BL,KL,_=support(t,wl,M,bf);BU,KU,_=support(t,wu,M,bf)
    ml=N-l*D-BL;mu=u*D-N-BU
    return {**base,'status':'BAND_CONTAINMENT' if ml>=0 and mu>=0 else 'BAND_NOT_CONTAINED',
            'lower_margin':str(ml),'upper_margin':str(mu),'lower_contrast_error_radius':str(BL),'upper_contrast_error_radius':str(BU),
            'lower_kernel_area':str(KL),'upper_kernel_area':str(KU),
            'assumptions':'same bounded primitive errors and drift in both contrasts, full symmetric factor box and bounded a.e. second derivative; strictly positive corrected denominator; user establishes relation of corrected ratio to measurand and feasibility; exact containment over the declared unfiltered error class; extra physical or full-record consistency constraints may narrow it; not a statistical interval or a field result'}


def run(d):
    require(type(d) is dict and type(d.get('mode')) is str,'declare mode')
    modes={'contrast':contrast,'ratio':ratio,'calibration-band':calibration_band}
    require(d['mode'] in modes,'unknown mode')
    return modes[d['mode']](d)


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');args=p.parse_args()
    try:
        if args.input and args.input!='-':
            with Path(args.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input exceeds 2 MiB')
        print(json.dumps(run(json.loads(raw,object_pairs_hook=unique_pairs)),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,RecursionError,OSError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
