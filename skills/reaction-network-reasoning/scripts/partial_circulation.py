"""Exact target certificates for disjoint-group partial stationary slope readouts.
Not a noisy kinetic fit. Witnesses are signed perturbations, not measured worlds.
"""
from collections import deque
from fractions import Fraction as F
import json
import re
import sys


def number(v):
    if isinstance(v, F): return v
    if type(v) not in (int,str) or len(str(v))>80 or not re.fullmatch(r'-?\d+(?:/\d+|\.\d+)?',str(v)):
        raise ValueError('expected bounded rational')
    try: return F(v)
    except ZeroDivisionError as exc: raise ValueError('zero denominator') from exc


def integer(v,lo,hi):
    if type(v)!=int or not lo<=v<=hi: raise ValueError('integer outside allowed range')
    return v


def pairs(items, amax, bmax):
    out=[]
    for p in items:
        if len(p)!=2: raise ValueError('expected pairs')
        out.append((integer(p[0],0,amax),integer(p[1],0,bmax)))
    return out


def evaluate(w, y):
    if len(w)!=len(y): raise ValueError('length mismatch')
    return sum((number(a)*number(b) for a,b in zip(w,y)),F(0))


def analyze(n,edges,colors,readouts,target):
    integer(n,1,256)
    if len(edges)>2048 or len(readouts)>4096: raise ValueError('size limit')
    es=[tuple(sorted(e)) for e in pairs(edges,n-1,n-1)]
    if any(i==j for i,j in es) or len(set(es))!=len(es): raise ValueError('duplicate or self edge')
    if len(colors)!=n or len(target)!=len(es): raise ValueError('dimension mismatch')
    colors=[integer(c,0,n-1) for c in colors]
    rd=pairs(readouts,n-1,n-1)
    if len(set(rd))!=len(rd) or any(a not in colors for a,j in rd): raise ValueError('duplicate or unknown color channel')
    # Edges of split graph, including diagonal terms; all oriented source -> receiver.
    # A residual receiver vertex is always included, even if it has no incident edges.
    residual=list(range(n,2*n)); dest={r:2*n+k for k,r in enumerate(rd)}
    N=2*n+len(rd)
    arcs=[(i,i,F(0)) for i in range(n)]
    for (i,j),c in zip(es,target):
        c=number(c); arcs.extend([(i,j,c),(j,i,-c)])
    graph=[[] for _ in range(N)]; heads=[]
    for k,(i,j,c) in enumerate(arcs):
        v=dest.get((colors[i],j),residual[j]); heads.append(v)
        graph[i].append((v,k,1)); graph[v].append((i,k,-1))
    potential=[None]*N; comp=[None]*N; tree=[[] for _ in range(N)]; nc=0
    for root in range(N):
        if potential[root] is not None: continue
        potential[root]=F(0); comp[root]=nc; todo=deque([root]); nc+=1
        while todo:
            u=todo.popleft()
            for v,k,s in graph[u]:
                if potential[v] is None:
                    potential[v]=potential[u]+s*arcs[k][2]; comp[v]=comp[u]
                    tree[u].append((v,k,s)); tree[v].append((u,k,-s)); todo.append(v)
    out={'status':'STRUCTURAL_RESULT','identified':True,'components':nc,
         'flux_hidden_dimension':len(arcs)-N+nc,'readouts':[list(r) for r in rd]}
    for k,((i,j,c),v) in enumerate(zip(arcs,heads)):
        discrepancy=c-(potential[v]-potential[i])
        if not discrepancy: continue
        # Close the nonconservative edge using the unique forest path v -> i.
        todo=deque([v]); parent={v:None}
        while todo and i not in parent:
            u=todo.popleft()
            for w,k0,s in tree[u]:
                if w not in parent: parent[w]=(u,k0,s); todo.append(w)
        cycle={k:1}; node=i
        while node!=v:
            u,k0,s=parent[node]; cycle[k0]=s; node=u
        out.update(identified=False,target_change=str(discrepancy),
                   cycle_witness=[[arcs[k0][0],arcs[k0][1],s] for k0,s in cycle.items()])
        return out
    out.update(decoder=[str(potential[dest[a,j]]-potential[residual[j]]) for a,j in rd],
               gauge_components=[[comp[dest[a,j]],comp[residual[j]]] for a,j in rd])
    return out


def gauge_decoder(result, shifts):
    if not result['identified'] or len(shifts)!=result['components']: raise ValueError('invalid gauge')
    return [str(number(w)+number(shifts[a])-number(shifts[b])) for w,(a,b) in zip(result['decoder'],result['gauge_components'])]


def access_ceiling(n,edges,labelable,receivers,target):
    integer(n,1,256)
    L=list(labelable); O=list(receivers)
    for i in L+O: integer(i,0,n-1)
    if len(set(L))!=len(L) or len(set(O))!=len(O): raise ValueError('duplicate access')
    # Every inaccessible source shares one background color. Singleton probes span
    # all allowed graded preparations on labelable sources at these receivers.
    ids={i:k for k,i in enumerate(sorted(L))}
    colors=[ids.get(i,len(L)) for i in range(n)]
    result=analyze(n,edges,colors,[(a,j) for a in range(len(L)) for j in sorted(O)],target)
    result.update(colors=colors,labelable=sorted(L),receivers=sorted(O))
    return result


def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key')
        d[k]=v
    return d


def run(data):
    mode=data.get('mode')
    keys={'mode','n','edges','target'}
    if mode=='analyze' and set(data)==keys|{'colors','readouts'}:
        return analyze(data['n'],data['edges'],data['colors'],data['readouts'],data['target'])
    if mode=='access' and set(data)==keys|{'labelable','receivers'}:
        return access_ceiling(data['n'],data['edges'],data['labelable'],data['receivers'],data['target'])
    raise ValueError('unexpected mode or fields')


if __name__=='__main__':
    try:
        if len(sys.argv)!=2: raise ValueError('usage: partial_circulation.py input.json')
        with open(sys.argv[1],encoding='utf-8') as f: raw=f.read(262145)
        if len(raw)>262144: raise ValueError('input too large')
        d=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(d,dict): raise ValueError('expected object')
        print(json.dumps(run(d),indent=2))
    except (ValueError,TypeError,OSError,KeyError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','detail':str(e)}));sys.exit(2)
