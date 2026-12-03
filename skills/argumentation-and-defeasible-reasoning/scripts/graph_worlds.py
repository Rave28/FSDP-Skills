"""Exact target acceptance and fixed observation selection over declared graph worlds."""
from itertools import combinations
from argumentation import analyse, as_names, names
from exact_io import keys, obj, arr, integer, cli

def run(d):
    keys(d,['arguments','target','semantics','worlds','observations'])
    nodes=names(d['arguments'],1,10);target=d['target'];sem=d['semantics']
    if target not in nodes or sem not in ('grounded','complete','preferred','stable'):raise ValueError('invalid target or semantics')
    worlds=obj(d['worlds']);obs=obj(d['observations']);integer(len(worlds),1,24);integer(len(obs),0,12)
    result={}
    for name,edges in worlds.items():
        if not isinstance(name,str) or not name:raise ValueError('invalid world name')
        attacks=[tuple(arr(e,2)) for e in arr(edges)]
        if any(a not in nodes or b not in nodes for a,b in attacks) or len(set(attacks))!=len(attacks):raise ValueError('invalid or duplicate edge')
        ids,extensions,_,_=analyse(nodes,attacks);ext=extensions[sem];bit=1<<ids[target]
        yes=next((s for s in ext if s&bit),None);no=next((s for s in ext if not s&bit),None)
        verdict='NO_EXTENSIONS' if not ext else 'SKEPTICAL' if no is None else 'REJECTED' if yes is None else 'CREDULOUS_ONLY'
        result[name]={'verdict':verdict,'extension_count':len(ext),'accepting':as_names(nodes,yes) if yes is not None else None,'omitting':as_names(nodes,no) if no is not None else None}
    for label,readout in obs.items():
        if not isinstance(label,str) or not label or set(obj(readout))!=set(worlds) or any(not isinstance(v,str) for v in readout.values()):raise ValueError('require one string readout per world')
    pairs=[(a,b) for a,b in combinations(sorted(worlds),2) if result[a]['verdict']!=result[b]['verdict']]
    menu=sorted(obs);cover={q:{p for p in pairs if obs[q][p[0]]!=obs[q][p[1]]} for q in menu}
    missing=set(pairs)-set().union(*cover.values());solutions=[];checked=0
    if not missing:
        for k in range(len(menu)+1):
            for sub in combinations(menu,k):
                checked+=1
                if set().union(*(cover[q] for q in sub))==set(pairs):solutions.append(list(sub))
            if solutions:break
    return {'status':'TARGET_IDENTIFIABLE_IN_MENU' if solutions else 'UNRESOLVED_IN_MENU','worlds':result,'robust_skeptical':all(v['verdict']=='SKEPTICAL' for v in result.values()),'minimum_observations':len(solutions[0]) if solutions else None,'optimal_fixed_sets':solutions,'unresolved_pairs':[list(p) for p in sorted(missing)],'tested_subsets':checked,'scope':'Exact declared graph worlds and deterministic readouts; no factual truth, graph completeness, observation availability or adaptive optimality established.'}

if __name__=='__main__':cli(run)
