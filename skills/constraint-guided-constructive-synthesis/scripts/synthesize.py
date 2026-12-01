#!/usr/bin/env python3
"""Finite relational integer-expression synthesis. No execution of input code.
Completeness/minimality apply only to the declared tree grammar, rows, bounds,
and constraints, and only after a decisive search result.
"""
import argparse
import itertools
import json
import re
import sys
from pathlib import Path

OPS = {'min': (2, min), 'max': (2, max), 'add': (2, lambda a,b:a+b),
       'sub': (2, lambda a,b:a-b), 'neg': (1, lambda a:-a), 'abs': (1, abs)}
MAX_BYTES = 2*1024*1024
MAX_SIGNATURES = 20000


def need(test, message):
    if not test:
        raise ValueError(message)


def fields(obj, keys):
    need(type(obj) is dict and set(obj)==set(keys.split()), 'expected fields: '+keys)


def ident(x):
    return type(x) is str and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_-]{0,63}',x) is not None


def ints(x, lo, hi):
    return type(x) is int and lo<=x<=hi


def unique_list(x, predicate, lower, upper, field):
    need(type(x) is list and lower<=len(x)<=upper and all(predicate(v) for v in x), 'invalid '+field)
    need(len(set(x))==len(x), 'duplicate '+field)
    return x


def prepare(m):
    fields(m,'variables constants operators rows constraints initial_constraints max_nodes max_attempts')
    names=unique_list(m['variables'],ident,1,6,'variables')
    consts=unique_list(m['constants'],lambda x:ints(x,-1000,1000),0,12,'constants')
    ops=unique_list(m['operators'],lambda x:type(x) is str and x in OPS,0,len(OPS),'operators')
    need(ints(m['max_nodes'],1,15),'max_nodes must be 1..15')
    need(ints(m['max_attempts'],1,500000),'max_attempts must be 1..500000')
    need(type(m['rows']) is list and 1<=len(m['rows'])<=64,'rows must have 1..64 entries')
    rows={}
    for r in m['rows']:
        fields(r,'id values');key=r['id'];v=r['values']
        need(ident(key) and key not in rows,'invalid or duplicate row id')
        need(type(v) is list and len(v)==len(names) and all(ints(x,-1000,1000) for x in v),'invalid row values')
        rows[key]=dict(zip(names,v))
    need(type(m['constraints']) is list and 1<=len(m['constraints'])<=512,'constraints must have 1..512 entries')
    constraints={}
    for c in m['constraints']:
        fields(c,'id terms lower upper');key=c['id'];t=c['terms'];lo=c['lower'];hi=c['upper']
        need(ident(key) and key not in constraints,'invalid or duplicate constraint id')
        need(type(t) is dict and t and all(k in rows and ints(v,-1000,1000) and v!=0 for k,v in t.items()),'invalid linear terms')
        need((lo is not None or hi is not None) and all(x is None or ints(x,-10**9,10**9) for x in (lo,hi)),'invalid bounds')
        need(lo is None or hi is None or lo<=hi,'inverted bounds')
        constraints[key]=c
    initial=unique_list(m['initial_constraints'],lambda x:type(x) is str and x in constraints,0,len(constraints),'initial constraints')
    return names,consts,ops,rows,constraints,list(initial)


def evaluate(expr, env):
    """Evaluate a generated AST using explicit integer operators."""
    op=expr[0]
    if op=='var':return env[expr[1]]
    if op=='const':return expr[1]
    arity,fn=OPS[op]
    need(len(expr)==arity+1,'invalid AST arity')
    return fn(*(evaluate(a,env) for a in expr[1:]))


def display(expr):
    op=expr[0]
    if op in ('var','const'):return str(expr[1])
    return op+'('+', '.join(display(x) for x in expr[1:])+')'


def violation(c, values):
    v=sum(a*values[r] for r,a in c['terms'].items())
    if (c['lower'] is not None and v<c['lower']) or (c['upper'] is not None and v>c['upper']):
        return {'constraint':c['id'],'value':v,'lower':c['lower'],'upper':c['upper'],
                'row_values':{k:values[k] for k in c['terms']}}
    return None


