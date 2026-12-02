"""Exact finite one-shot partial-order trace check and minimum precedence repair."""
from itertools import combinations
from collections import deque
from exact_io import cli,keys,arr,obj,integer

class Limit(Exception):pass

def solve(d):
    keys(d,['states','initial','events','precedence','forbidden','final_allowed'],['offered_edges','protect_incomparable','search_limit'])
    def names(x,k):
        a=arr(x)
        if not 1<=len(a)<=k or any(type(t) is not str or not t for t in a) or len(set(a))!=len(a):raise ValueError('invalid names')
        return a
    S=names(d['states'],64);ix={s:i for i,s in enumerate(S)};initial=ix[d['initial']];bad={ix[s] for s in arr(d['forbidden'])};goal={ix[s] for s in arr(d['final_allowed'])};E=obj(d['events']);ev=names(list(E),14);n=len(ev);ids={s:i for i,s in enumerate(ev)};T=[]
    for e in ev:T.append([ix[s] for s in arr(E[e],len(S))])
    def edge_list(x):
        ret=[]
        for a,b in arr(x):
            i,j=ids[a],ids[b]
            if i==j:raise ValueError('self precedence')
            ret.append((i,j))
        return ret
    base=edge_list(d['precedence']);off=edge_list(d.get('offered_edges',[]));protect=edge_list(d.get('protect_incomparable',[]));
    if len(off)>12 or len(set(off))!=len(off):raise ValueError('offered edge limit or duplicate')
    limit=integer(d.get('search_limit',250000),1,1000000);visits=0;full=(1<<n)-1
    def closure(edges):
        R=[0]*n
        for a,b in edges:R[a]|=1<<b
        for k in range(n):
            for i in range(n):
                if R[i]>>k&1:R[i]|=R[k]
        if any(R[i]>>i&1 for i in range(n)):return None
        return R
    B=closure(base)
    if B is None or any((B[i]>>j&1) or (B[j]>>i&1) for i,j in protect):raise ValueError('base cycle or incompatible protected concurrency')
    def check(edges):
        nonlocal visits
        R=closure(edges)
        if R is None:return {'status':'CYCLIC_ORDER'}
        if any((R[i]>>j&1) or (R[j]>>i&1) for i,j in protect):return {'status':'PROTECTED_CONCURRENCY_LOST'}
        P=[sum((1<<i for i in range(n) if R[i]>>j&1),0) for j in range(n)];root=(0,initial);Q=deque([root]);prev={root:None};finals=set()
        def witness(x):
            w=[]
            while prev[x] is not None:
                x,e=prev[x];w.append(ev[e])
            return list(reversed(w))
        while Q:
            u=Q.popleft();mask,s=u;visits+=1
            if visits>limit:raise Limit()
            if s in bad or (mask==full and s not in goal):return {'status':'VIOLATION','trace':witness(u),'state':S[s],'all_events_done':mask==full}
            if mask==full:finals.add(S[s]);continue
            for e in range(n):
                if not (mask>>e&1) and P[e]&mask==P[e]:
                    v=(mask|1<<e,T[e][s])
                    if v not in prev:prev[v]=(u,e);Q.append(v)
        return {'status':'ALL_LINEARIZATIONS_VALID','reachable_pairs':len(prev),'final_states':sorted(finals)}
    try:
        original=check(base);out={'original':original,'scope':'each atomic total event occurs exactly once; all topological orders; state-only prefix and final constraints; no fairness or external timing claim'}
        rejects=[]
        for k in range(len(off)+1):
            winners=[]
            for chosen in combinations(range(len(off)),k):
                r=original if not chosen else check(base+[off[j] for j in chosen]);record={'selected':list(chosen),'edges':[[ev[off[j][0]],ev[off[j][1]]] for j in chosen],**r}
                if r['status']=='ALL_LINEARIZATIONS_VALID':winners.append(record)
                else:rejects.append(record)
            if winners:out.update({'status':'MINIMUM_OFFERED_ORDER_REPAIR','repairs':winners,'rejected':rejects,'visits':visits});return out
        out.update({'status':'NO_REPAIR_IN_MENU','rejected':rejects,'visits':visits});return out
    except Limit:return {'status':'SEARCH_LIMIT','visits':visits,'limit':limit}

if __name__=='__main__':cli(solve)
