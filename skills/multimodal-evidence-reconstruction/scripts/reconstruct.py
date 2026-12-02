#!/usr/bin/env python3
"""Exact closed difference constraints with finite, explicitly admitted correspondence choices.

No media interpretation, network access, probability model, or automatic source admission.
Use rational strings for noninteger quantities. See references/solver-contract.md.
"""
import argparse
from fractions import Fraction
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import re
import sys

F = Fraction


def loads(raw):
    def unique(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError(f'duplicate JSON key: {k}')
            d[k] = v
        return d
    def bad(s):
        raise ValueError(f'nonfinite JSON constant: {s}')
    return json.loads(raw, object_pairs_hook=unique, parse_constant=bad)


def fields(x, required, optional=()):
    if not isinstance(x, dict):
        raise ValueError('expected an object')
    if not set(required) <= x.keys() or not x.keys() <= set(required) | set(optional):
        raise ValueError(f'wrong fields: expected {sorted(required)}, optional {sorted(optional)}, got {sorted(x)}')


def label(x):
    if not isinstance(x, str) or not x.strip() or len(x) > 150:
        raise ValueError('expected nonempty string identifier, <=150 characters')
    return x


def basis(x):
    if not isinstance(x, str) or not x.strip():
        raise ValueError('expected nonempty evidence/assumption description')
    return x


def array(x, limit=1024):
    if not isinstance(x, list) or len(x)>limit:
        raise ValueError(f'expected array with at most {limit} items')
    return x


def number(x):
    if isinstance(x, bool) or not isinstance(x, (int, str)):
        raise ValueError('use an integer or exact rational/decimal string, not a float or boolean')
    if isinstance(x, str) and (len(x)>100 or not re.fullmatch(r'[+-]?(?:\d+(?:\.\d+)?|\d+/\d+)', x)):
        raise ValueError(f'invalid rational: {x!r}')
    try:
        v = F(x)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError(f'invalid rational: {x!r}') from e
    if max(v.numerator.bit_length(),v.denominator.bit_length()) > 400:
        raise ValueError('input rational exceeds size limit')
    return v


def bound(x):
    return None if x is None else number(x)


def fmt(v):
    return None if v is None else str(v)


def pack_intervals(iv):
    return [[fmt(l),fmt(u)] for l,u in iv]


def merge(intervals):
    # None at lower/upper is respectively -/+ infinity. All intervals closed.
    result=[]
    for lo,hi in sorted(intervals,key=lambda x:(x[0] is not None,x[0] or F(0))):
        if not result:
            result.append((lo,hi)); continue
        l,u=result[-1]
        if u is None or lo is None or lo<=u:
            result[-1]=(l,None if u is None or hi is None else max(u,hi))
        else:
            result.append((lo,hi))
    return result


def intersect(A,B):
    # Inputs are sorted, merged unions. Advance the interval ending first.
    pieces=[]; i=j=0
    while i<len(A) and j<len(B):
        a,b=A[i];c,d=B[j]
        lo=c if a is None else a if c is None else max(a,c)
        hi=d if b is None else b if d is None else min(b,d)
        if lo is None or hi is None or lo<=hi:pieces.append((lo,hi))
        if b==d:i+=1;j+=1
        elif d is None or (b is not None and b<d):i+=1
        else:j+=1
    return merge(pieces)


def expand(intervals,e):
    return merge([(None if a is None else a-e,None if b is None else b+e) for a,b in intervals])


def sign_set(intervals):
    tests=(('negative',lambda l,u:l is None or l<0),
           ('zero',lambda l,u:(l is None or l<=0) and (u is None or u>=0)),
           ('positive',lambda l,u:u is None or u>0))
    return [name for name, pred in tests if any(pred(l,u) for l,u in intervals)]


def validate(p):
    fields(p, ('scope','variables','origins','constraints','choice_groups','forbidden','queries'))
    basis(p['scope'])
    v=p['variables']
    if not isinstance(v,dict) or not 1<=len(v)<=40: raise ValueError('declare 1 to 40 variables')
    for k,x in v.items():label(k);label(x)
    origins=p['origins']
    if not isinstance(origins,dict) or set(origins)!=set(v.values()):raise ValueError('declare one origin for every dimension/frame coordinate')
    for d,o in origins.items():
        if not isinstance(o,str) or o not in v or v[o]!=d:raise ValueError('origin must belong to its dimension')
    ix={name:i for i,name in enumerate(v)}
    cids=set()
    def pair(x):
        a,b=x['from'],x['to']
        if not isinstance(a,str) or not isinstance(b,str) or a not in v or b not in v or v[a]!=v[b]:
            raise ValueError('unknown variable or mixed coordinate dimensions')
        return ix[a],ix[b]
    def edges(cs):
        out=[]
        for c in array(cs,512):
            fields(c,('id','from','to','lower','upper','basis'))
            id=label(c['id']);basis(c['basis']);a,b=pair(c)
            if id in cids:raise ValueError(f'duplicate constraint ID {id}')
            cids.add(id)
            l,u=bound(c['lower']),bound(c['upper'])
            if l is None and u is None:raise ValueError('vacuous constraint; omit it or record in evidence ledger')
            if l is not None and u is not None and l>u:raise ValueError(f'inverted interval {id}')
            if u is not None:out.append((a,b,u,id,'upper'))
            if l is not None:out.append((b,a,-l,id,'lower'))
        return out
    common=edges(p['constraints']); groups={}
    for g in array(p['choice_groups'],16):
        fields(g,('id','basis','options'))
        id=label(g['id']);basis(g['basis'])
        if id in groups:raise ValueError('duplicate group')
        opts={}
        for o in array(g['options'],32):
            fields(o,('id','constraints'))
            oid=label(o['id'])
            if oid in opts:raise ValueError('duplicate option')
            opts[oid]=edges(o['constraints'])
        if not opts:raise ValueError('choice group cannot be empty')
        groups[id]=opts
    if len(cids)>1024:raise ValueError('too many declared constraints')
    forbidden=[]; fids=set()
    for f in array(p['forbidden'],512):
        fields(f,('id','choices','basis'))
        id=label(f['id']);basis(f['basis'])
        if id in fids:raise ValueError('duplicate forbidden ID')
        fids.add(id);ch=f['choices']
        if not isinstance(ch,dict) or not ch:raise ValueError('forbidden choice tuple must not be empty')
        for g,o in ch.items():
            if not isinstance(o,str) or g not in groups or o not in groups[g]:raise ValueError('unknown forbidden choice')
        forbidden.append((id,ch))
    queries={}
    for q in array(p['queries'],16):
        fields(q,('id','from','to'),('observation_error',))
        id=label(q['id']);a,b=pair(q);e=number(q.get('observation_error',0))
        if id in queries or e<0:raise ValueError('duplicate query or negative error bound')
        queries[id]=(a,b,e)
    if not queries:raise ValueError('at least one query required')
    return list(v),v,origins,ix,common,groups,forbidden,queries


def potential(n,edges):
    # Bellman-Ford with implicit super-source of zero-weight edges to all nodes.
    d=[F(0)]*n;pred=[None]*n;last=None
    for _ in range(n):
        last=None
        for e in edges:
            a,b,w,_,_=e
            if d[a]+w<d[b]:
                d[b]=d[a]+w;pred[b]=e;last=b
        if last is None:return d,None
    # A predecessor walk from the nth relaxation reaches a negative cycle.
    x=last
    for _ in range(n):x=pred[x][0]
    start=x;rev=[]
    while True:
        e=pred[x];rev.append(e);x=e[0]
        if x==start:break
        if len(rev)>n:raise RuntimeError('invalid cycle witness')
    cycle=rev[::-1]
    if sum(e[2] for e in cycle)>=0:raise RuntimeError('nonnegative cycle witness')
    return None,cycle


def closure(n,edges):
    d=[[None]*n for _ in range(n)]
    for i in range(n):d[i][i]=F(0)
    for a,b,w,_,_ in edges:
        if d[a][b] is None or w<d[a][b]:d[a][b]=w
    for k in range(n):
        for i in range(n):
            x=d[i][k]
            if x is None:continue
            for j in range(n):
                y=d[k][j]
                if y is None:continue
                z=x+y
                if d[i][j] is None or z<d[i][j]:d[i][j]=z
    if any(d[i][i]<0 for i in range(n)):raise RuntimeError('closure disagrees with feasibility')
    return d


def projection(d,a,b):
    return (None if d[b][a] is None else -d[b][a],d[a][b])


def witness(d,names,dims,origins,ix):
    return {x:str(d[ix[x]]-d[ix[origins[dims[x]]]]) for x in names}


def endpoint(edges,n,a,b,v,names,dims,origins,ix):
    if v is None:return None
    d,cy=potential(n,edges+[(a,b,v,'@query','upper'),(b,a,-v,'@query','lower')])
    if cy is not None:raise RuntimeError('finite endpoint failed to lift')
    return witness(d,names,dims,origins,ix)


def reconstruct(p,max_branches=256):
    if isinstance(max_branches,bool) or not isinstance(max_branches,int) or not 1<=max_branches<=4096:
        raise ValueError('max_branches must be an integer in [1,4096]')
    names,dims,origins,ix,common,groups,forbidden,queries=validate(p)
    n=len(names);raw=prod(map(len,groups.values()))
    # Graph-work admission estimate, not an elapsed-time or total-operation guarantee.
    max_edges=len(common)+sum(max(map(len,o.values())) for o in groups.values())
    work=raw*(n**3+n*(max_edges+2)*(1+2*len(queries)))
    coverage={'raw_branches':raw,'checked_branches':0,'forbidden_branches':0,'inconsistent_branches':0,'feasible_branches':0}
    result={'scope':p['scope'],'coverage':coverage,'model':'finite exhaustive choices plus closed real difference constraints; no source validation'}
    if raw>max_branches or work>50_000_000:
        result.update(status='UNKNOWN_LIMIT',reason='preflight branch or conservative work cap; no universal or inconsistency result',work_estimate=work)
        return result
    rows=[];possible={g:[] for g in groups};all_iv={q:[] for q in queries}
    by_option={q:{g:{o:[] for o in opts} for g,opts in groups.items()} for q in queries}
    for selected in product(*(list(opts) for opts in groups.values())):
        choices=dict(zip(groups,selected));r={'choices':choices};coverage['checked_branches']+=1
        blocked=[id for id,ch in forbidden if all(choices[g]==o for g,o in ch.items())]
        if blocked:
            r.update(status='FORBIDDEN',forbidden_ids=blocked);coverage['forbidden_branches']+=1;rows.append(r);continue
        edges=common+[e for g,o in choices.items() for e in groups[g][o]]
        p0,cy=potential(n,edges)
        if cy is not None:
            r.update(status='INCONSISTENT',negative_cycle=[{'from':names[a],'to':names[b],'weight':str(w),'constraint_id':id,'side':side} for a,b,w,id,side in cy])
            coverage['inconsistent_branches']+=1;rows.append(r);continue
        coverage['feasible_branches']+=1
        for g,o in choices.items():
            if o not in possible[g]:possible[g].append(o)
        d=closure(n,edges);r.update(status='FEASIBLE',witness=witness(p0,names,dims,origins,ix),queries={})
        for q,(a,b,e) in queries.items():
            lo,hi=projection(d,a,b);all_iv[q].append((lo,hi))
            for g,o in choices.items():by_option[q][g][o].append((lo,hi))
            r['queries'][q]={'interval':[fmt(lo),fmt(hi)],'lower_witness':endpoint(edges,n,a,b,lo,names,dims,origins,ix),'upper_witness':endpoint(edges,n,a,b,hi,names,dims,origins,ix)}
        rows.append(r)
    result['branches']=rows
    if not coverage['feasible_branches']:
        result.update(status='INCONSISTENT_MODEL',reason='all declared branches excluded or contradictory; no vacuous target claim');return result
    result.update(status='EXACT_MODEL_RESULT',feasible_options=possible,queries={})
    for q,(a,b,e) in queries.items():
        intervals=merge(all_iv[q]);discrimination={}
        for g,opts in by_option[q].items():
            legal={o:merge(iv) for o,iv in opts.items() if iv}
            predicted={o:expand(iv,e) for o,iv in legal.items()}
            overlaps=[]
            for x,y in combinations(predicted,2):
                z=intersect(predicted[x],predicted[y])
                if z:overlaps.append({'options':[x,y],'intervals':pack_intervals(z)})
            discrimination[g]={'status':'ALREADY_RESOLVED' if len(legal)==1 else ('DISJOINT' if not overlaps else 'OVERLAP'),'true_intervals_by_option':{o:pack_intervals(iv) for o,iv in legal.items()},'possible_readings_by_option':{o:pack_intervals(iv) for o,iv in predicted.items()},'pairwise_disjoint':None if len(legal)==1 else not overlaps,'overlaps':overlaps}
        result['queries'][q]={'from':names[a],'to':names[b],'dimension':dims[names[a]],'intervals':pack_intervals(intervals),'signs':sign_set(intervals),'identified':len(intervals)==1 and intervals[0][0] is not None and intervals[0][0]==intervals[0][1],'observation_error':str(e),'discrimination':discrimination}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',help='JSON file or - for stdin')
    parser.add_argument('--max-branches',type=int,default=256)
    args=parser.parse_args()
    try:
        if args.input=='-':raw=sys.stdin.read(2_000_001)
        else:
            with Path(args.input).open('r',encoding='utf-8') as f:raw=f.read(2_000_001)
        if len(raw)>2_000_000:raise ValueError('input exceeds character limit')
        result=reconstruct(loads(raw),args.max_branches)
        print(json.dumps(result,indent=2,ensure_ascii=False));return 0
    except (ValueError, OSError, RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)}));return 2

if __name__=='__main__':sys.exit(main())
