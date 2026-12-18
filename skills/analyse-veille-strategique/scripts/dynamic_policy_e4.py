"""Optional finite deterministic minimax acquisition; no real actions or access.
States encode all resource, clock, rights and evidence-menu effects. Costs must
be known and equal within a query's current information cell. None = infeasible.
"""
from functools import lru_cache
from decision_math import rational

def solve(model):
    S=model['states']; H=model['horizon']; initial=model['initial']
    if type(H) is not int or not 0<=H<=8 or not isinstance(S,dict) or not 0<len(S)<=128 or not isinstance(initial,list) or not initial or any(s not in S for s in initial):
        raise ValueError('outside declared finite scope')
    if any(not isinstance(s,str) or not s for s in S): raise ValueError('invalid state ID')
    def cost(x):
        c=rational(x)
        if c<0: raise ValueError('negative cost')
        return c
    A={}; Q={}
    for s,row in S.items():
        if set(row)!={'actions','queries'} or not all(isinstance(row[k],dict) for k in row): raise ValueError('state schema')
        A[s]={a:cost(c) for a,c in row['actions'].items()}; Q[s]={}
        for q,tr in row['queries'].items():
            if not isinstance(tr,(tuple,list)) or len(tr)!=3: raise ValueError('transition schema')
            c,y,t=tr
            if not isinstance(y,str) or not y or t not in S: raise ValueError('unknown reply/successor')
            Q[s][q]=(cost(c),y,t)
        if any(not isinstance(x,str) or not x for x in (*A[s],*Q[s])): raise ValueError('invalid action/query ID')
    def common(cell,table): return sorted(set.intersection(*(set(table[s]) for s in cell)))
    @lru_cache(None)
    def dp(cell,h):
        options=[(max(A[s][a] for s in cell),{'act':a}) for a in common(cell,A)]
        if h:
            for q in common(cell,Q):
                costs=set(); branches={}
                for s in cell:
                    c,y,t=Q[s][q]; costs.add(c); branches.setdefault(y,set()).add(t)
                if len(costs)!=1: raise ValueError('query cost not common and known in cell')
                results={y:dp(tuple(sorted(b)),h-1) for y,b in sorted(branches.items())}
                if all(v is not None for v,_ in results.values()):
                    options.append((next(iter(costs))+max(v for v,_ in results.values()),{'query':q,'branches':{y:p for y,(_,p) in results.items()}}))
        return min(options,key=lambda x:x[0]) if options else (None,None)
    v,p=dp(tuple(sorted(set(initial))),H)
    return {'cost':v,'policy':p,'scope':'declared finite deterministic model only'}
