#!/usr/bin/env python3
"""Finite trace checks for explicit safety/response contracts and event justice.
No external dependencies. See references/finite-trace-contract.md.
"""
from collections import deque
import json
import sys

MAX_STATES, MAX_EDGES, MAX_RULES = 128, 2048, 10
MAX_PRODUCT, MAX_PRODUCT_EDGES = 30000, 300000
RESERVED = {'__stop__', '__deadlock__'}

class SearchLimit(Exception): pass

def obj(x, fields, name):
    if not isinstance(x, dict) or set(x)-set(fields): raise ValueError(f'invalid {name} object or unknown field')
    return x

def names(x, name, nonempty=False):
    if not isinstance(x,list) or any(type(t) is not str or not t.strip() for t in x) or len(x)!=len(set(x)) or (nonempty and not x):
        raise ValueError(f'invalid {name} list')
    return x

def parse(m):
    obj(m,['states','initial','edges','terminal','justice','justice_windows','spec','intent'],'model')
    states=names(m.get('states'),'states',True); initial=names(m.get('initial'),'initial',True)
    terminal=set(names(m.get('terminal',[]),'terminal')); S=set(states)
    if not (set(initial)|terminal)<=S: raise ValueError('unknown initial or terminal state')
    E=m.get('edges'); edges=[]; outgoing=set()
    if not isinstance(E,list): raise ValueError('edges must be a list')
    if len(states)>MAX_STATES or len(E)>MAX_EDGES: raise SearchLimit('model size exceeds helper limits')
    for e in E:
        if not isinstance(e,list) or len(e)!=3 or type(e[0]) is not str or type(e[1]) is not str or e[0] not in S or e[1] not in S or e[0] in terminal: raise ValueError('invalid edge or outgoing terminal edge')
        a=frozenset(names(e[2],'events'))
        if a&RESERVED: raise ValueError('reserved event on input edge')
        edges.append((e[0],e[1],a)); outgoing.add(e[0])
    for s in states:
        if s not in outgoing: edges.append((s,s,frozenset(['__stop__' if s in terminal else '__deadlock__'])))
    rules=[]; contracts=[]
    for key in ['spec','intent']:
        c=obj(m.get(key,{}),['forbidden','responses'],key); forb=frozenset(names(c.get('forbidden',[]),'forbidden')); ids=set(); indices=[]
        rr=c.get('responses',[])
        if not isinstance(rr,list): raise ValueError('responses must be a list')
        for r in rr:
            obj(r,['id','trigger','response'],'response')
            i=r.get('id')
            if type(i) is not str or not i.strip() or i in ids: raise ValueError('invalid or duplicate response id')
            ids.add(i); indices.append(len(rules)); rules.append((i,frozenset(names(r.get('trigger'),'trigger',True)),frozenset(names(r.get('response'),'response',True))))
        contracts.append((forb,indices))
    if len(rules)>MAX_RULES: raise SearchLimit('too many response monitors')
    j=m.get('justice',[])
    if not isinstance(j,list): raise ValueError('justice must be a list')
    justice=[frozenset(names(x,'justice group',True)) for x in j]
    if len(justice)>16: raise SearchLimit('too many justice groups')
    windows=m.get('justice_windows')
    if 'justice_windows' in m and (not isinstance(windows,list) or len(windows)!=len(justice) or any(type(x) is not int or x<1 for x in windows)): raise ValueError('invalid justice_windows')
    return states,initial,edges,rules,contracts,justice,windows

def update(mask,events,rules):
    for k,(_,t,a) in enumerate(rules):
        if events&a: mask &= ~(1<<k)
        elif events&t: mask |= 1<<k
    return mask

