#!/usr/bin/env python3
"""Finite deterministic robust policies with action-dependent records and accumulated payoffs."""
from fractions import Fraction as F
from w15_io import cli,keys,arr,obj,q,serial
MAX_WORK=100000
class Limit(Exception):pass

def label(x):
    if type(x) is not str or not 1<=len(x)<=100:raise ValueError('invalid label')
    return x

def solve(d):
    keys(d,['worlds']);ws=obj(d['worlds']);worlds={};H=None
    if not 1<=len(ws)<=16:raise ValueError('world count')
    for w,m in sorted(ws.items()):
        label(w);keys(m,['initial','layers','terminal']);ls=arr(m['layers']);terminal=obj(m['terminal']);h=len(ls)
        if H is None:H=h
        if h!=H or not 1<=h<=8 or not 1<=len(terminal)<=32:raise ValueError('invalid horizon/terminal')
        terms={label(s):q(v) for s,v in terminal.items()};layers=[]
        for t,layer in enumerate(ls):
            obj(layer)
            if not 1<=len(layer)<=32:raise ValueError('state layer size')
            dst=obj(ls[t+1]) if t+1<h else terminal;nodes={}
            for s,row in layer.items():
                label(s);keys(row,['observation','actions']);obs=label(row['observation']);actions=obj(row['actions'])
                if len(actions)>32:raise ValueError('action count')
                menu={}
                for a,x in actions.items():
                    label(a);keys(x,['next','reward']);n=label(x['next'])
                    if n not in dst:raise ValueError('unknown next state')
                    menu[a]=(n,q(x['reward']))
                nodes[s]=(obs,menu)
            layers.append(nodes)
        initial=label(m['initial'])
        if initial not in layers[0]:raise ValueError('invalid initial state')
        worlds[w]=(initial,layers,terms)
    work=0
    def tick():
        nonlocal work
        work+=1
        if work>MAX_WORK:raise Limit('finite policy expansion budget exceeded')
    # A state contains all admitted worlds still sharing this actor history,
    # their physical states, AND their accumulated reward offsets.
    def search(t,recs,mode):
        tick()
        if t==H:
            p={w:offset+worlds[w][2][s] for w,s,offset in recs}
            return {'status':'FEASIBLE','value':min(p.values()),'payoffs':p,'policy':{'terminal':True,'worlds':list(p)}}
        groups={}
        for w,s,offset in recs:
            o=worlds[w][1][t][s][0] if t==0 or mode=='adaptive' else ('*' if mode=='blind' else w)
            groups.setdefault(o,[]).append((w,s,offset))
        cells=[];payoffs={}
        for o,rs in sorted(groups.items()):
            menus={w:worlds[w][1][t][s][1] for w,s,_ in rs};common=set.intersection(*(set(m) for m in menus.values()));evaluated=[];best=None
            if not common:return {'status':'INFEASIBLE','obstruction':{'time':t,'observation':o,'worlds':list(menus),'menus':{w:sorted(m) for w,m in menus.items()},'reason':'NO_COMMON_ACTION'}}
            for a in sorted(common):
                nxt=[]
                for w,s,offset in rs:
                    n,z=menus[w][a];nxt.append((w,n,offset+z))
                child=search(t+1,nxt,mode)
                if child['status']=='INFEASIBLE':evaluated.append({'action':a,'status':'INFEASIBLE','obstruction':child['obstruction']});continue
                evaluated.append({'action':a,'status':'FEASIBLE','value':child['value']})
                if best is None or child['value']>best[1]['value']:best=(a,child)
            if best is None:return {'status':'INFEASIBLE','obstruction':{'time':t,'observation':o,'worlds':list(menus),'reason':'ALL_COMMON_ACTIONS_INFEASIBLE','actions':evaluated}}
            a,child=best;payoffs.update(child['payoffs']);cells.append({'observation':o,'worlds':list(menus),'action':a,'value':child['value'],'candidate_values':evaluated,'next':child['policy']})
        return {'status':'FEASIBLE','value':min(payoffs.values()),'payoffs':payoffs,'policy':{'time':t,'cells':cells}}
    recs=[(w,m[0],F(0)) for w,m in worlds.items()];out={}
    try:
        for mode in ['adaptive','blind','perfect_after_first']:
            r=search(0,recs,mode)
            if r['status']=='FEASIBLE':r['worst_worlds']=[w for w,z in r['payoffs'].items() if z==r['value']]
            out[mode]=r
    except Limit as e:return {'status':'UNRESOLVED_RESOURCE_LIMIT','reason':str(e),'completed_comparators':serial(out)}
    b,a,p=(out[x] for x in ['blind','adaptive','perfect_after_first'])
    for lo,hi in [(b,a),(a,p)]:
        if lo['status']=='FEASIBLE' and (hi['status']!='FEASIBLE' or lo['value']>hi['value']):raise RuntimeError('information monotonicity violated')
    return serial({'status':'OPTIMAL_IN_DECLARED_CLASS' if a['status']=='FEASIBLE' else 'INFEASIBLE_IN_DECLARED_CLASS',**out,'nodes_evaluated':work,'scope':'finite deterministic persistent worlds, declared menus and additive payoffs, observation before each action; no probabilities, field feasibility or authority'})

if __name__=='__main__':cli(solve)
