#!/usr/bin/env python3
"""Finite state-changing teaching policies with explicit fresh transfer obligations."""
from functools import lru_cache
from practical_exact import *
class SearchLimit(Exception):pass

def solve(d):
    keys(d,('states','initial','target_states','actions','horizon'),('initial_exposed','max_states'))
    states=set(unique_names(d['states'],1,16));initial=frozenset(unique_names(d['initial'],1,16));target=frozenset(unique_names(d['target_states'],1,16));require(initial<=states and target<=states,'unknown state');H=integer(d['horizon'],0,8);limit=integer(d.get('max_states',20000),1,100000)
    raw=rows(d['actions'],1,16);actions={};families=set()
    for a in raw:
        keys(a,('id','kind','outcomes'),('family','qualifying_responses','exposes'));i=name(a['id']);require(i not in actions,'duplicate action');kind=a['kind'];require(kind in ('lesson','wait','probe'),'invalid action kind')
        if kind=='probe':
            f=name(a.get('family'));families.add(f);qual=set(unique_names(a.get('qualifying_responses',[]),0,16))
        else:
            require('family' not in a and 'qualifying_responses' not in a,'only probes have family and qualifying responses');f=None;qual=set()
        exposed=set(unique_names(a.get('exposes',[]),0,16));o=a['outcomes'];require(type(o) is dict and 1<=len(o)<=len(states) and set(o)<=states,'invalid outcome domains');trans={}
        for s,vs in o.items():
            arr=[]
            for v in rows(vs,1,32):
                keys(v,('response','next'));r,z=name(v['response']),name(v['next']);require(z in states,'unknown successor')
                if kind=='probe':require(z==s,'probe must not teach or change state; use lesson for a state-changing activity')
                arr.append((r,z))
            require(len(arr)==len(set(arr)),'duplicate outcome');trans[s]=tuple(arr)
        require(qual<={r for v in trans.values() for r,z in v},'qualifying response absent');actions[i]=(kind,f,qual,frozenset(exposed),trans)
    require(all(a[3]<=families for a in actions.values()),'exposes unknown family');used=frozenset(unique_names(d.get('initial_exposed',[]),0,16));require(used<=families,'unknown exposed family');evaluations=0
    def branches(b,u,a):
        kind,f,qual,exp,trans=actions[a]
        if (f is not None and f in u) or not b<=trans.keys():return None
        nxt_u=u|exp|({f} if f is not None else set());out={}
        for s in b:
            for r,z in trans[s]:out.setdefault(r,set()).add(z)
        return [(r,frozenset(z),frozenset(nxt_u),kind=='probe' and r in qual and frozenset(z)<=target) for r,z in sorted(out.items())]
    @lru_cache(None)
    def dp(b,u,h):
        nonlocal evaluations
        if h==0:return None
        evaluations+=1
        if evaluations>limit:raise SearchLimit
        best=None
        for a in sorted(actions):
            br=branches(b,u,a)
            if br is None:continue
            worst=0;ok=True
            for r,z,w,success in br:
                if success:continue
                v=dp(z,w,h-1)
                if v is None:ok=False;break
                worst=max(worst,v[0])
            if ok and (best is None or 1+worst<best[0]):
                best=(1+worst,a)
                if best[0]==1:break
        return best
    scope='conditional finite response/transition model; guaranteed fresh qualifying probe and target-compatible states, not measured learning, retention or diagnosis'
    try: opt=dp(initial,used,H)
    except SearchLimit:return {'status':'SEARCH_LIMIT','states_evaluated':evaluations-1,'scope':scope}
    if opt is None:return {'status':'NO_POLICY_WITHIN_HORIZON','horizon':H,'states_evaluated':evaluations,'scope':scope}
    ids={};nodes=[]
    def compile(b,u,h):
        key=(b,u,h)
        if key in ids:return ids[key]
        ix=len(nodes);ids[key]=ix;val,a=dp(b,u,h);node={'id':ix,'compatible_states':sorted(b),'unavailable_families':sorted(u),'remaining_budget':h,'action':a,'worst_remaining_actions':val,'branches':[]};nodes.append(node)
        for r,z,w,success in branches(b,u,a):
            branch={'response':r,'compatible_next_states':sorted(z),'unavailable_families_after':sorted(w)}
            if success:branch['terminal']='QUALIFIED_TRANSFER_IN_MODEL'
            else:branch['next_node']=compile(z,w,h-1)
            node['branches'].append(branch)
        return ix
    root=compile(initial,used,H)
    return {'status':'MINIMUM_WORST_CASE_POLICY','worst_case_actions':opt[0],'root':root,'policy_nodes':nodes,'states_evaluated':evaluations,'scope':scope}

if __name__=='__main__':cli(solve)
