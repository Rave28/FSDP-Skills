#!/usr/bin/env python3
"""Exact helper for declared finite max-plus event networks and OCEL projection audits."""
import argparse, json
from collections import defaultdict, deque, Counter
from fractions import Fraction as F

def rat(v):
    if isinstance(v, bool) or not isinstance(v, (str, int)):
        raise ValueError('use integer or exact rational string')
    try: return F(v)
    except (ValueError, ZeroDivisionError) as e: raise ValueError('invalid rational') from e

def fmt(v): return str(v)

def ident(v):
    if not isinstance(v,str) or not v.strip(): raise ValueError('nonempty string ID required')
    return v

def gate(data):
    s,d=rat(data['start']),rat(data['advance'])
    if d<0: raise ValueError('advance must be nonnegative')
    v=data['unchanged_max_interval']
    if v is None: lo=hi=d
    else:
        a,b=map(rat,v)
        if a>b or b>s: raise ValueError('invalid envelope or incompatible start')
        lo,hi=min(d,s-b),min(d,s-a)
    return {'gain_interval':[fmt(lo),fmt(hi)],'scope':'fixed gates; uniform feasible advance; true shared timebase; no order changes'}

def paths_and_order(data):
    src,tgt=ident(data['source']),ident(data['target'])
    if src==tgt: raise ValueError('distinct source and target required')
    edges={};adj=defaultdict(list);inc=Counter();nodes={src,tgt}
    for e in data['edges']:
        k,u,v=map(ident,(e['id'],e['from'],e['to']))
        if k in edges or u==v: raise ValueError('duplicate edge or self loop')
        edges[k]=(u,v);adj[u].append((v,k));inc[v]+=1;nodes.update((u,v))
    if len(nodes)>256 or len(edges)>1024: raise ValueError('graph limit')
    Q=deque(sorted(n for n in nodes if inc[n]==0));order=[]
    while Q:
        u=Q.popleft();order.append(u)
        for v,k in adj[u]:
            inc[v]-=1
            if inc[v]==0: Q.append(v)
    if len(order)!=len(nodes): raise ValueError('graph is cyclic')
    anchored={src}
    for u in order:
        if u in anchored: anchored.update(v for v,k in adj[u])
    if anchored!=nodes: raise ValueError('all declared nodes must be anchored to the source')
    paths=[]
    # Only traverse edges which can reach the target; cap expanded paths.
    reachable={tgt}
    for u in reversed(order):
        if any(v in reachable for v,k in adj[u]): reachable.add(u)
    def visit(u,p):
        if u==tgt:
            paths.append(tuple(p))
            if len(paths)>10000: raise ValueError('path enumeration limit exceeded')
            return
        for v,k in adj[u]:
            if v in reachable: visit(v,p+[k])
    visit(src,[])
    if not paths: raise ValueError('no source-to-target path')
    return src,tgt,edges,adj,order,paths

def replay(src,adj,order,w):
    t={src:F(0)}
    for u in order:
        if u not in t: continue
        for v,k in adj[u]:
            nv=t[u]+w[k]
            if v not in t or nv>t[v]: t[v]=nv
    return t