def build(parsed,forbidden=frozenset()):
    states,initial,edges,rules,_,_,_=parsed
    orig={s:[] for s in states}
    for i,(u,v,events) in enumerate(edges):
        if not events&forbidden: orig[u].append((v,i,events))
    roots=[(s,0) for s in initial]; adj={s:[] for s in roots}; todo=deque(roots); ec=0
    while todo:
        u=todo.popleft()
        for v,i,events in orig[u[0]]:
            w=(v,update(u[1],events,rules)); adj[u].append((w,i,events)); ec+=1
            if w not in adj: adj[w]=[]; todo.append(w)
            if len(adj)>MAX_PRODUCT or ec>MAX_PRODUCT_EDGES: raise SearchLimit('reachable monitor product exceeds limit')
    return roots,adj

def bfs(adj,starts,allowed=None):
    pred={v:None for v in starts if allowed is None or v in allowed}; q=deque(pred)
    while q:
        u=q.popleft()
        for v,i,e in adj[u]:
            if v not in pred and (allowed is None or v in allowed): pred[v]=(u,i); q.append(v)
    return pred

def path(pred,v):
    out=[]
    while pred[v] is not None:
        v,i=pred[v]; out.append(i)
    return v,list(reversed(out))

def components(adj,vertices):
    # Iterative Kosaraju; edge-induced subgraph on vertices.
    V=set(vertices); seen=set(); order=[]; rev={u:[] for u in V}
    for u in V:
        for v,_,_ in adj[u]:
            if v in V: rev[v].append(u)
    for s in sorted(V):
        if s in seen: continue
        seen.add(s); stack=[(s,iter(adj[s]))]
        while stack:
            u,it=stack[-1]
            try: v,_,_=next(it)
            except StopIteration: order.append(u); stack.pop(); continue
            if v in V and v not in seen: seen.add(v); stack.append((v,iter(adj[v])))
    seen=set()
    for s in reversed(order):
        if s in seen: continue
        C={s}; seen.add(s); todo=[s]
        while todo:
            u=todo.pop()
            for v in rev[u]:
                if v not in seen: seen.add(v); C.add(v); todo.append(v)
        yield C

def internal(adj,C):
    return [(u,v,i,e) for u in sorted(C) for v,i,e in adj[u] if v in C]

def recurrent(adj,vertices,justice,clear):
    for C in components(adj,vertices):
        E=internal(adj,C)
        if not E: continue
        if any(not any(e&j for _,_,_,e in E) for j in justice): continue
        if any(not any(not (v[1]&(1<<k)) for v in C) for k in clear): continue
        yield C,E

def lasso(adj,starts,justice,clear=(),pending=None):
    pred=bfs(adj,starts); V={u for u in pred if pending is None or u[1]&(1<<pending)}
    for C,E in recurrent(adj,V,justice,clear):
        s=min(C); root,prefix=path(pred,s); cursor=s; cycle=[]
        def go(v):
            nonlocal cursor
            _,p=path(bfs(adj,[cursor],C),v); cycle.extend(p); cursor=v
        for j in justice:
            u,v,i,_=next(e for e in E if e[3]&j); go(u); cycle.append(i); cursor=v
        for k in clear: go(min(v for v in C if not v[1]&(1<<k)))
        if not cycle:
            u,v,i,_=E[0]; go(u); cycle.append(i); cursor=v
        go(s)
        return {'start':root[0],'prefix':prefix,'cycle':cycle}
    return None

def fair_live(adj,justice,clear=()):
    roots=set().union(*(C for C,_ in recurrent(adj,adj,justice,clear)))
    reverse={u:[] for u in adj}
    for u,es in adj.items():
        for v,_,_ in es: reverse[v].append(u)
    live=set(roots); q=deque(roots)
    while q:
        for u in reverse[q.popleft()]:
            if u not in live: live.add(u); q.append(u)
    return live

def edge_witness(adj,roots,justice,clear,labels,live=None):
    if live is None: live=fair_live(adj,justice,clear)
    pred=bfs(adj,roots)
    for u in sorted(pred):
        for v,i,e in adj[u]:
            if not e&labels or v not in live: continue
            suf=lasso(adj,[v],justice,clear)
            assert suf is not None
            root,pre=path(pred,u); return {'start':root[0],'prefix':pre+[i]+suf['prefix'],'cycle':suf['cycle']}
    return None

