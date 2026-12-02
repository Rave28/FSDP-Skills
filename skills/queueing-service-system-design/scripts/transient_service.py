"""Exact finite offered-demand service accounting under a common admission menu."""
from collections import deque
from fractions import Fraction as F
from practical_exact import cli, integer, keys, name, q, require, rows


def replay(arrivals, capacity, cap, deadline):
    """Empty initial state; unit-slot jobs, admission before service, no retries."""
    waiting=deque(); offered=admitted=rejected=completed=on_time=area=completed_wait=0
    H=len(arrivals); trace=[]
    for t,(a,c) in enumerate(zip(arrivals,capacity)):
        take=min(a,max(0,cap-len(waiting)));offered+=a;admitted+=take;rejected+=a-take
        waiting.extend([t]*take);n=min(c,len(waiting))
        for _ in range(n):
            start=waiting.popleft();wait=t-start;completed_wait+=wait;completed+=1;on_time+=int(wait+1<=deadline)
        area+=len(waiting)
        trace.append({'slot':t,'offered':a,'admitted':take,'rejected':a-take,'completed':n,'pending_after':len(waiting)})
    ages=[H-t for t in waiting]
    assert offered==rejected+completed+len(waiting) and admitted==completed+len(waiting)
    assert area==completed_wait+sum(ages)
    return {'offered':offered,'admitted':admitted,'rejected':rejected,'completed':completed,'on_time':on_time,
            'late_completed':completed-on_time,'pending':len(waiting),'pending_wait_ages':ages,
            'pending_deadline_elapsed':sum(a>=deadline for a in ages),'waiting_area':area,'completed_wait_sum':completed_wait,
            'trace':trace}


def solve(d):
    keys(d,['horizon','deadline_slots','worlds','designs','requirements'])
    H=integer(d['horizon'],1,40);deadline=integer(d['deadline_slots'],1,1000)
    def vector(x):
        require(type(x) is list and len(x)==H,'vector must match horizon')
        return [integer(v,0,100) for v in x]
    worlds=[];ids=set()
    for w in rows(d['worlds'],1,128):
        keys(w,['id','probability','arrivals']);ident=name(w['id']);require(ident not in ids,'duplicate world');ids.add(ident);p=q(w['probability']);require(p>0,'positive world probability required');worlds.append((ident,p,vector(w['arrivals'])))
    require(sum(w[1] for w in worlds)==1,'world probabilities must sum to 1')
    r=d['requirements'];keys(r,['min_on_time_fraction','min_completed_fraction','max_expected_wait_area']);on=q(r['min_on_time_fraction']);comp=q(r['min_completed_fraction']);area=q(r['max_expected_wait_area']);require(0<=on<=1 and 0<=comp<=1 and area>=0,'invalid service requirements')
    result=[];seen=set();feasible=[]
    for design in rows(d['designs'],1,128):
        keys(design,['id','capacity','occupancy_cap']);ident=name(design['id']);require(ident not in seen,'duplicate design');seen.add(ident);capacity=vector(design['capacity']);cap=integer(design['occupancy_cap'],0,200)
        by_world=[{'id':w,'probability':p,**replay(a,capacity,cap,deadline)} for w,p,a in worlds]
        fields=['offered','admitted','rejected','completed','on_time','late_completed','pending','pending_deadline_elapsed','waiting_area','completed_wait_sum']
        expected={k:sum(w['probability']*w[k] for w in by_world) for k in fields}
        def ratio(n,den):return n/den if den else None
        expected.update({'on_time_fraction':ratio(expected['on_time'],expected['offered']),'completed_fraction':ratio(expected['completed'],expected['offered']),'mean_completed_wait':ratio(expected['completed_wait_sum'],expected['completed'])})
        eligible=[w for w in by_world if w['offered']];violations=[]
        if not eligible:violations.append('NO_OFFERED_DEMAND')
        for w in eligible:
            if F(w['on_time'],w['offered'])<on:violations.append(w['id']+':ON_TIME')
            if F(w['completed'],w['offered'])<comp:violations.append(w['id']+':COMPLETED')
        if expected['waiting_area']>area:violations.append('EXPECTED_WAIT_AREA')
        if not violations:feasible.append(ident)
        result.append({'id':ident,'expected':expected,'worlds':by_world,'violations':violations})
    return {'status':'FEASIBLE_DESIGNS_IN_MENU' if feasible else 'NO_FEASIBLE_DESIGN_IN_MENU','designs':result,'feasible_design_ids':feasible,
            'scope':'Exact finite menu, common correlated arrival law, deterministic slot capacities, empty initial queue, homogeneous unit-slot FCFS. Per-world offered service floors and expected accrued wait area. No stationary or empirical guarantee.'}

if __name__=='__main__':cli(solve)
