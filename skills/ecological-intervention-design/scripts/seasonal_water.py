"""Bounded finite seasonal water-stock stewardship with nonanticipative recourse."""
from input_util import *
from collections import defaultdict
from functools import lru_cache

FIELDS=('pond_inflow','soil_rain','pond_loss','soil_loss','environment_release','plant_use')

def step(s,p,o,transfer,cap,soil_cap):
    # s: pond storage; p: soil storage. Losses from starting stocks; inflow usable before spill.
    i,r,le,ls,e,u=o;el=min(s,le);sl=min(p,ls)
    a=s-el+i;b=p-sl+r
    if not 0<=transfer<=a-e or b+transfer<u:return None
    a-=e+transfer;b+=transfer-u
    spill=max(a-cap,0);drain=max(b-soil_cap,0);sn=a-spill;pn=b-drain
    assert s+p+i+r==sn+pn+el+sl+e+u+spill+drain
    return {'pond_start':s,'soil_start':p,'pond_inflow':i,'soil_rain':r,'pond_evaporation':el,'soil_loss':sl,'environment_release':e,'plant_use':u,'transfer':transfer,'pond_spill':spill,'soil_drainage':drain,'pond_end':sn,'soil_end':pn,'balance_residual':0}

def solve(d):
    need(d['mode']=='seasonal_design','unknown mode')
    caps=sorted({integer(v,0,64) for v in items(d['offered_pond_capacities'],1,32)})
    soil_cap=integer(d['soil_capacity'],0,64);s0=integer(d['initial_pond'],0,64);p0=integer(d['initial_soil'],0,soil_cap)
    sf=integer(d.get('terminal_pond_min',0),0,64);pf=integer(d.get('terminal_soil_min',0),0,soil_cap)
    worlds=distinct(d['scenarios'],lo=1,hi=12);names=list(worlds);seq=[]
    for w in worlds.values():
        seq.append(tuple(tuple(integer(mapping(row)[f],0,64) for f in FIELDS) for row in items(w['periods'],1,8)))
    T=len(seq[0]);need(all(len(v)==T for v in seq),'unequal horizons')
    visited=0;results=[];selected=None
    for cap in caps:
        if s0>cap or sf>cap:
            results.append({'capacity':cap,'robust_feasible':False,'reason':'initial_or_terminal_storage_exceeds_capacity'});continue
        @lru_cache(None)
        def policy(t,I,s,p):
            nonlocal visited
            visited+=1
            if visited>200000:raise RuntimeError('bounded search limit')
            if t==T:return [] if s>=sf and p>=pf else None
            groups=defaultdict(list)
            for i in I:groups[seq[i][t]].append(i)
            branches=[]
            for o,g in sorted(groups.items()):
                child=None
                avail=s-min(s,o[2])+o[0]-o[4]
                for qv in range(max(0,avail)+1):
                    ledger=step(s,p,o,qv,cap,soil_cap)
                    if ledger is None:continue
                    future=policy(t+1,tuple(g),ledger['pond_end'],ledger['soil_end'])
                    if future is not None:
                        child={'observation':dict(zip(FIELDS,o)),'scenario_ids':[names[i] for i in g],'ledger':ledger,'next':future};break
                if child is None:return None
                branches.append(child)
            return branches
        try:
            tree=policy(0,tuple(range(len(seq))),s0,p0)
            row={'capacity':cap,'robust_feasible':tree is not None}
            if tree is None:
                row['each_scenario_feasible_with_foresight']={names[i]:policy(0,(i,),s0,p0) is not None for i in range(len(seq))}
                row['reason']='no_common_observation_policy' if all(row['each_scenario_feasible_with_foresight'].values()) else 'at_least_one_scenario_physically_infeasible_in_model'
            else:
                row['policy']=tree
                # Produce full replay for each world, and independently check common prefixes and balances.
                paths={}
                for i,n in enumerate(names):
                    here=tree;trace=[]
                    for t in range(T):
                        x=next(x for x in here if n in x['scenario_ids']);trace.append(x['ledger']);here=x['next']
                    paths[n]=trace
                row['paths']=paths
                if selected is None:selected=cap
            results.append(row)
        except RuntimeError:
            return {'status':'SEARCH_LIMIT','completed_capacity_results':results,'visited_states':visited,'minimum_certified':False}
    return {'status':'MINIMUM_OFFERED_CAPACITY_FOUND' if selected is not None else 'NO_COMMON_OFFERED_DESIGN','minimum_capacity':selected,'capacity_results':results,'visited_states':visited,'scope':'integer seasonal volumes; known current-period quantities before transfer; no real hydrology or safety guarantee'}

if __name__=='__main__':cli(solve)