def qualify(parsed,assume,target):
    rules=parsed[3]; contracts=parsed[4]; justice=parsed[5]
    forbid,clear=contracts[assume] if assume is not None else (frozenset(),[])
    roots,adj=build(parsed,forbid); ok=lasso(adj,roots,justice,clear)
    if ok is None: return {'status':'NO_ADMITTED_TRACE'},{}
    F,R=contracts[target]; live=fair_live(adj,justice,clear); trigger={rules[k][0]:edge_witness(adj,roots,justice,clear,rules[k][1],live) is not None for k in R}
    wit=edge_witness(adj,roots,justice,clear,F,live) if F else None
    if wit: return {'status':'VIOLATED','kind':'safety','witness':wit,'admitted_witness':ok},trigger
    for k in R:
        wit=lasso(adj,roots,justice,clear,k)
        if wit: return {'status':'VIOLATED','kind':'response','id':rules[k][0],'witness':wit,'admitted_witness':ok},trigger
    return {'status':'HOLDS','admitted_witness':ok},trigger

def deadline(parsed,k):
    justice=parsed[5]; windows=parsed[6]; roots,adj=build(parsed); pred=bfs(adj,roots)
    if lasso(adj,roots,justice) is None: return {'status':'NO_ADMITTED_TRACE'}
    if lasso(adj,roots,justice,pending=k): return {'status':'QUALITATIVE_RESPONSE_FALSE'}
    live=fair_live(adj,justice)
    V={u for u in pred if u in live and u[1]&(1<<k)}
    if not V: return {'status':'NO_PENDING_STATE','response_within_edges':0}
    comps=list(components(adj,V)); idx={u:i for i,C in enumerate(comps) for u in C}; weights=[]; proof=[]
    for C in comps:
        E=internal(adj,C); missing=[j for j,J in enumerate(justice) if not any(e&J for _,_,_,e in E)]
        if E:
            if not missing: raise AssertionError('qualitative counterexample missed')
            if windows is None: return {'status':'QUALITATIVE_ONLY','unbounded_uniform_delay':True,'pumpable_pending_scc':[[u[0],u[1]] for u in sorted(C)]}
            chosen=min(missing,key=lambda j:(windows[j],j)); w=windows[chosen]-1
        else: chosen=None; w=0
        weights.append(w); proof.append({'states':[[u[0],u[1]] for u in sorted(C)],'missing_justice':chosen,'internal_edge_bound':w})
    out=[set() for C in comps]; indeg=[0]*len(comps)
    for u in V:
        for v,_,_ in adj[u]:
            if v in V and idx[u]!=idx[v] and idx[v] not in out[idx[u]]:
                out[idx[u]].add(idx[v]); indeg[idx[v]]+=1
    q=deque(i for i,d in enumerate(indeg) if not d); dist=weights[:]; order=[]
    while q:
        i=q.popleft(); order.append(i)
        for j in sorted(out[i]):
            dist[j]=max(dist[j],dist[i]+1+weights[j]); indeg[j]-=1
            if not indeg[j]: q.append(j)
    assert len(order)==len(comps)
    return {'status':'CONDITIONAL_EDGE_BOUND','response_within_edges':max(dist)+1,'pending_sccs':proof,'condensation_edges':[[i,j] for i in range(len(out)) for j in sorted(out[i])], 'bound_not_claimed_tight':windows is not None}

def bounded_feasibility(parsed):
    """Existence of a trace satisfying explicit justice windows, not a scheduler proof."""
    states,initial,edges,_,_,justice,windows=parsed
    if windows is None:return {'status':'NOT_REQUESTED'}
    orig={s:[] for s in states}
    for i,(u,v,ev) in enumerate(edges):orig[u].append((v,i,ev))
    roots=[(s,tuple(0 for _ in justice)) for s in initial];adj={u:[] for u in roots};q=deque(roots);ec=0
    while q:
        u=q.popleft()
        for v,i,ev in orig[u[0]]:
            c=tuple(0 if ev&j else z+1 for j,z in zip(justice,u[1]))
            if any(z>=b for z,b in zip(c,windows)):continue
            w=(v,c);adj[u].append((w,i,ev));ec+=1
            if w not in adj:adj[w]=[];q.append(w)
            if len(adj)>MAX_PRODUCT or ec>MAX_PRODUCT_EDGES:return {'status':'SEARCH_LIMIT'}
    # No acceptance masks needed: bounded windows already constrain every prefix.
    w=lasso(adj,roots,[])
    return {'status':'ADMITTED_BOUNDED_TRACE_EXISTS','witness':w} if w else {'status':'NO_BOUNDED_TRACE'}