class Limit(Exception):
    pass


def solve(m):
    names,constants,ops,rows,constraints,active=prepare(m)
    attempts=0;trace=[];max_nodes=m['max_nodes']
    def search():
        # A fresh semantic quotient for the enlarged set of active rows.
        # Retaining only the previous representatives would be incomplete.
        nonlocal attempts
        active_rows=[r for r in rows if any(r in constraints[c]['terms'] for c in active)]
        idx={r:i for i,r in enumerate(active_rows)}
        conditions=[constraints[c] for c in active]
        buckets=[[] for _ in range(max_nodes+1)];seen=set()
        def admit(cost,expr,sig):
            nonlocal attempts
            if attempts>=m['max_attempts']:raise Limit('attempt_limit')
            attempts+=1
            if sig in seen:return None
            if len(seen)>=MAX_SIGNATURES:raise Limit('signature_limit_per_round')
            seen.add(sig);buckets[cost].append((expr,sig))
            for c in conditions:
                v=sum(a*sig[idx[r]] for r,a in c['terms'].items())
                if (c['lower'] is not None and v<c['lower']) or (c['upper'] is not None and v>c['upper']):return None
            return expr,cost
        def result(hit):return hit,len(seen),len(active_rows)
        for var in names:
            hit=admit(1,['var',var],tuple(rows[r][var] for r in active_rows))
            if hit:return result(hit)
        for val in constants:
            hit=admit(1,['const',val],(val,)*len(active_rows))
            if hit:return result(hit)
        for cost in range(2,max_nodes+1):
            for op in ops:
                arity,fn=OPS[op]
                if arity==1:
                    for a,sa in buckets[cost-1]:
                        hit=admit(cost,[op,a],tuple(map(fn,sa)))
                        if hit:return result(hit)
                else:
                    for i in range(1,cost-1):
                        j=cost-1-i
                        for (a,sa),(b,sb) in itertools.product(buckets[i],buckets[j]):
                            hit=admit(cost,[op,a,b],tuple(fn(x,y) for x,y in zip(sa,sb)))
                            if hit:return result(hit)
        return result(None)
    while True:
        prior=attempts
        try:
            hit,count,nrows=search()
        except Limit as e:
            return {'status':'SEARCH_LIMIT','limit':str(e),'attempts':attempts,'active_constraints':active,'rounds':trace,
                    'scope':'no exhaustion or solution assertion'}
        round_={'active_constraints':list(active),'active_rows':nrows,'attempts':attempts-prior,'distinct_signatures':count}
        if hit is None:
            trace.append({**round_,'result':'EXHAUSTED_ACTIVE_GRAMMAR'})
            return {'status':'NO_SOLUTION_WITHIN_BOUND','max_nodes':max_nodes,'attempts':attempts,'rounds':trace,
                    'scope':'complete for declared finite tree grammar, rows and constraints through max_nodes'}
        expr,cost=hit
        vals={r:evaluate(expr,v) for r,v in rows.items()}
        fails=[x for c in constraints.values() if (x:=violation(c,vals)) is not None]
        round_.update({'expression':expr,'nodes':cost,'counterexample':fails[0] if fails else None})
        trace.append(round_)
        if not fails:
            return {'status':'VERIFIED_FINITE','expression':expr,'formula':display(expr),'nodes':cost,
                    'values':vals,'constraints_checked':len(constraints),'attempts':attempts,'rounds':trace,
                    'scope':'minimum tree node count for declared grammar and finite relational specification; no automatic infinite-domain claim'}
        key=fails[0]['constraint']
        assert key not in active, 'active constraint must hold'
        active.append(key)


def unique_json(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'duplicate JSON key');out[k]=v
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');args=p.parse_args()
    try:
        if args.input:
            with Path(args.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        need(len(raw)<=MAX_BYTES,'input exceeds 2 MiB')
        obj=json.loads(raw,object_pairs_hook=unique_json)
        print(json.dumps(solve(obj),indent=2,allow_nan=False))
    except (ValueError,TypeError,OSError,RecursionError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
