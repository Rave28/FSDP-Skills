"""Finite full-observation discrete event supervisory synthesis with separate completion semantics."""
from exact_io import arr, keys, integer, obj, cli


def labels(x, lo, hi, kind):
    x=arr(x); integer(len(x),lo,hi)
    if any(type(a) is not str or not a or len(a)>80 for a in x) or len(set(x))!=len(x): raise ValueError('invalid or repeated '+kind)
    return x


def parse(d):
    keys(d,['mode','states','initial','marked','forbidden','events','uncontrollable','transitions'],['observations'])
    states=labels(d['states'],1,100,'states'); events=labels(d['events'],0,64,'events')
    S=set(states); E=set(events); F=set(labels(d['forbidden'],0,len(S),'forbidden')); M=set(labels(d['marked'],0,len(S),'marked')); U=set(labels(d['uncontrollable'],0,len(E),'uncontrollable'))
    if d['initial'] not in S or not (M|F)<=S or not U<=E: raise ValueError('unknown state or event')
    ts={s:{} for s in states}
    for t in arr(d['transitions']):
        a,e,b=arr(t,3)
        if a not in S or b not in S or e not in E or e in ts[a]: raise ValueError('transition not deterministic or contains unknown name')
        ts[a][e]=b
    if 'observations' in d:
        o=obj(d['observations'])
        if set(o)!=S or any(type(v) is not str or not v or len(v)>80 for v in o.values()): raise ValueError('complete observation map required')
    return S,E,F,M,U,ts,d['initial']


def predecessors(S, targets, ts):
    r=set(targets)&S
    while True:
        n=r|{s for s in S if any(t in r for t in ts[s].values())}
        if n==r:return r
        r=n


def reachable(initial,edges):
    r={initial}; stack=[initial]
    while stack:
        a=stack.pop()
        for b in edges[a].values():
            if b not in r:r.add(b);stack.append(b)
    return r


def observation_audit(d,R,edges,ts,U):
    if 'observations' not in d:return None
    requirements={}; conflicts=[]
    for s in sorted(R):
        obs=d['observations'][s]
        for e in sorted(set(ts[s])-U):
            by=requirements.setdefault((obs,e),{}); by.setdefault(e in edges[s],[]).append(s)
    for (obs,e),by in sorted(requirements.items()):
        if len(by)==2:conflicts.append({'observation':obs,'event':e,'must_enable_in':by[True],'must_disable_in':by[False]})
    return {'implementable_as_memoryless_observation_map':not conflicts,'conflicts':conflicts,'scope':'exact full-observation policy on its reachable states; not general partial-observation synthesis','required_enabled_pairs':[[o,e] for (o,e),by in sorted(requirements.items()) if True in by] if not conflicts else None}


def nonblocking(d):
    S,E,F,M,U,ts,initial=parse(d); K=S-F; eliminated=[{'reason':'FORBIDDEN','states':sorted(F)}] if F else []
    while True:
        bad={s for s in K if any(e in U and t not in K for e,t in ts[s].items())}
        if bad:
            eliminated.append({'reason':'UNCONTROLLABLE_ESCAPE','witnesses':[[s,e,t] for s in sorted(bad) for e,t in sorted(ts[s].items()) if e in U and t not in K],'states':sorted(bad)})
            K-=bad
        co=predecessors(K,M,ts); blocked=K-co
        if blocked: eliminated.append({'reason':'NO_MARKED_CONTINUATION','states':sorted(blocked)});K=co
        if not bad and not blocked:break
    result={'status':'MAXIMAL_NONBLOCKING' if initial in K else 'NO_FEASIBLE_SUPERVISOR','viable_states':sorted(K),'elimination_ledger':eliminated,'reachable_states':[],'enabled':{},'completion_paths':{},'eventual_completion_certified':False}
    if initial not in K:return result
    edges={s:{e:t for e,t in sorted(ts[s].items()) if t in K} for s in K}; R=reachable(initial,edges)
    assert all(e not in U or t in K for s in R for e,t in ts[s].items()) and predecessors(R,M,ts)==R
    # shortest marked paths, existential continuation not fairness
    dist={s:0 for s in R&M}; nxt={}
    while len(dist)<len(R):
        add={}
        for s in sorted(R-set(dist)):
            choices=[(dist[t],e,t) for e,t in edges[s].items() if t in dist]
            if choices:
                k,e,t=min(choices);add[s]=k+1;nxt[s]=(e,t)
        assert add;dist.update(add)
    paths={}
    for s in sorted(R):
        here=s; path=[]
        while here not in M:e,t=nxt[here];path.append(e);here=t
        paths[s]=path
    result.update({'reachable_states':sorted(R),'enabled':{s:edges[s] for s in sorted(R)},'completion_paths':paths,'observation_audit':observation_audit(d,R,edges,ts,U),'completion_scope':'each reachable state has some finite marked continuation; universal progress is not certified'})
    return result


def termination(d):
    S,E,F,M,U,ts,initial=parse(d); allowed=S-F; rank={s:0 for s in sorted(M&allowed)};rounds=[sorted(rank)]
    # explicit terminal stopping at marked states; adversary chooses any enabled event until then
    while True:
        W=set(rank); add=[]
        for s in sorted(allowed-W):
            u=[t for e,t in ts[s].items() if e in U]; c=[t for e,t in ts[s].items() if e not in U]
            if all(t in W for t in u) and (u or any(t in W for t in c)):add.append(s)
        if not add:break
        rounds.append(add); rank.update({s:len(rounds)-1 for s in add})
    policy={}
    for s in sorted(rank):
        if rank[s]==0:policy[s]={};continue
        policy[s]={e:t for e,t in sorted(ts[s].items()) if t in rank and rank[t]<rank[s]}
        assert policy[s] and all(e in policy[s] for e in ts[s] if e in U)
    return {'status':'SURE_TERMINATION' if initial in rank else 'NO_SURE_TERMINATING_POLICY','winning_states':sorted(rank),'ranks':rank,'attractor_rounds':rounds,'initial_worst_event_bound':rank.get(initial),'enabled_until_stop':policy,'scope':'marked states are terminal by explicit stop assumption; all enabled events adversarial; no clock or fairness guarantee'}


def run(d):
    if d.get('mode')=='nonblocking': return nonblocking(d)
    if d.get('mode')=='termination': return termination(d)
    raise ValueError('unknown mode')

if __name__=='__main__':cli(run)
