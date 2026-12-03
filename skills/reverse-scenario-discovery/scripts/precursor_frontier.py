#!/usr/bin/env python3
"""Exact backward viability and equal-observation pair frontier, finite layered worlds."""
import json,sys
MAX_WORK=200000
class ResourceLimit(Exception):pass

def fields(d,names):
    if type(d) is not dict or set(d)!=set(names):raise ValueError('unexpected/missing fields')
    return d

def label(x):
    if type(x) is not str or not 1<=len(x)<=100:raise ValueError('invalid label')
    return x

def lst(x):
    if type(x) is not list:raise ValueError('list required')
    return x

def solve(d):
    fields(d,['worlds','deadline']);ws=d['worlds'];deadline=d['deadline']
    if type(ws) is not dict or not 1<=len(ws)<=12:raise ValueError('world count')
    worlds={};H=None;work=0
    def tick(n=1):
        nonlocal work
        work+=n
        if work>MAX_WORK:raise ResourceLimit('pair expansion budget exceeded')
    for w,m in sorted(ws.items()):
        label(w);fields(m,['initial','layers','edges','event_states']);layers=lst(m['layers']);h=len(layers)-1
        if H is None:H=h
        if not 0<=h<=12 or h!=H or len(lst(m['edges']))!=h or len(lst(m['event_states']))!=h+1:raise ValueError('incompatible horizon')
        for layer in layers:
            if type(layer) is not dict or not 1<=len(layer)<=24:raise ValueError('invalid layer')
            for s,o in layer.items():label(s);label(o)
        def subset(xs,layer):
            a=lst(xs);z=set(map(label,a))
            if len(z)!=len(a) or not z<=layer.keys():raise ValueError('invalid state subset')
            return z
        initial=subset(m['initial'],layers[0]);events=[subset(a,l) for a,l in zip(m['event_states'],layers)];edges=[]
        for t,raw in enumerate(m['edges']):
            adj={s:[] for s in layers[t]}
            for pair in lst(raw):
                if type(pair) is not list or len(pair)!=2:raise ValueError('invalid edge')
                a,b=map(label,pair)
                if a not in adj or b not in layers[t+1] or b in adj[a]:raise ValueError('invalid/duplicate edge')
                adj[a].append(b)
            for a in adj:adj[a].sort()
            edges.append(adj)
        # viable[t][(s,hit,outcome)] = one exact suffix, including s.
        viable=[{} for _ in layers]
        for s in sorted(layers[H]):
            for hit in [False,True]:
                if s in events[H] and not hit:continue
                viable[H][s,hit,hit]=[s]
        for t in range(H-1,-1,-1):
            for s in sorted(layers[t]):
                for hit in [False,True]:
                    if s in events[t] and not hit:continue
                    for b in edges[t][s]:
                        h2=hit or b in events[t+1]
                        for outcome in [False,True]:
                            suffix=viable[t+1].get((b,h2,outcome))
                            if suffix is not None:viable[t].setdefault((s,hit,outcome),[s]+suffix)
        worlds[w]=(layers,edges,events,initial,viable)
    if type(deadline) is not int or not 0<=deadline<=H:raise ValueError('invalid deadline')
    def obs(t,key):return worlds[key[0]][0][t][key[1]]
    def suffix(t,key,outcome):return worlds[key[0]][4][t].get((key[1],key[2],outcome))
    def start(outcome):
        return [(w,s,s in m[2][0]) for w,m in worlds.items() for s in sorted(m[3]) if suffix(0,(w,s,s in m[2][0]),outcome) is not None]
    def successors(t,key,outcome):
        w,s,hit=key;_,ed,ev,_,_=worlds[w]
        for b in ed[t][s]:
            k=(w,b,hit or b in ev[t+1])
            if suffix(t+1,k,outcome) is not None:yield k
    def witness(t,key,path,outcome):
        states=list(path[:-1])+suffix(t,key,outcome);w=key[0]
        return {'world':w,'states':states,'observations':[worlds[w][0][j][s] for j,s in enumerate(states)],'event_hit':outcome}
    yes,no=start(True),start(False)
    if not yes or not no:
        return {'status':'NO_COMPLETE_HISTORY' if not yes and not no else 'EVENT_IMPOSSIBLE' if not yes else 'EVENT_INEVITABLE','event_witness':witness(0,yes[0],[yes[0][1]],True) if yes else None,'non_event_witness':witness(0,no[0],[no[0][1]],False) if no else None,'earliest_separation':None,'separated_by_deadline':None,'frontier':[]}
    try:
        pairs={}
        for a in yes:
            for b in no:
                tick()
                if obs(0,a)==obs(0,b):pairs[a,b]=([a[1]],[b[1]])
        frontier=[];earliest=None
        for t in range(H+1):
            collision=None
            if pairs:
                (a,b),(pa,pb)=next(iter(pairs.items()));collision={'event':witness(t,a,pa,True),'non_event':witness(t,b,pb,False)}
            elif earliest is None:earliest=t
            frontier.append({'time':t,'compatible_augmented_pairs':len(pairs),'collision':collision})
            if t==H:break
            nxt={}
            for (a,b),(pa,pb) in pairs.items():
                for c in successors(t,a,True):
                    for e in successors(t,b,False):
                        tick()
                        if obs(t+1,c)==obs(t+1,e):nxt.setdefault((c,e),(pa+[c[1]],pb+[e[1]]))
            pairs=nxt
        return {'status':'EXACT_FRONTIER','earliest_separation':earliest,'separated_by_deadline':earliest is not None and earliest<=deadline,'frontier':frontier,'pair_expansions':work,'scope':'complete paths in declared persistent-world graph; no probability, historical attribution, or intervention permission'}
    except ResourceLimit as e:return {'status':'UNRESOLVED_RESOURCE_LIMIT','reason':str(e),'earliest_separation':None,'separated_by_deadline':None,'frontier':[]}

def unique(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError('duplicate key')
    return d
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('usage: precursor_frontier.py input.json')
        with open(sys.argv[1],'rb') as f:raw=f.read(1000001)
        if len(raw)>1000000:raise ValueError('input size limit')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
