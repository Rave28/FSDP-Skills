"""Exact bounded decision loss with state-dependent terminal outcomes.
All losses include terminal delivery burden; operation costs are additional.
No probabilities, external actions, or inferred world completeness.
"""
from functools import lru_cache
from fractions import Fraction
from itertools import permutations
import json, sys

def solve(m, order=None, max_nodes=100000, *, allow_skip=False):
    S,O,T=m['states'],m['operations'],m['terminals']
    def integer(x): return type(x) is int and x>=0
    def exact(x):
        if type(x) not in (int,str): raise ValueError('exact rational required')
        return Fraction(x)
    if not S or len(S)>256 or len(O)>8 or not T or len(T)>256 or set(O)&set(T): raise ValueError('model size or action collision')
    if not m['initial'] or len(set(m['initial']))!=len(m['initial']) or not set(m['initial'])<=set(S): raise ValueError('initial states')
    if not all(integer(m[k]) for k in ('deadline','capacity')): raise ValueError('budgets')
    for a in list(O.values())+list(T.values()):
        if not integer(a['time']) or a['time']==0 or not integer(a['load']): raise ValueError('resources')
    if any(exact(a['cost'])<0 for a in O.values()): raise ValueError('negative acquisition cost')
    for s in S.values():
        if not set(s['losses'])<=set(T) or not set(s['observe'])<=set(O): raise ValueError('unknown action')
        for v in s['losses'].values(): exact(v)
        for pairs in s['observe'].values():
            if not pairs or any(not isinstance(y,str) or not y or z not in S for y,z in pairs): raise ValueError('invalid transition')
    if order is not None and (len(set(order))!=len(order) or not set(order)<=set(O)): raise ValueError('order')
    if allow_skip and order is None: raise ValueError("skipping requires a fixed order")
    nodes=0
    @lru_cache(None)
    def rec(C,t,l,R):
        nonlocal nodes
        nodes+=1
        if nodes>max_nodes: raise RuntimeError('LIMIT_EXCEEDED')
        best=None; policy=None
        for a,v in sorted(T.items()):
            if v['time']<=t and v['load']<=l and all(a in S[s]['losses'] for s in C):
                loss=max(exact(S[s]['losses'][a]) for s in C)
                if best is None or loss<best: best,policy=loss,{'terminal':a}
        for q in (R[:1] if order is not None and not allow_skip else R):
            v=O[q]
            if v['time']>t or v['load']>l or any(q not in S[s]['observe'] for s in C): continue
            cells={}
            for s in C:
                for y,z in S[s]['observe'][q]: cells.setdefault(y,set()).add(z)
            remaining = R[R.index(q)+1:] if allow_skip else tuple(x for x in R if x!=q)
            branches={y:rec(tuple(sorted(z)),t-v['time'],l-v['load'],remaining) for y,z in sorted(cells.items())}
            if any(x[0] is None for x in branches.values()): continue
            loss=exact(v['cost'])+max(x[0] for x in branches.values())
            if best is None or loss<best: best,policy=loss,{'operation':q,'branches':{y:x[1] for y,x in branches.items()}}
        return best,policy
    loss,policy=rec(tuple(sorted(m['initial'])),m['deadline'],m['capacity'],tuple(sorted(O) if order is None else order))
    return {'loss':loss,'policy':policy,'nodes':nodes}

def compare(m):
    direct=solve(m,[]); adaptive=solve(m)
    if len(m['operations'])>5: return {'direct':direct,'adaptive':adaptive,'fixed_status':'LIMIT_EXCEEDED'}
    fixed=min((solve(m,p) for p in permutations(m['operations'])),key=lambda x:(x['loss'] is None,x['loss'] or 0))
    subsequence=min((solve(m,p,allow_skip=True) for p in permutations(m['operations'])),key=lambda x:(x['loss'] is None,x['loss'] or 0))
    return {'direct':direct,'adaptive':adaptive,'best_fixed':fixed,'best_fixed_subsequence':subsequence}

if __name__=='__main__':
    try: print(json.dumps(compare(json.load(open(sys.argv[1]))),default=str,indent=2))
    except RuntimeError as e: print(json.dumps({'status':str(e)}));sys.exit(2)
