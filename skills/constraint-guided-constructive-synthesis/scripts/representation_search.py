#!/usr/bin/env python3
"""Bounded exact-rational polynomial representation portfolio, not an e-graph engine.
No user code evaluation; real arithmetic semantics, not floating-point rewrites.
"""
import argparse
import itertools as it
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

MAX_DEGREE=6
MAX_BYTES=1024*1024
MAX_BITS=2048


def need(ok, why):
    if not ok: raise ValueError(why)


def checked(q):
    need(q.numerator.bit_length()<=MAX_BITS and q.denominator.bit_length()<=MAX_BITS,'exact rational exceeds 2048-bit resource bound')
    return q


def number(x):
    need(type(x) in (int,str) and re.fullmatch(r'-?[0-9]{1,9}(?:/[0-9]{1,9})?',str(x)), 'use bounded integer or rational string')
    try: q=F(x)
    except (ValueError,ZeroDivisionError): raise ValueError('invalid rational') from None
    return q


def parse(e,names,depth=0,count=None):
    if count is None:count=[0]
    count[0]+=1;need(depth<=20 and count[0]<=256,'input tree exceeds limits')
    if type(e) is str and e in names:return e
    if type(e) in (int,str):return number(e)
    need(type(e) is list and len(e)>=1 and type(e[0]) is str,'invalid expression')
    op=e[0];need(op in ('+','-','*','sq') and len(e)==(2 if op=='sq' else 3),'unsupported operator or arity')
    return (op,*(parse(x,names,depth+1,count) for x in e[1:]))


def add(p,q,scale=F(1)):
    r=p.copy()
    for k,v in q.items():
        r[k]=checked(r.get(k,F(0))+scale*v)
        if not r[k]:del r[k]
    return r


def mul(p,q):
    r={}
    for a,u in p.items():
        for b,v in q.items():
            k=tuple(x+y for x,y in zip(a,b));need(sum(k)<=MAX_DEGREE,'intermediate polynomial degree exceeds six')
            r[k]=checked(r.get(k,F(0))+u*v)
    return {k:v for k,v in r.items() if v}


def poly(e,names):
    zero=(0,)*len(names)
    if isinstance(e,F):return {zero:e} if e else {}
    if isinstance(e,str):return {tuple(int(x==e) for x in names):F(1)}
    op=e[0];a=poly(e[1],names)
    if op=='sq':return mul(a,a)
    b=poly(e[2],names)
    return add(a,b) if op=='+' else add(a,b,F(-1)) if op=='-' else mul(a,b)


def make(op,a,b=None):
    if op=='sq':return checked(a*a) if isinstance(a,F) else ('sq',a)
    if isinstance(a,F) and isinstance(b,F):return checked(a+b if op=='+' else a-b if op=='-' else a*b)
    if op=='+':
        if a==0:return b
        if b==0:return a
    elif op=='-':
        if b==0:return a
        if a==b:return F(0)
    else:
        if a==0 or b==0:return F(0)
        if a==1:return b
        if b==1:return a
        if a==b:return make('sq',a)
    return (op,a,b)