def analyze(m):
    p=parse(m); S,st=qualify(p,None,0); I,it=qualify(p,None,1); B,bt=qualify(p,0,1); rev,rt=qualify(p,1,0)
    return {'implementation_spec':S,'implementation_intent':I,'spec_to_intent':B,'intent_to_spec':rev,
            'trigger_possible':{'spec':st,'intent':it,'intent_on_spec_traces':bt,'spec_on_intent_traces':rt},
            'deadlines':{p[3][k][0]:deadline(p,k) for k in p[4][1][1]},
            'bounded_justice_feasibility':bounded_feasibility(p),
            'scope':'All infinite paths of supplied finite graph, conditional on stated event justice; not model extraction, realizability, or physical timing.'}

def replay(m,w):
    """Independent event-sequence semantics for a returned lasso; no SCC/monitor reliance."""
    p=parse(m); edges=p[2]; rules=p[3]; contracts=p[4]; justice=p[5]
    if not isinstance(w,dict) or set(w)!={'start','prefix','cycle'} or w['start'] not in p[1] or not isinstance(w['prefix'],list) or not isinstance(w['cycle'],list) or not w['cycle']: raise ValueError('invalid witness')
    cur=w['start']; words=[]
    for k in ['prefix','cycle']:
        base=cur; seq=[]
        for i in w[k]:
            if type(i) is not int or not 0<=i<len(edges) or edges[i][0]!=cur: raise ValueError('witness edge mismatch')
            _,cur,e=edges[i]; seq.append(e)
        if k=='cycle' and base!=cur: raise ValueError('cycle does not close')
        words.append(seq)
    pre,cyc=words
    def holds(c):
        F,R=c
        if any(e&F for e in pre+cyc): return False
        for k in R:
            _,T,A=rules[k]
            if any(e&A for e in cyc): continue
            if any(e&T for e in cyc): return False
            # No response in cycle, so every trigger in prefix needs a later (or same) response in prefix.
            if any(e&T and not any(z&A for z in pre[i:]) for i,e in enumerate(pre)): return False
        return True
    out={'justice':all(any(e&j for e in cyc) for j in justice),'spec':holds(contracts[0]),'intent':holds(contracts[1])}
    if p[6] is not None:
        out['bounded_justice']=out['justice']
        for j,B in zip(justice,p[6]):
            gap=0
            for ev in pre+cyc+cyc:
                gap=0 if ev&j else gap+1
                if gap>=B:out['bounded_justice']=False
    return out

def reject_duplicate(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key')
        d[k]=v
    return d

def main():
    try:
        if len(sys.argv) not in (2,3): raise ValueError('usage: temporal_bridge.py MODEL.json [WITNESS.json]')
        with open(sys.argv[1],encoding='utf-8') as f: m=json.load(f,object_pairs_hook=reject_duplicate)
        if len(sys.argv)==3:
            with open(sys.argv[2],encoding='utf-8') as f: w=json.load(f,object_pairs_hook=reject_duplicate)
            result=replay(m,w)
        else: result=analyze(m)
        print(json.dumps(result,indent=2)); return 0
    except SearchLimit as e: print(json.dumps({'status':'SEARCH_LIMIT','detail':str(e)})); return 2
    except (ValueError,OSError,TypeError) as e: print(json.dumps({'status':'INVALID_INPUT','detail':str(e)})); return 1
if __name__=='__main__': raise SystemExit(main())