def fixed_network(data):
    src,tgt,edges,adj,order,paths=paths_and_order(data)
    if not data['worlds']: raise ValueError('empty declared world set')
    if len(data['worlds'])>1000: raise ValueError('world limit')
    obs={}
    for k,iv in data.get('observations',{}).items():
        if k not in order: raise ValueError('unknown observed node')
        lo,hi=map(rat,iv)
        if lo>hi: raise ValueError('invalid observation interval')
        obs[k]=(lo,hi)
    cuts={k:rat(v) for k,v in data.get('reductions',{}).items()}
    if not set(cuts)<=set(edges) or any(v<0 for v in cuts.values()): raise ValueError('invalid reduction')
    requirement=rat(data.get('required_gain',0))
    if requirement<0: raise ValueError('negative required gain')
    ds=[sum((cuts.get(k,F(0)) for k in p),F(0)) for p in paths]
    mins=[None]*len(paths);world_results=[];excluded=[];seen=set()
    for world in data['worlds']:
        wid=ident(world['id'])
        if wid in seen: raise ValueError('duplicate world ID')
        seen.add(wid)
        w={k:rat(v) for k,v in world['weights'].items()}
        if set(w)!=set(edges) or any(v<0 for v in w.values()): raise ValueError('weights do not match edges or negative')
        t=replay(src,adj,order,w)
        if any(k not in t or not lo<=t[k]<=hi for k,(lo,hi) in obs.items()):
            excluded.append(wid);continue
        if any(cuts.get(k,0)>v for k,v in w.items()): raise ValueError('infeasible reduction in a compatible world')
        p_lengths=[sum((w[k] for k in p),F(0)) for p in paths]
        base=t[tgt];counter=replay(src,adj,order,{k:v-cuts.get(k,0) for k,v in w.items()})[tgt]
        gain=base-counter
        if max(p_lengths)!=base or min(base-L+d for L,d in zip(p_lengths,ds))!=gain: raise AssertionError('path/replay disagreement')
        for i,L in enumerate(p_lengths):
            slack=base-L
            if mins[i] is None or slack<mins[i][0]: mins[i]=(slack,wid)
        world_results.append({'id':wid,'baseline':fmt(base),'counterfactual':fmt(counter),'gain':fmt(gain)})
    if not world_results: return {'status':'INCONSISTENT_DECLARED_WORLDS','excluded':excluded,'gain_interval':None}
    gains=[rat(w['gain']) for w in world_results];lower=min(s[0]+d for s,d in zip(mins,ds))
    if lower!=min(gains): raise AssertionError('robust formula mismatch')
    return {'status':'EXACT_OVER_ADMITTED_FINITE_WORLDS','gain_interval':[fmt(lower),fmt(max(gains))],
            'guarantee':lower>=requirement,'required_gain':fmt(requirement),'excluded':excluded,'worlds':world_results,
            'paths':[{'edges':list(p),'min_slack':fmt(s[0]),'witness_world':s[1],
                      'reduction':fmt(d),'required_path_reduction':fmt(max(F(0),requirement-s[0]))} for p,s,d in zip(paths,mins,ds)],
            'scope':'complete only relative to supplied worlds; fixed acyclic graph, source time zero, earliest starts, nonnegative feasible edge reductions'}

def projection(data):
    kind=ident(data['object_type']); log=data['log']; objects={}
    for o in log['objects']:
        i,t=ident(o['id']),ident(o['type'])
        if i in objects: raise ValueError('duplicate object ID')
        objects[i]=t
    counts=Counter();ids=set();rows=0;covered=0;multi=0
    for e in log['events']:
        i=ident(e['id']);typ=ident(e['type'])
        if i in ids: raise ValueError('duplicate event ID')
        ids.add(i);related=set()
        for r in e['relationships']:
            oid=ident(r['objectId'])
            if oid not in objects: raise ValueError('dangling event/object link')
            if objects[oid]==kind: related.add(oid)
        n=len(related);rows+=n;covered+=n>0;multi+=n>1
        counts[typ]+=n
    return {'object_type':kind,'unique_events':len(ids),'covered_unique_events':covered,
            'events_with_multiple_selected_objects':multi,'projection_rows':rows,'duplicated_rows':rows-covered,
            'events_omitted':len(ids)-covered,'projection_rows_by_activity':dict(sorted(counts.items())),
            'scope':'counts event-ID/object-ID pairs, not resources, activity instances or time; no OCEL schema certification'}

def run(data):
    modes={'gate':gate,'network':fixed_network,'projection':projection}
    if data.get('mode') not in modes: raise ValueError('unknown mode')
    return modes[data['mode']](data)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');a=p.parse_args()
    try:
        with open(a.input,encoding='utf-8') as f: d=json.load(f)
        print(json.dumps(run(d),indent=2))
    except (ValueError,KeyError,TypeError,OverflowError) as e:
        p.exit(2,f'INVALID_OR_UNSUPPORTED: {e}\n')
