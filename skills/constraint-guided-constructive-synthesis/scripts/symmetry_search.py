#!/usr/bin/env python3
"""Certified finite permutation-group quotient search, with orbit multiplicity."""
import itertools,json,sys
from fractions import Fraction as F
from pathlib import Path
import re


def q(v):
    if isinstance(v,bool) or not isinstance(v,(int,str)) or not re.fullmatch(r"-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?",str(v)):raise ValueError('use integer or rational string')
    return F(v)


def parse_poly(raw,n):
    if not isinstance(raw,list) or len(raw)>128:raise ValueError('polynomial term cap 128')
    D={}
    for t in raw:
        if not isinstance(t,dict) or set(t)!= {'c','powers'}:raise ValueError('term requires c and powers')
        e=t['powers']
        if not isinstance(e,list) or len(e)!=n or any(type(k)!=int or not 0<=k<=6 for k in e) or sum(e)>6:raise ValueError('degree <=6 required')
        e=tuple(e);D[e]=D.get(e,F(0))+q(t['c'])
    return tuple(sorted((e,c) for e,c in D.items() if c))


def transform(poly,g):
    # g(x)[i] = x[g[i]]; transform polynomial p(g(x)).
    out=[]
    for e,c in poly:
        z=[0]*len(g)
        for i,j in enumerate(g):z[j]=e[i]
        out.append((tuple(z),c))
    return tuple(sorted(out))


def value(poly,x):
    from math import prod
    return sum((c*prod(v**k for v,k in zip(x,e)) for e,c in poly),F(0))


def group(raw,n):
    if not isinstance(raw,list) or len(raw)>16:raise ValueError('generator cap 16')
    identity=tuple(range(n));gs=[]
    for g in raw:
        if not isinstance(g,list) or len(g)!=n or any(type(i)!=int for i in g) or sorted(g)!=list(identity):raise ValueError('invalid permutation')
        gs.append(tuple(g))
    todo=[identity];seen={identity}
    for p in todo:
        for g in gs:
            z=tuple(p[i] for i in g)
            if z not in seen:
                seen.add(z);todo.append(z)
                if len(seen)>10000:raise ValueError('group closure cap 10000')
    return gs,sorted(seen)


def apply(g,x):return tuple(x[i] for i in g)


def violates_lex_prefix(x,G):
    k=len(x)
    for g in G:
        for i,j in enumerate(g):
            # Never compare later coordinates when an earlier one is not known.
            if i>=k or j>=k:break
            if x[i]<x[j]:break
            if x[i]>x[j]:return True
    return False


def solve(d):
    n=d['dimension'];raw=d['alphabet']
    if type(n)!=int or not 1<=n<=12 or not isinstance(raw,list) or not 1<=len(raw)<=5:raise ValueError('dimension 1..12, alphabet size 1..5')
    A=sorted(set(q(v) for v in raw))
    if len(A)!=len(raw) or len(A)**n>100000:raise ValueError('distinct alphabet, full labelled-domain cap 100000')
    gs,G=group(d['generators'],n)
    if len(G)*len(A)**n>5000000:raise ValueError('group-domain product cap 5000000')
    rawc=d.get('constraints',[])
    if not isinstance(rawc,list) or len(rawc)>128:raise ValueError('constraint cap 128')
    cons=[]
    for t in rawc:
        if not isinstance(t,dict) or set(t)!= {'poly','op','rhs'} or t['op'] not in ('eq','le','ge'):raise ValueError('invalid constraint')
        cons.append((parse_poly(t['poly'],n),t['op'],q(t['rhs'])))
    C=set(cons)
    objective=parse_poly(d['objective'],n) if 'objective' in d else None
    # Syntactic equality sufficient to prove invariance on all points.
    for g in gs:
        if {(transform(p,g),op,rhs) for p,op,rhs in C}!=C:return {'status':'INVARIANCE_NOT_CERTIFIED','reason':'constraint relation not invariant by sufficient polynomial transformation test; use a verified subgroup, direct search or prove semantic invariance separately','generator':g}
        if objective is not None and transform(objective,g)!=objective:return {'status':'INVARIANCE_NOT_CERTIFIED','reason':'objective not invariant by polynomial transformation test; do not optimize one arbitrary representative','generator':g}
    def feasible(x):
        for p,op,rhs in cons:
            v=value(p,x)
            if not {'eq':v==rhs,'le':v<=rhs,'ge':v>=rhs}[op]:return False
        return True
    rows=[];nodes=prunes=leaves=0;count=0
    def visit(x):
        nonlocal nodes,prunes,leaves,count
        nodes+=1
        if violates_lex_prefix(x,G):prunes+=1;return
        if len(x)<n:
            for v in A:visit(x+(v,))
            return
        leaves+=1
        if not feasible(x):return
        # By orbit-stabilizer; keep orbit multiplicity, not group order alone.
        stab=sum(apply(g,x)==x for g in G);weight=len(G)//stab
        assert len(G)%stab==0
        row={'representative':x,'stabilizer_order':stab,'orbit_size':weight}
        if objective is not None:row['objective']=value(objective,x)
        rows.append(row);count+=weight
    visit(())
    for row in rows:row['uniform_labelled_probability']=F(row['orbit_size'],count)
    out={'status':'EXACT_FINITE_QUOTIENT' if rows else 'NO_FEASIBLE_CONFIGURATION','group_order':len(G),'labelled_feasible_count':count,'feasible_orbit_count':len(rows),'prefix_nodes':nodes,'lex_prunes':prunes,'complete_representatives_evaluated':leaves,'orbits':rows,'scope':'finite product alphabet, declared coordinate permutation group, exact syntactic invariance proof and complete lex-leader traversal; no runtime speedup claim'}
    if objective is not None and rows:
        out['min_objective']=min(r['objective'] for r in rows);out['max_objective']=max(r['objective'] for r in rows);out['uniform_labelled_expectation']=sum(r['objective']*r['uniform_labelled_probability'] for r in rows)
        out['min_witness']=next(r['representative'] for r in rows if r['objective']==out['min_objective']);out['max_witness']=next(r['representative'] for r in rows if r['objective']==out['max_objective'])
    return out

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('one JSON path or stdin expected')
        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('rb') as fh:raw=fh.read(1000001)
        else:raw=sys.stdin.buffer.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),default=str,indent=2))
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OSError,UnicodeError,RecursionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
