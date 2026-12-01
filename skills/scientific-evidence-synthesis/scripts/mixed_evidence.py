#!/usr/bin/env python3
"""Exact conditional unions for ordered mixtures with independent uncertain compositions.
No qualitative-to-numeric conversion, effect-scale validation or statistical inference.
"""
import argparse
import itertools
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path
from synthesize_evidence import (MAX_BYTES, MAX_BASES, Limit, require, fields, rows,
    ident, basis, interval, rational, vector, dot, neg, strings, prepare,
    Enumerator, hull, unique)

CONTRACT = 'INDEPENDENT_CONDITIONAL_CHOICES'
SCOPE = ('Exact conditional bounds for bounded additive mixtures. Each study may choose '
         'its own composition independently conditional on the same world. '
         'Order constraints are explicit hypotheses, not inferred qualitative confidence. '
         'No effect-scale, coverage, causal or empirical claim.')


def fill(lower, upper, order):
    """Fill a box-simplex in the given priority order; works with exact rationals."""
    p = list(lower)
    remaining = 1 - sum(p)
    for i in order:
        add = min(upper[i]-p[i], remaining)
        p[i] += add
        remaining -= add
    require(remaining == 0, 'empty composition box')
    return tuple(p)


def parse(m):
    fields(m, 'composition_contract variables regimes orders evidence studies targets candidates')
    require(m['composition_contract'] == CONTRACT, 'coupled or undeclared compositions are out of scope')
    ids, box, es, ts, cs = prepare({k:m[k] for k in ('variables','evidence','targets','candidates')} | {'ablate':False})
    n = len(ids)
    reg = m['regimes']
    require(type(reg) is list and 2 <= len(reg) <= n and all(type(i) is str and i in ids for i in reg), 'invalid regimes')
    require(len(reg)==len(set(reg)), 'duplicate regime')
    ri = [ids.index(i) for i in reg]
    orders = []
    for r in rows(m['orders'],12):
        fields(r,'id lower_regime upper_regime basis');basis(r['basis'])
        a,b = r['lower_regime'],r['upper_regime']
        require(type(a) is str and type(b) is str and a in reg and b in reg and a!=b,'invalid ordinal hypothesis')
        orders.append((r['id'],reg.index(a),reg.index(b)))
    studies=[]
    for s in rows(m['studies'],8):
        fields(s,'id weight_lower weight_upper offset lower upper basis');basis(s['basis'])
        low=vector(s['weight_lower'],len(reg)); high=vector(s['weight_upper'],len(reg))
        require(all(0<=a<=b<=1 for a,b in zip(low,high)) and sum(low)<=1<=sum(high),'invalid/empty composition box')
        offset=vector(s['offset'],n);require(all(offset[i]==0 for i in ri),'offset must use non-regime nuisance variables only')
        lo,hi=interval(s)
        studies.append((s['id'],low,high,offset,lo,hi))
    return ids,ri,box,es,ts,cs,orders,studies


def halfspaces(n,ri,orders,studies,order):
    # Every ordering cone is closed; ties can belong to several cones. An order
    # hypothesis can be satisfied by a tie even in the reverse permutation.
    result=[]
    for i,j in zip(order,order[1:]):
        a=tuple(F(k==ri[i])-F(k==ri[j]) for k in range(n));result.append(('order',[(a,F(0))]))
    for id,i,j in orders:
        a=tuple(F(k==ri[i])-F(k==ri[j]) for k in range(n));result.append((id,[(a,F(0))]))
    for id,low,high,offset,lo,hi in studies:
        pmin=fill(low,high,order);pmax=fill(low,high,order[::-1]);a=list(offset);b=list(offset)
        for i,l,h in zip(ri,pmin,pmax):a[i]+=l;b[i]+=h
        # [min,max] intersects [lo,hi] iff min<=hi and max>=lo.
        result.append((id,[(tuple(a),hi),(neg(b),-lo)]))
    return result


def merge(intervals):
    result=[]
    for a,b in sorted(intervals):
        if result and a<=result[-1][1]:result[-1][1]=max(b,result[-1][1])
        else:result.append([a,b])
    return [strings(q) for q in result]


def witness(parsed,x):
    ids,ri,box,es,ts,cs,orders,studies=parsed
    order=tuple(sorted(range(len(ri)),key=lambda j:x[ri[j]]));v=[x[i] for i in ri]
    ww={};means={}
    for id,low,high,offset,lo,hi in studies:
        pmin=fill(low,high,order);pmax=fill(low,high,order[::-1]);b=dot(offset,x)
        vmin=dot(pmin,v)+b;vmax=dot(pmax,v)+b
        y=max(lo,vmin);require(y<=min(hi,vmax),'internal incompatible witness')
        t=(y-vmin)/(vmax-vmin) if vmax!=vmin else F(0)
        p=tuple(a+t*(c-a) for a,c in zip(pmin,pmax));ww[id]=strings(p);means[id]=str(dot(p,v)+b)
    return {'world':dict(zip(ids,strings(x))),'study_weights':ww,'study_means':means}


def output_fraction(x):
    require(type(x) is str and len(x)<=4096 and re.fullmatch(r'-?[0-9]+(?:/[0-9]+)?',x) is not None,'invalid witness rational')
    try:return F(x)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid witness fraction') from None


