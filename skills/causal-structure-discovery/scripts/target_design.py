"""Exact small-DAG query design under the ideal intervention equivalence oracle.
No statistical or causal-assumption validation; no external calls.
"""
from collections import defaultdict, deque
from itertools import combinations, product
import json
import sys


def skeleton(g):
    return frozenset(tuple(sorted(e)) for e in g)


def parents(n, g):
    p = [set() for _ in range(n)]
    for a, b in g: p[b].add(a)
    return p


def acyclic(n, g):
    p = parents(n, g)
    ready = [i for i in range(n) if not p[i]]
    count = 0
    children = [[] for _ in range(n)]
    for a, b in g: children[a].append(b)
    while ready:
        a = ready.pop(); count += 1
        for b in children[a]:
            p[b].remove(a)
            if not p[b]: ready.append(b)
    return count == n


def signature(n, g):
    s = skeleton(g)
    v = frozenset((a,b,c) for b, ps in enumerate(parents(n,g))
                  for a,c in combinations(sorted(ps),2) if (a,c) not in s)
    return s, v


def mec(n, seed, fixed=()):
    s,v = signature(n,seed)
    es = sorted(s)
    fixed = frozenset(fixed)
    return [g for bits in product((0,1),repeat=len(es))
            if fixed <= (g := frozenset(e if b else e[::-1] for e,b in zip(es,bits)))
            and acyclic(n,g) and signature(n,g)[1] == v]


def reach(n,g,a,b,avoid=()):
    banned = set(avoid)
    if a in banned or b in banned: return False
    seen = {a}; stack = [a]
    while stack:
        u = stack.pop()
        for x,y in g:
            if x != u or y in banned: continue
            if y == b: return True
            if y not in seen: seen.add(y); stack.append(y)
    return False


def query_value(n,g,queries):
    return tuple((a,b) in g if typ == 'edge' else reach(n,g,a,b,avoid)
                 for typ,a,b,avoid in queries)


def sensitive(n,worlds,values):
    index = {g:i for i,g in enumerate(worlds)}
    witnesses = {}
    for i,g in enumerate(worlds):
        p = parents(n,g)
        for a,b in sorted(g):
            if p[b] != p[a] | {a}: continue
            h = (g-{(a,b)}) | {(b,a)}
            j = index.get(h)
            if j is not None and values[i] != values[j]:
                witnesses.setdefault(tuple(sorted((a,b))), (i,j))
    return witnesses


def cut(i,e):
    return (e[0] in i) != (e[1] in i)


def optimize(edges,actions):
    """Shortest path in coverage-mask states. All actions have unit round count."""
    edges = sorted(edges)
    goal = (1<<len(edges))-1
    masks = [sum(1<<k for k,e in enumerate(edges) if cut(a,e)) for a in actions]
    union = 0
    for mask in masks: union |= mask
    if union != goal:
        return None, [e for k,e in enumerate(edges) if not union & (1<<k)]
    prev = {0:None}; queue = deque([0])
    while goal not in prev:
        z = queue.popleft()
        for a,mask in enumerate(masks):
            zz = z|mask
            if zz not in prev: prev[zz]=(z,a); queue.append(zz)
    chosen=[]; z=goal
    while z:
        z,a=prev[z]; chosen.append(a)
    return list(reversed(chosen)), []


def partition(n,worlds,values,actions):
    groups=defaultdict(list)
    for i,g in enumerate(worlds):
        # Compare exact mutilated DAG signatures, not assumed true directions.
        key=tuple(signature(n,frozenset((a,b) for a,b in g if b not in I)) for I in actions)
        groups[key].append(i)
    return list(groups.values())


