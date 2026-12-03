"""Finite scheduled full-information exchange and exact common-action decoders."""
from w15_io import cli,keys,arr,obj

def labels(x,cap):
    a=arr(x)
    if not 1<=len(a)<=cap or any(type(s) is not str or not s or len(s)>100 for s in a) or len(set(a))!=len(a):raise ValueError('invalid distinct labels')
    return a

def solve(d):
    keys(d,['nodes','worlds','rounds']);nodes=labels(d['nodes'],16);N=set(nodes);ws=arr(d['worlds'])
    if not 1<=len(ws)<=64:raise ValueError('world count')
    for w in ws:
        keys(w,['id','observations','acceptable']);keys(w['observations'],nodes);labels(w['acceptable'],64)
        if any(type(v) is not str or len(v)>100 for v in w['observations'].values()):raise ValueError('observation must be string')
    ids=labels([w['id'] for w in ws],64);rounds=arr(d['rounds'])
    if len(rounds)>30:raise ValueError('round cap')
    for edges in rounds:
        if len(arr(edges))>256:raise ValueError('edge cap')
        for e in edges:
            a,b=arr(e,2)
            if a not in N or b not in N or a==b:raise ValueError('invalid edge')
    def examine(reach):
        parent=list(range(len(ws)));links=[];fibers={}
        def find(i):
            while parent[i]!=i:i=parent[i]
            return i
        for n in nodes:
            src=[s for s in nodes if s in reach[n]];groups={}
            for i,w in enumerate(ws):groups.setdefault(tuple(w['observations'][s] for s in src),[]).append(i)
            fibers[n]=(src,groups)
            for obs,group in groups.items():
                for j in group[1:]:
                    a,b=find(group[0]),find(j)
                    if a!=b:
                        parent[b]=a;links.append({'node':n,'worlds':[ids[group[0]],ids[j]],'record':list(obs)})
        comp={}
        for i in range(len(ws)):comp.setdefault(find(i),[]).append(i)
        out=[];choice={};bad=False
        for indices in comp.values():
            acceptable=set.intersection(*(set(ws[i]['acceptable']) for i in indices));bad|=not acceptable
            record={'worlds':[ids[i] for i in indices],'common_actions':sorted(acceptable)};out.append(record)
            if acceptable:
                for i in indices:choice[i]=min(acceptable)
        dec={}
        for n,(src,groups) in fibers.items():
            dec[n]={'sources':src,'records':[{'record':list(obs),'worlds':[ids[i] for i in idx],'locally_acceptable':sorted(set.intersection(*(set(ws[i]['acceptable']) for i in idx))),**({'agreed_action':choice[idx[0]]} if not bad else {})} for obs,idx in sorted(groups.items())]}
        return {'feasible':not bad,'components':out,'ambiguity_spanning_links':links,'decoders':dec}
    reach={n:{n} for n in nodes};history=[];first=None
    for t in range(len(rounds)+1):
        r=examine(reach);history.append({'round':t,**r})
        if r['feasible'] and first is None:first=t
        if t<len(rounds):
            updated={n:set(s) for n,s in reach.items()}
            for a,b in rounds[t]:updated[b].update(reach[a])
            reach=updated
    return {'status':'AGREEMENT_FEASIBLE' if first is not None else 'NO_VALID_AGREEMENT_BY_DEADLINE','first_feasible_round':first,'history':history,'scope':'finite declared worlds; reliable synchronous full-record flooding of authorized synthetic observations; fixed schedule; deterministic common acceptable action; no bandwidth or privacy guarantee'}

if __name__=='__main__':cli(solve)
