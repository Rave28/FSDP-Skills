"""Exact small binary CFG forests and finite two-quantifier scope witnesses."""
import json,sys
from itertools import product

def parse(d):
    words=d['tokens'];rules=d['binary'];lex=d['lexical'];start=d['start'];cap=d.get('witness_limit',3)
    if not isinstance(words,list) or not 1<=len(words)<=30 or any(type(w)!=str or not w for w in words):raise ValueError('1..30 explicit nonempty tokens')
    if type(start)!=str or not start or not isinstance(rules,list) or not isinstance(lex,list) or len(rules)+len(lex)>256 or type(cap)!=int or not 1<=cap<=5:raise ValueError('grammar or witness bound')
    def validate(rows,n):
        if any(not isinstance(r,list) or len(r)!=n or any(type(v)!=str or not v for v in r) for r in rows) or len({tuple(r) for r in rows})!=len(rows):raise ValueError('unique explicit string grammar productions')
    validate(rules,3);validate(lex,2)
    n=len(words);chart={}
    def add(key,c,trees):
        old,ts=chart.get(key,(0,[]));chart[key]=(old+c,(ts+trees)[:cap])
    for i,w in enumerate(words):
        for a,b in lex:
            if b==w:add((i,i+1,a),1,[[a,w]])
    for size in range(2,n+1):
        for i in range(n-size+1):
            j=i+size
            for k in range(i+1,j):
                for a,b,c in rules:
                    lb=chart.get((i,k,b));rb=chart.get((k,j,c))
                    if lb and rb:add((i,j,a),lb[0]*rb[0],[[a,l,r] for l in lb[1] for r in rb[1]])
    count,trees=chart.get((0,n,start),(0,[]))
    return {'parse_count':count,'witness_trees':trees,'witnesses_truncated':count>len(trees),'status':'NO_PARSE_IN_DECLARED_GRAMMAR' if not count else 'ONE_PARSE_IN_DECLARED_GRAMMAR' if count==1 else 'STRUCTURAL_AMBIGUITY_IN_DECLARED_GRAMMAR','scope':'binary non-epsilon CFG, explicit tokenization, no automatic semantic interpretation'}

def scope(d):
    a=d['domain_x'];b=d['domain_y'];m=len(a);n=len(b);patterns=d['patterns'];search=d.get('search',False)
    if not isinstance(a,list) or not isinstance(b,list) or not 1<=m<=10 or not 1<=n<=10 or any(type(v)!=str or not v for v in a+b) or len(set(a))!=m or len(set(b))!=n:raise ValueError('nonempty distinct labels for each domain')
    if type(search)!=bool or not isinstance(patterns,list) or len(patterns)!=2:raise ValueError('two explicit scope patterns')
    for p in patterns:
        if not isinstance(p,list) or len(p)!=2 or any(not isinstance(x,list) or len(x)!=2 or x[0] not in ('forall','exists') or x[1] not in ('x','y') for x in p) or {x[1] for x in p}!={'x','y'}:raise ValueError('quantifier and variable binding')
    def check(rel,p):
        domains={'x':a,'y':b}
        def rec(i,env):
            if i==2:return (env['x'],env['y']) in rel
            op,v=p[i];vals=[rec(i+1,{**env,v:t}) for t in domains[v]];return all(vals) if op=='forall' else any(vals)
        outer=p[0][1];inner=p[1][1];table=[]
        for t in domains[outer]:
            vals=[]
            for u in domains[inner]:
                env={outer:t,inner:u};vals.append({'inner_value':u,'predicate':(env['x'],env['y']) in rel})
            table.append({'outer_value':t,'inner_evaluations':vals,'inner_truth':all(v['predicate'] for v in vals) if p[1][0]=='forall' else any(v['predicate'] for v in vals)})
        return {'truth':rec(0,{}),'evaluation':table}
    def result(rel):return [check(rel,p) for p in patterns]
    if search:
        if m*n>12:raise ValueError('countermodel search limited to 12 relation cells')
        pairs=list(product(a,b))
        for bits in product([False,True],repeat=m*n):
            r={p for p,v in zip(pairs,bits) if v};v=result(r)
            if v[0]['truth']!=v[1]['truth']:return {'status':'DISTINGUISHING_FINITE_RELATION','relation':sorted(r),'evaluations':v}
        return {'status':'NO_DISTINCTION_IN_DECLARED_FINITE_DOMAINS','relation_count':2**(m*n)}
    r0=d['relation']
    if not isinstance(r0,list) or any(not isinstance(r,list) or len(r)!=2 or r[0] not in a or r[1] not in b for r in r0) or len({tuple(r) for r in r0})!=len(r0):raise ValueError('unique relation pairs on declared domains')
    return {'status':'EVALUATED_DECLARED_RELATION','relation':r0,'evaluations':result({tuple(r) for r in r0})}

def run(d):
    if d['mode']=='parse':return parse(d)
    if d['mode']=='scope':return scope(d)
    raise ValueError('mode parse or scope')
def main():
    try:print(json.dumps(run(json.load(open(sys.argv[1]))),indent=2))
    except (ValueError,TypeError,KeyError,IndexError) as e:print(json.dumps({'error':str(e)}));sys.exit(2)
if __name__=='__main__':main()
