#!/usr/bin/env python3
"""Exact mean transmitted-heat delay extrema for a declared 1-D slab inventory.

Fixed indivisible layer permutations: subset DP. Free splitting: rearrangement.
No continuum discretization, transfer-order guarantee, physical qualification or I/O
other than reading the specified JSON and writing the result to stdout.
"""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import json
import re
import sys

MAX_LAYERS = 14
MAX_BYTES = 131072


def positive(x):
    if type(x) not in (int, str) or len(str(x)) > 48 or not re.fullmatch(r'[0-9]{1,16}(?:/[0-9]{1,10}|\.[0-9]{1,10})?', str(x)):
        raise ValueError('use positive bounded integer, rational or decimal string')
    try:
        v = F(x)
    except (ValueError, ZeroDivisionError):
        raise ValueError('invalid rational') from None
    if v <= 0 or v.numerator > 10**16 or v.denominator > 10**10:
        raise ValueError('physical quantity outside positive rational contract')
    return v


def parse(d):
    if type(d) is not dict or set(d) != {'layers'}:
        raise ValueError('expected exactly layers')
    raw = d['layers']
    if type(raw) is not list or not 1 <= len(raw) <= MAX_LAYERS:
        raise ValueError('expected 1..14 indivisible layers')
    out, seen = [], set()
    for a in raw:
        if type(a) is not dict or set(a) != {'id','thickness','conductivity','volumetric_heat_capacity'}:
            raise ValueError('missing or unexpected layer fields')
        i = a['id']
        if type(i) is not str or not i or i != i.strip() or len(i) > 80 or i in seen:
            raise ValueError('invalid or duplicate layer id')
        seen.add(i)
        h,k,c = (positive(a[name]) for name in ('thickness','conductivity','volumetric_heat_capacity'))
        out.append((i,h,k,c))
    return out


def inventory(layers):
    return sum((h/k for _,h,k,c in layers), F(0)), sum((h*c for _,h,k,c in layers),F(0)), sum((h for _,h,k,c in layers),F(0))


def moment(layers):
    R,_,_ = inventory(layers)
    def J(r): return r*r/2-r*r*r/(3*R)
    total, r = F(0), F(0)
    for _,h,k,c in layers:
        end = r+h/k
        total += k*c*(J(end)-J(r))
        r = end
    return total


def split_order(layers, maximize):
    # For max, w increases inward; for min, w decreases inward.
    order = sorted(range(len(layers)), key=lambda i: ((1 if maximize else -1)*layers[i][2]*layers[i][3], i))
    halves = [(layers[i][0],layers[i][1]/2,layers[i][2],layers[i][3]) for i in order[:-1]]
    return halves+[layers[order[-1]]]+halves[::-1]


def fixed_orders(layers):
    n = len(layers)
    ls = [h/k for _,h,k,c in layers]
    ws = [k*c for _,h,k,c in layers]
    D = lcm(*(v.denominator for v in ls))
    E = lcm(*(v.denominator for v in ws))
    L = [int(v*D) for v in ls]
    W = [int(v*E) for v in ws]
    N = sum(L)
    denom = 6*N*D*D*E
    size = 1 << n
    sums = [0]*size
    primitive = [0]*size
    lo,hi = [0]*size,[0]*size
    last_lo,last_hi = [-1]*size,[-1]*size
    for m in range(1,size):
        b = m & -m
        sums[m] = sums[m^b]+L[b.bit_length()-1]
        x = sums[m]
        primitive[m] = 3*N*x*x-2*x*x*x
        bits=m
        while bits:
            b=bits & -bits; bits ^= b; i=b.bit_length()-1; p=m^b
            cost = W[i]*(primitive[m]-primitive[p])
            a,z = lo[p]+cost,hi[p]+cost
            if last_lo[m]<0 or a<lo[m]: lo[m],last_lo[m]=a,i
            if last_hi[m]<0 or z>hi[m]: hi[m],last_hi[m]=z,i
    def reconstruct(last):
        m=size-1; order=[]
        while m:
            i=last[m];order.append(layers[i]);m ^= 1<<i
        return order[::-1]
    a,b=reconstruct(last_lo),reconstruct(last_hi)
    if moment(a)!=F(lo[-1],denom) or moment(b)!=F(hi[-1],denom):
        raise ArithmeticError('DP reconstruction mismatch')
    return a,b,{'subset_states':size,'transitions':n*(size//2)}


def record(parts):
    r=F(0); out=[]
    for i,h,k,c in parts:
        end=r+h/k
        out.append({'id':i,'thickness':str(h),'resistance_start':str(r),'resistance_end':str(end),'w':str(k*c)})
        r=end
    return {'delay':str(moment(parts)), 'order':[i for i,_,_,_ in parts], 'segments':out}


def solve(d):
    layers=parse(d)
    R,C,H=inventory(layers)
    a,b,counts=fixed_orders(layers)
    s,t=split_order(layers,False),split_order(layers,True)
    A,B,S,T=map(moment,(a,b,s,t))
    if not S<=A<=B<=T or any(inventory(x)!=(R,C,H) for x in (a,b,s,t)):
        raise ArithmeticError('inventory or relaxation invariant failed')
    return {'status':'EXACT_DECLARED_OPTIMA',
            'scope':'unit-area 1-D linear conduction, ideal contacts, Dirichlet input and grounded output, DC-normalized transmitted heat-flux first moment',
            'inventory':{'thermal_resistance':str(R),'areal_heat_capacity':str(C),'physical_thickness':str(H)},
            'input_order':record(layers),
            'indivisible':{'minimum':record(a),'maximum':record(b)},
            'splittable':{'minimum':record(s),'maximum':record(t)},
            'splitting_gaps':{'minimum_fixed_minus_split':str(A-S),'maximum_split_minus_fixed':str(T-B)},
            'computation':counts,'full_response_order_established':False,'physical_realization_verified':False}


def pairs(items):
    out={}
    for k,v in items:
        if k in out: raise ValueError('duplicate JSON key')
        out[k]=v
    return out


def invalid_constant(_):
    raise ValueError('invalid nonfinite JSON number')


def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    try:
        if len(argv)!=1: raise ValueError('usage: thermal_order.py INPUT.json')
        with Path(argv[0]).open('rb') as f: raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise ValueError('input exceeds 128 KiB')
        result=solve(json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid_constant))
        print(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True))
        return 0
    except (ValueError,OSError,UnicodeError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)}),file=sys.stderr)
        return 2
    except ArithmeticError as e:
        print(json.dumps({'status':'INTERNAL_CHECK_FAILED','error':str(e)}),file=sys.stderr)
        return 3


if __name__=='__main__': raise SystemExit(main())
