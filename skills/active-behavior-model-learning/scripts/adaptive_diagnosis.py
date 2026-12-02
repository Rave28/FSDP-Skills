"""Exact finite no-reset adaptive diagnosis under declared action availability."""
from collections import deque
import json
import sys
from pathlib import Path
import behavior as base


def solve(d):
    base.fields(d,('model','initial_states','allowed_actions','target'),('max_beliefs',))
    m=base.machine(d['model']);raw=d['initial_states'];menus=d['allowed_actions'];target=d['target']
    base.req(type(raw) is list and 1<=len(raw)<=m.n,'nonempty initial-state subset required')
    initial=[base.integer(s,0,m.n-1) for s in raw]
    base.req(len(set(initial))==len(initial),'duplicate initial state')
    base.req(type(menus) is list and len(menus)==m.n,'one action menu per model state required')
    allowed=[]
    for xs in menus:
        base.req(type(xs) is list and all(type(a) is str and a in m.alphabet for a in xs) and len(set(xs))==len(xs),'invalid action menu')
        allowed.append(set(xs))
    base.req(target in ('initial_state','current_state'),'unknown target')
    cap=base.integer(d.get('max_beliefs',4096),1,4096)
    which=0 if target=='initial_state' else 1
    root=tuple((i,i) for i in sorted(initial));beliefs=[root];idx={root:0};edges=[];goals=set();queue=deque([0])
    while queue:
        i=queue.popleft();B=beliefs[i];row={};edges.append(row)
        if len({w[which] for w in B})==1:
            goals.add(i);continue
        for ai,a in enumerate(m.alphabet):
            if not all(a in allowed[s] for _,s in B):continue
            groups={}
            for origin,s in B:
                t,y=m.transitions[s][ai];groups.setdefault(y,[]).append((origin,t))
            out={}
            for y,ws in sorted(groups.items()):
                child=tuple(sorted(ws))
                if child not in idx:
                    if len(beliefs)>=cap:return {'status':'UNKNOWN_LIMIT','minimum_worst_case_steps':None,'reason':'belief cap; no complete certificate','beliefs_discovered':len(beliefs)}
                    idx[child]=len(beliefs);beliefs.append(child);queue.append(idx[child])
                out[y]=idx[child]
            row[a]=out
    rank={i:0 for i in goals};choice={}
    while True:
        add={}
        for i,row in enumerate(edges):
            if i in rank:continue
            candidates=[(1+max(rank[j] for j in children.values()),a) for a,children in row.items() if all(j in rank for j in children.values())]
            if candidates:add[i]=min(candidates)
        if not add:break
        for i,(r,a) in add.items():rank[i]=r;choice[i]=a
    nodes=[]
    for i,B in enumerate(beliefs):
        a=choice.get(i);node={'belief':[list(w) for w in B],'rank':rank.get(i),'actions':edges[i],'action':a,'successors':edges[i][a] if a is not None else {}}
        if i in goals:node['target_value']=B[0][which]
        nodes.append(node)
    return {'status':'EXACT_MINIMUM_ADAPTIVE_DEPTH' if 0 in rank else 'NO_FINITE_ADAPTIVE_POLICY','minimum_worst_case_steps':rank.get(0),'target':target,'root':0,'nodes':nodes,'scope':'supplied complete deterministic model, no reset, only common declared actions, observed output on every step; no physical experiment or authorization'}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError('one JSON path required')
        with Path(sys.argv[1]).open('rb') as f:raw=f.read(base.MAX_BYTES+1)
        base.req(len(raw)<=base.MAX_BYTES,'input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=base.unique)),indent=2));return 0
    except (ValueError,TypeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2


if __name__=='__main__':sys.exit(main())
