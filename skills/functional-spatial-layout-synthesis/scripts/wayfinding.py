"""Exact small observation-dependent route recovery with optional signs."""
from wave019_io import *
from collections import defaultdict
from functools import lru_cache
from itertools import combinations

def prepare(d):
    nodes=distinct(d['nodes'],lo=1,hi=16);N=set(nodes);base={}
    for i,n in nodes.items():
        obs=mapping(n['cues']);need(len(obs)<=12,'too many modalities');base[i]={text(k):text(v) for k,v in obs.items()}
    edges={}
    for e in items(d['edges'],0,128):
        a,b,action=text(e['from']),text(e['to']),text(e['action']);need(a in N and b in N and (a,action) not in edges,'unknown node or ambiguous action transition');edges[a,action]=(b,set(unique_text(e['requires'],0,12)))
    profiles=distinct(d['profiles'],lo=1,hi=8);P={}
    for i,p in profiles.items():
        starts=frozenset(unique_text(p['starts'],1,len(N)));goal=text(p['goal']);need(starts<=N and goal in N,'unknown route endpoint');P[i]={'modalities':set(unique_text(p['modalities'],0,12)),'capabilities':set(unique_text(p['capabilities'],0,12)),'starts':starts,'goal':goal,'horizon':integer(p['horizon'],0,12)}
    signs=distinct(d['signs'],lo=0,hi=10);S={}
    for i,s in signs.items():
        node=text(s['node']);need(node in N,'sign node'); signals=mapping(s['signals']);need(1<=len(signals)<=12,'signal count');S[i]=(node,{text(k):text(v) for k,v in signals.items()})
    return base,edges,P,S

def evaluate(base,edges,profiles,signs,chosen,budget):
    obs={i:[(k,'base',v) for k,v in cs.items()] for i,cs in base.items()}
    for i in chosen:
        node,signals=signs[i];obs[node].extend((k,'added',v) for k,v in signals.items())
    outputs={}
    for name,p in profiles.items():
        visible={n:tuple(sorted((k,t,v) for k,t,v in values if k in p['modalities'])) for n,values in obs.items()}
        transitions=defaultdict(dict)
        for (a,action),(b,requires) in edges.items():
            if requires<=p['capabilities']:transitions[a][action]=b
        def partition(B):
            blocks=defaultdict(set)
            for n in sorted(B):blocks[visible[n]].add(n)
            return [(o,frozenset(v)) for o,v in sorted(blocks.items())]
        @lru_cache(None)
        def can(B,k):
            budget[0]-=1
            if budget[0]<0:raise RuntimeError('SEARCH_LIMIT')
            if B==frozenset([p['goal']]):return (0,None)
            if k==0:return None
            common=set.intersection(*(set(transitions[n]) for n in B));best=None
            for a in sorted(common):
                children=partition({transitions[n][a] for n in B});results=[can(c,k-1) for _,c in children]
                if any(v is None for v in results):continue
                cand=(1+max(v[0] for v in results),a)
                if best is None or cand<best:best=cand
            return best
        def policy(B,k):
            v=can(B,k)
            if v is None:return None
            if v[1] is None:return {'belief':sorted(B),'arrived':True}
            a=v[1]
            return {'belief':sorted(B),'action':a,'worst_steps':v[0],'branches':[{'observation':o,'next':policy(b,k-1)} for o,b in partition({transitions[n][a] for n in B})]}
        blocks=partition(p['starts']);results=[can(b,p['horizon']) for _,b in blocks];bad=[{'observation':o,'belief':sorted(b),'common_actions':sorted(set.intersection(*(set(transitions[n]) for n in b)))} for (o,b),v in zip(blocks,results) if v is None]
        outputs[name]={'feasible':not bad,'initial_obstruction':bad,'worst_steps':max(v[0] for v in results) if not bad else None,'policy':[{'observation':o,'next':policy(b,p['horizon'])} for o,b in blocks] if not bad else None}
    return {'feasible':all(v['feasible'] for v in outputs.values()),'profiles':outputs}

def solve(d):
    base,edges,P,S=prepare(d);budget=[integer(d.get('search_limit',250000),1,1000000)];tested=0;baseline=None
    try:
        for k in range(len(S)+1):
            for chosen in combinations(sorted(S),k):
                tested+=1;a=evaluate(base,edges,P,S,chosen,budget)
                if k==0:baseline=a
                if a['feasible']:return {'status':'MINIMUM_OFFERED_SIGN_SET','signs':chosen,'count':k,'tested':tested,'baseline':baseline,'selected':a,'scope':'Deterministic declared route/orientation graph and exact available cues. Not real wayfinding performance or accessibility certification.'}
    except RuntimeError as e:
        if str(e)!='SEARCH_LIMIT':raise
        return {'status':'SEARCH_LIMIT','tested':tested,'baseline':baseline}
    return {'status':'NO_FEASIBLE_OFFERED_SIGN_SET','tested':tested,'baseline':baseline}

if __name__=='__main__':cli(solve)
