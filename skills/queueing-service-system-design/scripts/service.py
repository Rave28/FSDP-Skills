#!/usr/bin/env python3
"""Exact M/M/c[/K] stationary design and finite FCFS replay."""
from fractions import Fraction as F
from heapq import heapify, heappop, heappush
from practical_exact import *

def model(lam, mu, c, K):
    require(lam>=0 and mu>0, 'arrival must be nonnegative, service positive')
    integer(c,1,64)
    if K is not None: integer(K,c,512)
    r=lam/(c*mu)
    if K is None and r>=1: return {'status':'NO_STATIONARY_DISTRIBUTION','servers':c,'traffic_intensity':r,'capacity':None}
    weights=[F(1)]
    for n in range(1,c+1 if K is None else K+1): weights.append(weights[-1]*lam/(min(n,c)*mu))
    if K is None:
        z=sum(weights[:-1])+weights[-1]/(1-r)
        p=[v/z for v in weights]; pw=p[-1]/(1-r)
        Lq=pw*r/(1-r); block=F(0); through=lam; L=Lq+lam/mu
        waited=pw if lam else None
        tail={'coefficient':pw,'decay_rate':c*mu-lam,'formula':'P(Wq > t) = coefficient * exp(-decay_rate*t), t >= 0, stationary offered arrivals (FCFS)'} if lam else None
        occup={'prefix_probabilities_0_to_c':p,'geometric_tail_ratio':r,'mass_n_ge_c':pw}
    else:
        z=sum(weights);p=[v/z for v in weights];block=p[-1];through=lam*(1-block)
        L=sum(n*v for n,v in enumerate(p));Lq=sum(max(n-c,0)*v for n,v in enumerate(p))
        waited=sum(p[c:K])/(1-block) if lam else None;tail=None
        occup={'probabilities_0_to_K':p}
    busy=L-Lq
    assert through==mu*busy
    return {'status':'STATIONARY','servers':c,'capacity':K,'traffic_intensity':r,'blocking_probability_offered':block if lam else None,
            'admitted_rate':through,'mean_number_system':L,'mean_number_waiting':Lq,'mean_busy_servers':busy,
            'mean_wait_admitted':Lq/through if through else None,'mean_sojourn_admitted':L/through if through else None,
            'probability_wait_admitted':waited,'wait_survival':tail,'occupancy':occup,
            'scope':'stationary Poisson arrivals, independent exponential service per server, identical FCFS servers, no abandonment, rejected arrivals lost; rate units consistent'}

def solve(d):
    require(type(d) is dict,'expected object');mode=d.get('mode')
    if mode=='stationary':
        keys(d,('mode','arrival_rate','service_rate','servers'),('capacity',));return model(q(d['arrival_rate']),q(d['service_rate']),d['servers'],d.get('capacity'))
    if mode=='mg1':
        keys(d,('mode','arrival_rate','service_distribution'));lam=q(d['arrival_rate']);require(lam>=0,'negative arrival rate');law=[]
        for b in rows(d['service_distribution'],1,100):
            keys(b,('duration','probability'));t,p=q(b['duration']),q(b['probability']);require(t>0 and p>0,'positive durations and probabilities required');law.append((t,p))
        require(sum(p for _,p in law)==1,'probabilities must sum exactly to one');mean=sum(t*p for t,p in law);second=sum(t*t*p for t,p in law);rho=lam*mean
        out={'traffic_intensity':rho,'mean_service':mean,'second_service_moment':second,'scope':'stationary M/G/1 FCFS; independent Poisson arrivals and iid service durations; exact mean only, no percentile guarantee'}
        if rho>=1:return dict(out,status='NO_STATIONARY_DISTRIBUTION')
        wait=lam*second/(2*(1-rho));return dict(out,status='STATIONARY',mean_wait_admitted=wait if lam else None,mean_sojourn_admitted=wait+mean if lam else None,mean_number_waiting=lam*wait,mean_number_system=lam*(wait+mean),admitted_rate=lam)
    if mode=='design':
        keys(d,('mode','arrival_rate','service_rate','candidates','limits'),('capacity',))
        lam,mu=q(d['arrival_rate']),q(d['service_rate']);require(lam>0,'design requires positive arrival rate')
        cs=rows(d['candidates'],1,64);require(all(type(c) is int for c in cs) and len(cs)==len(set(cs)), 'distinct integer server counts required');K=d.get('capacity');limits=d['limits'];keys(limits,(),('max_block','max_wait','min_admitted_rate','max_wait_probability'));require(limits,'provide at least one limit')
        mapping={'max_block':'blocking_probability_offered','max_wait':'mean_wait_admitted','min_admitted_rate':'admitted_rate','max_wait_probability':'probability_wait_admitted'}
        lim={k:q(v) for k,v in limits.items()};require(all(v>=0 for v in lim.values()),'negative limit');require(all(lim[k]<=1 for k in ('max_block','max_wait_probability') if k in lim),'probability limit > 1')
        out=[]
        for c in sorted(cs):
            m=model(lam,mu,c,K);fail=[]
            if m['status']!='STATIONARY': fail=['stationarity']
            else:
                for k,v in lim.items():
                    a=m[mapping[k]]
                    if a is None or (a<v if k=='min_admitted_rate' else a>v): fail.append(k)
            out.append({'servers':c,'feasible':not fail,'failed':fail,'metrics':m})
        good=[a['servers'] for a in out if a['feasible']]
        return {'status':'MINIMUM_OFFERED_FOUND' if good else 'NO_OFFERED_DESIGN','minimum_servers':min(good) if good else None,'candidates':out,'scope':'minimum only over supplied counts, exact stationary model constraints'}
    if mode=='replay':
        keys(d,('mode','servers','jobs'));c=integer(d['servers'],1,64);jobs=[];seen=set()
        for i,j in enumerate(rows(d['jobs'],1,5000)):
            keys(j,('id','arrival','service'));n=name(j['id']);require(n not in seen,'duplicate job');seen.add(n);a,b=q(j['arrival']),q(j['service']);require(a>=0 and b>0,'invalid time');jobs.append((a,i,n,b))
        heap=[(F(0),i) for i in range(c)];heapify(heap);out=[]
        for a,i,n,b in sorted(jobs):
            t,k=heappop(heap);start=max(a,t);finish=start+b;heappush(heap,(finish,k));out.append({'id':n,'arrival':a,'start':start,'finish':finish,'server':k,'waiting':start-a,'sojourn':finish-a})
        return {'status':'REPLAYED','jobs':out,'mean_wait':sum(j['waiting'] for j in out)/len(out),'max_wait':max(j['waiting'] for j in out),'last_completion':max(j['finish'] for j in out),'scope':'finite deterministic work-conserving FCFS; initially idle servers, ties by supplied job order then server index; all complete, not stationary evidence'}
    raise InputError('unknown mode')

if __name__=='__main__': cli(solve)