def solve(d):
    if not isinstance(d,dict) or set(d)-{'nodes','representative','fixed','queries','actions'}:
        raise ValueError('unknown input fields')
    names=d['nodes']; n=len(names)
    if not isinstance(names,list) or not 2<=n<=5 or any(not isinstance(x,str) or not x.strip() for x in names) or len(set(names))!=n:
        raise ValueError('2..5 distinct nonempty node names required')
    ids={s:i for i,s in enumerate(names)}
    def parse_edges(rows):
        if not isinstance(rows,list): raise ValueError('edges must be a list')
        es=[]
        for row in rows:
            if not isinstance(row,list) or len(row)!=2: raise ValueError('edge must be a two-node list')
            a,b=map(ids.__getitem__,row)
            if a==b or (a,b) in es or (b,a) in es: raise ValueError('self, duplicate, or opposite edge')
            es.append((a,b))
        return frozenset(es)
    seed=parse_edges(d['representative']); fixed=parse_edges(d.get('fixed',[]))
    if not acyclic(n,seed) or not skeleton(fixed)<=skeleton(seed): raise ValueError('invalid DAG or fixed edge')
    qs=[]
    if not isinstance(d['queries'],list) or not d['queries']: raise ValueError('nonempty queries required')
    for q in d['queries']:
        if not isinstance(q,dict) or set(q)-{'type','source','target','avoid'}: raise ValueError('invalid query fields')
        typ=q['type']; a=ids[q['source']]; b=ids[q['target']]
        avoid=q.get('avoid',[])
        if typ not in ('edge','ancestor') or a==b or not isinstance(avoid,list) or (typ=='edge' and avoid): raise ValueError('invalid query')
        av=frozenset(map(ids.__getitem__,avoid))
        if len(av)!=len(avoid) or a in av or b in av: raise ValueError('invalid avoided vertices')
        qs.append((typ,a,b,av))
    actions=[]
    if not isinstance(d['actions'],list): raise ValueError('actions must be a list')
    for row in d['actions']:
        if not isinstance(row,list): raise ValueError('invalid intervention')
        I=frozenset(map(ids.__getitem__,row))
        if not I or len(I)!=len(row) or I in actions: raise ValueError('empty or duplicate intervention')
        actions.append(I)
    worlds=mec(n,seed,fixed)
    if not worlds: return {'status':'INCONSISTENT_ORIENTATION_CONSTRAINTS','world_count':0}
    values=[query_value(n,g,qs) for g in worlds]
    w=sensitive(n,worlds,values)
    plan,missing=optimize(w,actions)
    def edge(e): return [names[i] for i in e]
    def graph(i): return [edge(e) for e in sorted(worlds[i])]
    out={'status':'TARGET_IDENTIFIED_WITHOUT_INTERVENTION' if not w else ('EXACT_MINIMUM_NONADAPTIVE_PLAN' if plan is not None else 'IMPOSSIBLE_WITH_OFFERED_ACTIONS'),
         'world_count':len(worlds),'possible_target_vectors':[list(v) for v in sorted(set(values))],
         'sensitive_edges':[edge(e) for e in sorted(w)],
         'witnesses':[{'edge':edge(e),'graphs':[graph(i),graph(j)],'values':[list(values[i]),list(values[j])]} for e,(i,j) in sorted(w.items())],
         'plan':None if plan is None else [[names[i] for i in sorted(actions[a])] for a in plan],
         'uncovered_edges':[edge(e) for e in missing]}
    if plan is not None:
        groups=partition(n,worlds,values,[actions[a] for a in plan])
        if any(len({values[i] for i in group})!=1 for group in groups): raise AssertionError('independent signature partition rejected plan')
        out['remaining_class_sizes']=sorted(map(len,groups))
        out['rounds']=len(plan)
    return out


if __name__=='__main__':
    try:
        if len(sys.argv)!=2: raise ValueError('usage: target_design.py input.json')
        with open(sys.argv[1],encoding='utf-8') as f: data=json.load(f)
        print(json.dumps(solve(data),indent=2))
    except (ValueError,KeyError,TypeError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)})); sys.exit(2)