def verify_witness(m,w):
    parsed=parse(m);ids,ri,box,es,ts,cs,orders,studies=parsed
    fields(w,'world study_weights study_means')
    require(type(w['world']) is dict and set(w['world'])==set(ids),'wrong witness variables')
    x=tuple(output_fraction(w['world'][i]) for i in ids)
    require(all(dot(a,x)<=b for a,b in itertools.chain(box,*(v for _,v in es))),'witness violates affine evidence')
    require(all(x[ri[i]]<=x[ri[j]] for _,i,j in orders),'witness violates ordinal hypothesis')
    sids={s[0] for s in studies}
    require(type(w['study_weights']) is dict and set(w['study_weights'])==sids and type(w['study_means']) is dict and set(w['study_means'])==sids,'wrong witness studies')
    for id,low,high,offset,lo,hi in studies:
        p=w['study_weights'][id];require(type(p) is list and len(p)==len(ri),'bad witness weight dimension');p=tuple(map(output_fraction,p))
        require(sum(p)==1 and all(a<=v<=b for a,v,b in zip(low,p,high)),'witness weight violates box')
        y=dot(p,[x[i] for i in ri])+dot(offset,x)
        require(lo<=y<=hi and y==output_fraction(w['study_means'][id]),'witness mean does not satisfy study')
    return x


def projected(vs,w,t,err):
    lifts={}
    for x in vs:
        for e in (-err,err):lifts.setdefault((dot(w,x)+e,dot(t,x)),x)
    hp=hull(lifts)
    return hp,lifts


def slice_at(hp,lifts,r):
    pts=[(p[1],lifts[p]) for p in hp if p[0]==r]
    for p,q in zip(hp,hp[1:]+hp[:1]):
        if min(p[0],q[0])<r<max(p[0],q[0]):
            a=(r-p[0])/(q[0]-p[0]);pts.append((p[1]+a*(q[1]-p[1]),tuple(x+a*(y-x) for x,y in zip(lifts[p],lifts[q]))))
    return pts


def design(parsed,cells,t,w,err):
    ps=[projected(vs,w,t,err) for _,vs in cells];xs=sorted({r for hp,_ in ps for r,_ in hp});best=None
    for r in xs:
        pts=[(z,x) for hp,lifts in ps for z,x in slice_at(hp,lifts,r)]
        if not pts:continue
        lo=min(pts,key=lambda p:p[0]);hi=max(pts,key=lambda p:p[0]);width=hi[0]-lo[0]
        if best is None or width>best[0]:best=(width,r,lo,hi)
    width,r,lo,hi=best
    return {'worst_remaining_width':str(width),'reading_domain_union':merge([(min(a for a,b in hp),max(a for a,b in hp)) for hp,_ in ps]),
            'witness':{'reading':str(r),'target_endpoints':[str(lo[0]),str(hi[0])],
            'lower':witness(parsed,lo[1]),'upper':witness(parsed,hi[1]),'errors':[str(r-dot(w,lo[1])),str(r-dot(w,hi[1]))]},
            'cell_projection_hulls':[[strings(p) for p in hp] for hp,_ in ps]}


def solve(m,max_bases=MAX_BASES):
    require(type(max_bases) is int and 0<=max_bases<=MAX_BASES,'invalid enumeration budget')
    parsed=parse(m);ids,ri,box,es,ts,cs,orders,studies=parsed;n=len(ids)
    en=Enumerator(n,box,max_bases);cells=[]
    try:
        for order in itertools.permutations(range(len(ri))):
            vs=en.vertices(es+halfspaces(n,ri,orders,studies,order))
            if vs:cells.append((order,vs))
    except Limit as e:
        return {'status':'SEARCH_LIMIT','scope':SCOPE,'reason':str(e),'basis_count':en.used}
    common={'scope':SCOPE,'basis_count':en.used,'orders_examined':len(list(itertools.permutations(ri))),'nonempty_cells':len(cells)}
    if not cells:return {'status':'INCONSISTENT_MODEL',**common}
    allv=sorted({x for _,vs in cells for x in vs});out={}
    for id,t in ts:
        low=min(allv,key=lambda x:dot(t,x));high=max(allv,key=lambda x:dot(t,x));a,b=dot(t,low),dot(t,high)
        rr={'interval_union':merge([(min(dot(t,x) for x in vs),max(dot(t,x) for x in vs)) for _,vs in cells]),
            'diameter':str(b-a),'lower_witness':witness(parsed,low),'upper_witness':witness(parsed,high),'candidates':{}}
        for name,w,err in cs:
            q=design(parsed,cells,t,w,err);q['guaranteed_diameter_reduction']=str(b-a-F(q['worst_remaining_width']));rr['candidates'][name]=q
        out[id]=rr
    return {'status':'EXACT_CONDITIONAL_UNION',**common,'unique_vertices':len(allv),'targets':out,
            'cells':[{'order':[ids[ri[i]] for i in order],'vertices':len(vs)} for order,vs in cells]}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');p.add_argument('--max-bases',type=int,default=MAX_BASES);a=p.parse_args()
    try:
        if a.input:
            with Path(a.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input size limit');m=json.loads(raw,object_pairs_hook=unique)
        print(json.dumps(solve(m,a.max_bases),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError,OverflowError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
