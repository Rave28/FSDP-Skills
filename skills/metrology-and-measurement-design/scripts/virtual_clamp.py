#!/usr/bin/env python3
"""Exact conditional virtual-clamp and local-reference calculations.
Inputs are admitted quasistatic port slopes, not raw operating displacements.
No physical test, calibration qualification or general model compatibility solver.
"""
import argparse
import itertools
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path
from coefficient_contrast import solve_rows
from measurement import require, fields, dot, unique_pairs, MAX_BYTES

MAX_PORTS=17

def matrix(a):
    require(isinstance(a,list) and 1<=len(a)<=MAX_PORTS and all(isinstance(r,list) and len(r)==len(a) for r in a),'expected square port matrix, 1..17 ports')
    return [[F(v) for v in r] for r in a]


def inverse(a):
    n=len(a)
    cols=solve_rows(a,[[F(i==j) for j in range(n)] for i in range(n)])
    require(cols is not None,'singular support response')
    return [list(r) for r in zip(*cols)]


def parts(a):
    a=matrix(a)
    return a[0][0],a[0][1:],[r[0] for r in a[1:]],[r[1:] for r in a[1:]]


def clamp(a):
    """Schur complement of all support rows/columns (remote port first)."""
    h,b,c,d=parts(a)
    if not d:return h
    inv=inverse(d)
    return h-dot(b,[dot(row,c) for row in inv])


def clamp_bound(a,epsilon):
    """Outer radius for a uniform entrywise hard error bound on raw slopes.
    Nonsymmetric measured matrices permitted; induced infinity norm bound.
    """
    e=F(epsilon);require(e>=0,'negative matrix radius')
    h,b,c,d=parts(a);r=len(d)
    if not r:return h,e
    inv=inverse(d)
    M=max(sum(map(abs,row)) for row in inv)
    bn=sum(map(abs,b));cn=max(map(abs,c));rho=M*r*e
    require(rho<1,'support inverse not separated from singularity')
    mt=M/(1-rho)
    center=h-dot(b,[dot(row,c) for row in inv])
    radius=e+r*e*mt*(cn+e)+bn*M*mt*r*e*(cn+e)+bn*M*e
    return center,radius


def triplet(y,q1,q2):
    require(len(y)==3,'three readings required (0,q1,q2)')
    q1,q2=F(q1),F(q2);require(0<q1<q2,'need 0<q1<q2')
    y0,y1,y2=map(F,y);R1,R2=y0-y1,y0-y2
    n=q1*q2*(R2-R1);d=q2*R1-q1*R2
    require(R1>0 and n>0 and d>0,'reference signal or curvature not separated from zero')
    return n,d


def stiffness_box(y,radii,q1,q2):
    """Exact inverse-local-compliance extrema on the effective-readout box.
    Require entire box to have positive reference differences and curvature.
    Not a claim that all box vertices are physically compatible.
    """
    require(len(y)==len(radii)==3,'need three readings and radii')
    y=list(map(F,y));radii=list(map(F,radii));require(all(r>=0 for r in radii),'negative reading radius')
    vals=[]
    for z in itertools.product(*[(v-r,v+r) if r else (v,) for v,r in zip(y,radii)]):
        n,d=triplet(z,q1,q2);vals.append(n/d)
    return min(vals),max(vals)


def short_delta(y,q1,q2):
    """Exact four-configuration method; common affine response across epochs."""
    require(len(y)==4,'need baseline 0,q1,q2 and changed 0')
    y=list(map(F,y));q1,q2=F(q1),F(q2)
    n,d=triplet(y[:3],q1,q2);R1,R2=y[0]-y[1],y[0]-y[2];D=y[0]-y[3]
    den=(q2-q1)*R1*R2-D*d
    require(den>0,'comparison denominator not positive')
    return D*n/den


def epoch_delta(y0,r0,y1,r1,q1,q2,reference_scale=(1,1)):
    """Six-configuration method. Independent epoch gains; common ref scale.
    Outer for physical records, exact for independent admitted triplet boxes
    and a common positive multiplicative scale of both reference stiffnesses.
    """
    lo0,hi0=stiffness_box(y0,r0,q1,q2);lo1,hi1=stiffness_box(y1,r1,q1,q2)
    l,u=map(F,reference_scale);require(0<l<=u,'invalid common reference scale')
    vals=[a*b for a in (lo1-hi0,hi1-lo0) for b in (l,u)]
    return min(vals),max(vals)


def rational(v):
    require(type(v) in (int,str) and len(str(v))<=100,'use rational string or integer')
    require(re.fullmatch(r'-?[0-9]+(?:/[0-9]+|\.[0-9]+)?',str(v)) is not None,'invalid rational')
    try:return F(v)
    except ZeroDivisionError:raise ValueError('zero rational denominator') from None


def run(d):
    require(type(d) is dict,'expected JSON object')
    if d.get('mode')=='short':
        fields(d,'mode readings q1 q2')
        return {'status':'CONDITIONAL_EXACT','delta':str(short_delta(list(map(rational,d['readings'])),rational(d['q1']),rational(d['q2'])))}
    fields(d,'mode epochs q1 q2 reference_scale')
    require(d['mode']=='epochs','unknown mode');require(len(d['epochs'])==2,'two epochs required')
    q1,q2=rational(d['q1']),rational(d['q2']);ys=[];rs=[];intervals=[]
    for e in d['epochs']:
        fields(e,'matrices entry_radii');require(len(e['matrices'])==len(e['entry_radii'])==3,'three matrices and radii required')
        pairs=[clamp_bound([[rational(x) for x in row] for row in a],rational(r)) for a,r in zip(e['matrices'],e['entry_radii'])]
        y,r=map(list,zip(*pairs));ys.append(y);rs.append(r)
        intervals.append(stiffness_box(y,r,q1,q2))
    interval=epoch_delta(ys[0],rs[0],ys[1],rs[1],q1,q2,list(map(rational,d['reference_scale'])))
    return {'status':'CONDITIONAL_OUTER_INTERVAL','delta_interval':list(map(str,interval)),'nominal_reference_inverse_local_intervals':[list(map(str,x)) for x in intervals], 'clamped_centers':[list(map(str,x)) for x in ys], 'clamped_radii':[list(map(str,x)) for x in rs]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input');args=parser.parse_args()
    try:
        p=Path(args.input);require(p.stat().st_size<=MAX_BYTES,'input too large')
        data=json.loads(p.read_text(),object_pairs_hook=unique_pairs)
        print(json.dumps(run(data),indent=2));return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:
        print(json.dumps({'status':'NOT_CERTIFIED','reason':str(e)}));return 2

if __name__=='__main__':sys.exit(main())
