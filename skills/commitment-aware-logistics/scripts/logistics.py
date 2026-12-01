"""Finite single-traveler plan/replan with fixed protected occupancy. No bookings."""
import json,sys
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def integer(x):return type(x) is int
def nonneg(x):return integer(x) and x>=0
def name(x):return isinstance(x,str) and bool(x.strip())

def plan(cfg):
    now=cfg['now'];loc=cfg['location'];completed=cfg['completed'];end=cfg['end'];raw=cfg['tasks'];prior=cfg.get('prior',[])
    require(nonneg(now) and name(loc),'invalid current state')
    require(isinstance(completed,list) and all(name(x) for x in completed) and len(completed)==len(set(completed)),'invalid completed identities')
    released=cfg.get('released',[]);require(isinstance(released,list) and all(name(x) for x in released) and len(released)==len(set(released)) and not set(released)&set(completed),'invalid released identities')
    released_set=set(released);done=set(completed);require(isinstance(raw,list) and len(raw)<=8,'at most 8 unfinished tasks')
    require(isinstance(end,dict) and name(end['location']) and nonneg(end['deadline']),'invalid end obligation')
    tasks={}
    for t in raw:
        k=t['id'];w=t['window'];fixed=t['fixed']
        require(name(k) and k not in tasks and k not in done and k not in released_set and name(t['location']),'duplicate or completed task')
        require(t['kind'] in ('confirmed','uncertain','required','optional') and nonneg(t['duration']) and t['duration']>0,'invalid task')
        require(isinstance(w,list) and len(w)==2 and all(nonneg(v) for v in w) and w[0]<=w[1],'invalid window')
        require(fixed is None or nonneg(fixed),'invalid fixed start')
        require(t['kind'] not in ('confirmed','uncertain') or fixed is not None,'protected reservation requires a fixed known occupancy')
        require(isinstance(t['after'],list) and len(t['after'])==len(set(t['after'])) and all(name(i) for i in t['after']),'invalid dependency list')
        tasks[k]=t
    for t in raw:require(set(t['after'])<=done|tasks.keys(),'unknown prerequisite')
    active=set();visited=set()
    def dfs(k):
        require(k not in active,'dependency cycle')
        if k in visited:return
        active.add(k)
        for j in tasks[k]['after']:
            if j in tasks:dfs(j)
        active.remove(k);visited.add(k)
    for k in tasks:dfs(k)
    legs={}
    for r in cfg['travel']:
        pair=(r['from'],r['to']);v=r['range']
        require(all(name(x) for x in pair) and pair[0]!=pair[1] and pair not in legs,'invalid or duplicate directed leg')
        require(v is None or isinstance(v,list) and len(v)==2 and nonneg(v[0]) and (v[1] is None or nonneg(v[1]) and v[1]>=v[0]),'invalid travel interval')
        legs[pair]=v
    def travel(a,b,bound):
        if a==b:return 0
        # Missing leg is unknown, not zero in a supported plan; zero is only a relaxation lower bound.
        val=legs.get((a,b),[0,None]);return None if val is None else val[bound]
    required={k for k,t in tasks.items() if t['kind']!='optional'}
    optional=set(tasks)-required
    def next_stop(k,time,at,seen,bound,forced=None):
        t=tasks[k]
        if not set(t['after'])<=seen|done:return None
        d=travel(at,t['location'],bound)
        if d is None:return None
        earliest=max(time+d,t['window'][0]);fixed=t['fixed'];start=earliest if fixed is None else fixed
        if forced is not None:
            if fixed is not None and fixed!=forced:return None
            start=forced
        if start<earliest or start+t['duration']>t['window'][1]:return None
        return {'id':k,'kind':t['kind'],'location':t['location'],'start':start,'finish':start+t['duration'],'travel_bound':d}
    def end_time(time,at,bound):
        d=travel(at,end['location'],bound)
        return None if d is None or time+d>end['deadline'] else time+d
    def search(bound):
        best={};visited_count=0;feasible_count=0
        def visit(time,at,seen,stops):
            nonlocal visited_count,feasible_count
            visited_count+=1
            if required<=seen:
                finish=end_time(time,at,bound)
                if finish is not None:
                    feasible_count+=1;count=len(seen&optional)
                    previous=best.get(count)
                    if previous is None or finish<previous['finish']:
                        best[count]={'stops':stops,'optional_count':count,'finish':finish}
            for k in sorted(tasks.keys()-seen):
                s=next_stop(k,time,at,seen,bound)
                if s is not None:visit(s['finish'],s['location'],seen|{k},stops+[s])
        visit(now,loc,set(),[])
        # For each optional count only its earliest finish can be nondominated.
        result=[];fastest=None
        for count in sorted(best,reverse=True):
            p=best[count]
            if fastest is None or p['finish']<fastest:
                result.append(p);fastest=p['finish']
        return result,visited_count,feasible_count
    frontier,nodes,feasible=search(1)
    optimistic,lo_nodes,lo_feasible=search(0)
    require(isinstance(prior,list),'prior schedule required as a list')
    prior_ids=[];old={};ignored=[];released_ignored=[]
    for t in prior:
        k=t['id'];require(name(k) and k not in prior_ids and (k in tasks or k in done or k in released_set) and integer(t['start']),'invalid prior stop')
        prior_ids.append(k)
        if k in done:ignored.append(k)
        elif k in released_set:released_ignored.append(k)
        else:old[k]=t['start']
    def check_prior(bound):
        time,at,seen=now,loc,set();stops=[]
        for k in old:
            s=next_stop(k,time,at,seen,bound,old[k])
            if s is None:return None
            stops.append(s);seen.add(k);time,at=s['finish'],s['location']
        finish=end_time(time,at,bound)
        if required<=seen and finish is not None:return {'stops':stops,'finish':finish,'optional_count':len(seen&optional)}
        return None
    prior_witness=check_prior(1)
    prior_status='SUPPORTED_IN_MODEL' if prior_witness is not None else 'UNRESOLVED' if check_prior(0) is not None else 'EXCLUDED'
    for p in frontier:
        actual={s['id']:s['start'] for s in p['stops']}
        p['changes_from_prior']={'dropped':sorted(old.keys()-actual.keys()),'added':sorted(actual.keys()-old.keys()),'moved_proposals':sorted(k for k in actual.keys()&old.keys() if actual[k]!=old[k] and tasks[k]['kind'] not in ('confirmed','uncertain')),'protected_prior_disagreements':sorted(k for k in actual.keys()&old.keys() if actual[k]!=old[k] and tasks[k]['kind'] in ('confirmed','uncertain'))}
    return {'status':'SUPPORTED_IN_MODEL' if frontier else 'UNRESOLVED' if optimistic else 'INFEASIBLE_IN_MODEL','completed':sorted(done),'released':sorted(released_set),'unconfirmed_reservations':sorted(k for k,t in tasks.items() if t['kind']=='uncertain'),'frontier':frontier,'prior':{'status':prior_status,'completed_ignored':ignored,'released_ignored':released_ignored,'witness':prior_witness},'optimistic_frontier':optimistic,'optimistic_witness':optimistic[0] if optimistic and not frontier else None,'search':{'upper_nodes':nodes,'lower_nodes':lo_nodes,'upper_feasible_orders':feasible,'lower_feasible_orders':lo_feasible},'execution':'PLAN_ONLY','limits':'One traveler, fixed service durations and time-independent directed point-to-point travel bounds. Missing legs use 0 only for optimistic exclusion relaxation. Upper schedules are sufficient witnesses; lower-only feasibility is unresolved. Each frontier compares optional count and earliest completion under its own bound, retaining one witness per vector; no actual navigation, booking, cancellation, availability or approval inferred.'}


if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: logistics.py MODEL.json')
    print(json.dumps(plan(json.loads(Path(sys.argv[1]).read_text())),indent=2))