def power(e,k):
    if k==0:return F(1)
    if k==1:return e
    if k%2==0:return make('sq',power(e,k//2))
    return make('*',e,power(e,k-1))


def expanded(p,bases):
    e=F(0)
    for k,c in sorted(p.items()):
        term=c
        for a,j in zip(bases,k):term=make('*',term,power(a,j))
        e=make('+',e,term)
    return e


def horner(p,bases,order):
    if not p:return F(0)
    if not order:
        assert all(not any(k) for k in p)
        return sum(p.values(),F(0))
    j=order[0];parts={}
    for k,c in p.items():
        key=k[:j]+(0,)+k[j+1:];parts.setdefault(k[j],{})[key]=c
    exponents=sorted(parts,reverse=True);last=exponents[0];e=horner(parts[last],bases,order[1:])
    for i in exponents[1:]:
        e=make('+',make('*',e,power(bases[j],last-i)),horner(parts[i],bases,order[1:]));last=i
    return make('*',e,power(bases[j],last))


def affine_shift(p,offset,scale):
    # Coefficients of p(offset_i + scale_i*z_i), by exact binomial expansion.
    r={}
    for k,c in p.items():
        for a in it.product(*(range(j+1) for j in k)):
            v=c
            for j,h,o,s in zip(k,a,offset,scale):v*=math.comb(j,h)*o**(j-h)*s**h
            r[a]=checked(r.get(a,F(0))+v)
    return {k:v for k,v in r.items() if v}


def complete(p,names,order):
    # Exact scalar-pivot quadratic completion, preserving signed squares.
    z=(0,)*len(names);remaining=p.copy();result=F(0);pivots=0
    for j in order:
        k=tuple(2*int(i==j) for i in range(len(names)));a=remaining.get(k,F(0))
        if not a:continue
        linear={};rest={}
        for m,c in remaining.items():
            if m[j]==1:linear[m[:j]+(0,)+m[j+1:]]=c/(2*a)
            elif m[j]==0:rest[m]=c
            else:assert m==k
        inner=make('+',names[j],expanded(linear,names))
        result=make('+',result,make('*',a,make('sq',inner)))
        remaining=add(rest,mul(linear,linear),-a);pivots+=1
    return make('+',result,horner(remaining,names,order)),pivots


def interval(e,box):
    if isinstance(e,F):return e,e
    if isinstance(e,str):return box[e]
    a,b=interval(e[1],box);op=e[0]
    if op=='sq':return tuple(map(checked,(F(0) if a<=0<=b else min(a*a,b*b),max(a*a,b*b))))
    c,d=interval(e[2],box)
    if op=='+':return checked(a+c),checked(b+d)
    if op=='-':return checked(a-d),checked(b-c)
    ps=tuple(map(checked,(a*c,a*d,b*c,b*d)));return min(ps),max(ps)


def ops(e):return 0 if not isinstance(e,tuple) else 1+sum(ops(x) for x in e[1:])


def dump(e):return [e[0],*(dump(x) for x in e[1:])] if isinstance(e,tuple) else str(e)


def coeffs(p):return [{'powers':list(k),'coefficient':str(c)} for k,c in sorted(p.items())]


def pair(v):return [str(x) for x in v]


def bernstein(p,names,box):
    q=affine_shift(p,[box[n][0] for n in names],[box[n][1]-box[n][0] for n in names])
    d=[max((k[i] for k in q),default=0) for i in range(len(names))];out=[]
    for k in it.product(*(range(j+1) for j in d)):
        val=F(0)
        for a,c in q.items():
            if any(x>y for x,y in zip(a,k)):continue
            for ai,ki,di in zip(a,k,d):c*=F(math.comb(ki,ai),math.comb(di,ai))
            val=checked(val+c)
        out.append((k,val))
    return {'degrees':d,'coefficients':[{'index':list(k),'value':str(v)} for k,v in out],'bound':pair((min(v for _,v in out),max(v for _,v in out)))}


def sample(p,names,box):
    lo=hi=None;lw=uw=None
    for xs in it.product(*(sorted(set((a,(a+b)/2,b))) for a,b in box.values())):
        value=sum((c*math.prod(x**j for x,j in zip(xs,k)) for k,c in p.items()),F(0))
        if lo is None or value<lo:lo=value;lw=dict(zip(names,map(str,xs)))
        if hi is None or value>hi:hi=value;uw=dict(zip(names,map(str,xs)))
    return (lo,hi),{'lower':lw,'upper':uw}


def solve(d):
    need(type(d) is dict and set(d)=={'expression','box','alternatives'},'expected expression, box, alternatives')
    raw=d['box'];need(type(raw) is dict and 1<=len(raw)<=4,'box must contain 1..4 variables')
    box={}
    for n,b in raw.items():
        need(type(n) is str and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,31}',n),'invalid variable name')
        need(type(b) is list and len(b)==2,'invalid interval')
        a,b=map(number,b);need(a<=b,'inverted interval');box[n]=(a,b)
    names=list(box);e=parse(d['expression'],names);p=poly(e,names)
    need(type(d['alternatives']) is list and len(d['alternatives'])<=16,'at most 16 alternatives')
    seen=set();rows=[];reject=[]
    def admit(expr,origin):
        need(poly(expr,names)==p, 'internal identity failure')
        if expr not in seen:
            seen.add(expr);rows.append({'id':len(rows),'origin':origin,'expression':dump(expr),'operations':ops(expr),'bound':pair(interval(expr,box))})
    admit(e,'input')
    for i,r in enumerate(d['alternatives']):
        a=parse(r,names);pa=poly(a,names)
        if pa==p:admit(a,'supplied:'+str(i))
        else:reject.append({'index':i,'difference_polynomial':coeffs(add(pa,p,F(-1)))})
    n=len(names);orders=list(it.permutations(range(n)))
    for origin,offset in [('zero',[F(0)]*n),('lower',[a for a,b in box.values()]),('midpoint',[(a+b)/2 for a,b in box.values()]),('upper',[b for a,b in box.values()])]:
        q=affine_shift(p,offset,[F(1)]*n);bases=[make('-',x,c) for x,c in zip(names,offset)]
        admit(expanded(q,bases),'expanded:'+origin)
        for order in orders:admit(horner(q,bases,order),'horner:'+origin+':'+','.join(names[i] for i in order))
    if max(map(sum,p),default=0)<=2:
        for order in orders:
            a,k=complete(p,names,order)
            if k:admit(a,'complete-square:'+','.join(names[i] for i in order))
    bern=bernstein(p,names,box)
    bounds=[tuple(map(F,row['bound'])) for row in rows]+[tuple(map(F,bern['bound']))]
    low=max(a for a,b in bounds);high=min(b for a,b in bounds);need(low<=high,'internal inconsistent bound certificates')
    labels=[row['id'] for row in rows]+['bernstein'];inner,witnesses=sample(p,names,box)
    need(low<=inner[0]<=inner[1]<=high,'internal witness outside bound')
    width=lambda r:F(r['bound'][1])-F(r['bound'][0])
    metrics=[(r['operations'],width(r)) for r in rows]
    pareto=[r['id'] for i,r in enumerate(rows) if not any(a<=metrics[i][0] and b<=metrics[i][1] and (a,b)!=metrics[i] for a,b in metrics)]
    cheapest=min(rows,key=lambda r:(r['operations'],width(r),r['id']))
    best=min(rows,key=lambda r:(width(r),r['operations'],r['id']))
    return {'status':'EXACT_IDENTITIES_BOUNDED_PORTFOLIO','variables':names,'canonical_polynomial':coeffs(p),'candidates':rows,'rejected_alternatives':reject,'bernstein':bern,'combined_bound':pair((low,high)),'lower_sources':[k for k,(a,b) in zip(labels,bounds) if a==low],'upper_sources':[k for k,(a,b) in zip(labels,bounds) if b==high],'sampled_inner_range':pair(inner),'sample_witnesses':witnesses,'lower_gap':str(inner[0]-low),'upper_gap':str(high-inner[1]),'exact_range_certified':inner==(low,high),'min_operations':cheapest,'min_interval_width':best,'pareto_candidate_ids':pareto,'scope':'rational polynomial identities on real domain, closed box range enclosures; extrema only exact when witnessed; optimal only in enumerated expression portfolio, not all equivalent forms'}


def unique(pairs):
    d={}
    for k,v in pairs:need(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');args=p.parse_args()
    try:
        if args.input:
            with Path(args.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        need(len(raw)<=MAX_BYTES,'input exceeds 1 MiB');r=solve(json.loads(raw,object_pairs_hook=unique));print(json.dumps(r,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OverflowError,RecursionError,OSError) as e:print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
