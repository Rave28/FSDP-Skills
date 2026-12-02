"""Exact single-commodity flow and finite common augmentation design."""
from collections import deque
from itertools import combinations
from math import comb
from fractions import Fraction as F
from exact_io import cli, keys, arr, integer, q, obj

def maxflow(n, edges, capacities, s, t):
    # Edge-indexed residual arcs handle parallel/antiparallel original edges.
    adj=[[] for _ in range(n)]; residual=[]
    for i,(u,v) in enumerate(edges):
        j=2*i; residual.extend((capacities[i],F(0))); adj[u].append((v,j)); adj[v].append((u,j+1))
    value=F(0)
    while True:
        pred={s:None};todo=deque([s])
        while todo and t not in pred:
            u=todo.popleft()
            for v,j in adj[u]:
                if residual[j]>0 and v not in pred: pred[v]=(u,j);todo.append(v)
        if t not in pred:break
        path=[];v=t
        while v!=s:
            u,j=pred[v];path.append(j);v=u
        step=min(residual[j] for j in path);value+=step
        for j in path:residual[j]-=step;residual[j^1]+=step
    flow=[residual[2*i+1] for i in range(len(edges))]; cut=sorted(pred)
    cset=set(cut);cut_edges=[i for i,(u,v) in enumerate(edges) if u in cset and v not in cset]
    net=[F(0)]*n
    for i,(u,v) in enumerate(edges):
        if not 0<=flow[i]<=capacities[i]:raise ArithmeticError('flow capacity violation')
        net[u]+=flow[i];net[v]-=flow[i]
    if net[s]!=value or net[t]!=-value or any(net[u] for u in range(n) if u not in (s,t)) or sum(capacities[i] for i in cut_edges)!=value:raise ArithmeticError('primal/dual mismatch')
    return {'flow_value':value,'flow':flow,'cut_source_side':cut,'cut_edges':cut_edges,'cut_capacity':value}

def solve(d):
    keys(d,['nodes','source','sink','edges','scenarios','upgrades','max_upgrades','target'])
    n=integer(d['nodes'],2,20); s=integer(d['source'],0,n-1); t=integer(d['sink'],0,n-1)
    if s==t:raise ValueError('distinct terminals required')
    ed=arr(d['edges']);
    if not 1<=len(ed)<=64:raise ValueError('1..64 edges')
    edges=[];caps=[];names={}
    for e in ed:
        keys(e,['id','u','v','capacity']);i=e['id'];u=integer(e['u'],0,n-1);v=integer(e['v'],0,n-1);c=q(e['capacity'])
        if type(i) is not str or not i or i in names or u==v or c<0:raise ValueError('invalid edge')
        names[i]=len(edges);edges.append((u,v));caps.append(c)
    sc=obj(d['scenarios']);up=obj(d['upgrades']);
    if not 1<=len(sc)<=32 or len(up)>12 or any(not k for k in list(sc)+list(up)):raise ValueError('scenario/upgrade limit')
    failures={}
    for k,v in sc.items():
        v=arr(v)
        if any(i not in names for i in v) or len(set(v))!=len(v):raise ValueError('invalid failed edge list')
        failures[k]={names[i] for i in v}
    increments={}
    for k,v in up.items():
        v=obj(v)
        if not v or any(i not in names for i in v):raise ValueError('invalid upgrade edges')
        increments[k]={names[i]:q(c) for i,c in v.items()}
        if any(c<=0 for c in increments[k].values()):raise ValueError('positive increments required')
    budget=integer(d['max_upgrades'],0,len(up));target=q(d['target'])
    if target<0:raise ValueError('nonnegative target required')
    required=len(sc)*sum(comb(len(up),i) for i in range(budget+1))
    if required>10000:return {'status':'SEARCH_LIMIT','required_flow_solves':required,'limit':10000}
    count=0; best=None; min_hit=None; nominal=None
    for k in range(budget+1):
        for sel in combinations(sorted(up),k):
            count+=1;c=caps.copy()
            for a in sel:
                for i,v in increments[a].items():c[i]+=v
            res={}
            for a,failed in sorted(failures.items()):
                cs=[F(0) if i in failed else v for i,v in enumerate(c)];res[a]=maxflow(n,edges,cs,s,t)
            worst=min(r['flow_value'] for r in res.values());rec={'upgrades':list(sel),'worst_flow':worst,'scenarios':res}
            if k==0:nominal=rec
            if best is None or worst>best['worst_flow']:best=rec
            if worst>=target and min_hit is None:min_hit=rec
    return {'status':'TARGET_ATTAINABLE' if min_hit else 'TARGET_INFEASIBLE_WITHIN_MENU','baseline':nominal,'best':best,'minimum_count_target_witness':min_hit,'target':target,'subsets_examined':count,'edge_order':list(names),'scope':'common pre-failure augmentation; scenario-observed rerouting; finite supplied scenarios; static single commodity'}

if __name__=='__main__':cli(solve)
