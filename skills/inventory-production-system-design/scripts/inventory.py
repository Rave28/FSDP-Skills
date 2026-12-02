#!/usr/bin/env python3
"""Exact small finite-horizon lost-sales inventory/production DP."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from practical_exact import *

class SearchLimit(Exception): pass

def prepare(d):
    keys(d,('mode','items','initial','lead_time','periods'),('max_evaluations',))
    require(d['mode']=='plan','unknown mode');items=rows(d['items'],1,3);names=[];caps=[];order=[];hold=[];lost=[];terminal=[]
    for it in items:
        keys(it,('id','capacity','order_cost','holding_cost','shortage_cost','terminal_cost'));names.append(name(it['id']));caps.append(integer(it['capacity'],0,20));order.append(q(it['order_cost']));hold.append(q(it['holding_cost']));lost.append(q(it['shortage_cost']));terminal.append(q(it['terminal_cost']))
    n=len(items);require(len(set(names))==n,'duplicate items');require(all(v>=0 for v in order+hold+lost),'negative running cost')
    def vec(x,maxima):
        require(type(x) is list and len(x)==n,'wrong vector length');return tuple(integer(a,0,b) for a,b in zip(x,maxima))
    start=vec(d['initial'],caps);lead=integer(d['lead_time'],0,1);periods=[]
    for p in rows(d['periods'],1,8):
        keys(p,('shared_capacity','demand'));C=integer(p['shared_capacity'],0,20);ds=[]
        for s in rows(p['demand'],1,40):
            keys(s,('probability','quantity'),('supply',));v=q(s['probability']);require(v>0,'scenario probability must be positive');ds.append((v,vec(s['quantity'],[100]*n),vec(s.get('supply',caps),[100]*n)))
        require(sum(v for v,_,_ in ds)==1,'probabilities must sum exactly to one');periods.append((C,ds))
    cap=integer(d.get('max_evaluations',250000),1,1_000_000)
    return names,tuple(caps),start,lead,periods,order,hold,lost,terminal,cap

def solve(d):
    names,caps,start,lead,periods,order,hold,lost,terminal,limit=prepare(d);n=len(names);H=len(periods);count=0;policy={}
    def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))
    def transitions(t,s,a):
        C,ds=periods[t]
        out=[]
        for p,dem,supply in ds:
            receipt=tuple(min(x,y) for x,y in zip(a,supply))
            available=tuple(x+y for x,y in zip(s,receipt)) if lead==0 else s
            if any(x>c for x,c in zip(available,caps)):return None
            remaining=tuple(max(0,x-y) for x,y in zip(available,dem));short=tuple(max(0,y-x) for x,y in zip(available,dem));nxt=tuple(x+y for x,y in zip(remaining,receipt)) if lead else remaining
            if any(x>c for x,c in zip(nxt,caps)):return None
            out.append((p,dem,receipt,remaining,short,nxt,dot(hold,remaining)+dot(lost,short)))
        return out
    @lru_cache(None)
    def dp(t,s):
        nonlocal count
        if t==H: return dot(terminal,s)
        C,ds=periods[t];best=None;best_a=None
        for a in product(*(range(min(c,C)+1) for c in caps)):
            if sum(a)>C:continue
            count+=1
            if count>limit:raise SearchLimit
            tr=transitions(t,s,a)
            if tr is None:continue
            v=dot(order,a)+sum((p*(g+dp(t+1,nxt)) for p,_,_,_,_,nxt,g in tr),F(0))
            if best is None or v<best:best,best_a=v,a
        # zero order always feasible for admitted initial/capacity states
        assert best is not None
        policy[t,s]=(best,best_a);return best
    try: optimum=dp(0,start)
    except SearchLimit:return {'status':'SEARCH_LIMIT','action_evaluations':count-1,'scope':'unresolved, not infeasibility'}
    # Forward occupancy over optimal policy, independent of DP accumulation.
    distribution={start:F(1)};out=[];cost=F(0);expected_short=F(0);expected_dem=F(0);expected_order=F(0);expected_receipt=F(0)
    for t in range(H):
        new={}
        for s,prob in sorted(distribution.items()):
            v,a=policy[t,s];tr=transitions(t,s,a);cost+=prob*dot(order,a);expected_order+=prob*sum(a);branch=[]
            for p,dem,receipt,remain,short,nxt,g in tr:
                w=prob*p;cost+=w*g;expected_short+=w*sum(short);expected_dem+=w*sum(dem);expected_receipt+=w*sum(receipt);new[nxt]=new.get(nxt,F(0))+w
                branch.append({'probability':p,'demand':dem,'receipt':receipt,'end_on_hand_before_next_receipt':remain,'lost_sales':short,'next_state':nxt})
            out.append({'period':t,'state':s,'reach_probability':prob,'order':a,'optimal_remaining_value':v,'branches':branch})
        assert sum(new.values())==1;distribution=new
    cost+=sum((p*dot(terminal,s) for s,p in distribution.items()),F(0));assert cost==optimum
    return {'status':'OPTIMAL_IN_DECLARED_MODEL','items':names,'lead_time':lead,'minimum_expected_cost':optimum,'replayed_expected_cost':cost,
            'expected_lost_units':expected_short,'expected_demand_units':expected_dem,'expected_requested_units':expected_order,'expected_received_units':expected_receipt,'expected_undelivered_units':expected_order-expected_receipt,'unit_fill_ratio':1-expected_short/expected_dem if expected_dem else None,
            'reachable_policy':out,'terminal_distribution':[{'stock':s,'probability':p} for s,p in sorted(distribution.items())],
            'action_evaluations':count,'states_evaluated':dp.cache_info().currsize,'scope':'finite horizon, integer orders, one joint demand/supply law per period independent of history/actions, receipts clipped by supply caps, requested orders charged, lost sales, observed on-hand before order, shared unit capacity, no disposal; exact expected objective not a pathwise service guarantee'}

if __name__=='__main__': cli(solve)
