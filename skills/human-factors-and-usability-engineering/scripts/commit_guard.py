#!/usr/bin/env python3
"""Exact selective snapshot guard design over explicitly supplied atomic traces."""
from practical_exact import *
from itertools import combinations

def solve(d):
    keys(d,('fields','states','traces','atomic_check_and_effect'))
    fs=unique_names(d['fields'],0,12);states={}
    for s in rows(d['states'],1,100):
        keys(s,('id','snapshot','outcomes'));sid=name(s['id']);require(sid not in states,'duplicate state')
        keys(s['snapshot'],fs);require(all(type(v) is str and len(v)<=120 for v in s['snapshot'].values()),'snapshot values must be strings')
        require(type(s['outcomes']) is dict and len(s['outcomes'])<=100,'invalid outcome map')
        require(all(name(k) and v in ('success','noncompletion','prohibited') for k,v in s['outcomes'].items()),'invalid outcome')
        states[sid]=s
    require(type(d['atomic_check_and_effect']) is bool,'declare atomicity');ts=[];ids=set()
    for t in rows(d['traces'],1,300):
        keys(t,('id','preview','commit','command'),('required_success',));tid=name(t['id']);require(tid not in ids,'duplicate trace');ids.add(tid)
        a,b,cmd=(name(t[k]) for k in ('preview','commit','command'));require(a in states and b in states,'unknown state');require(states[a]['outcomes'].get(cmd)=='success','command does not achieve preview goal');outcome=states[b]['outcomes'].get(cmd);require(outcome is not None,'missing commit outcome')
        r=t.get('required_success',False);require(type(r) is bool and (not r or outcome=='success'),'required success must actually succeed')
        mask=sum(1<<i for i,k in enumerate(fs) if states[a]['snapshot'][k]!=states[b]['snapshot'][k]);ts.append((tid,mask,outcome,r))
    if not d['atomic_check_and_effect']:
        return {'status':'ATOMICITY_UNESTABLISHED','scope':'a snapshot check followed by a non-atomic effect cannot establish these guard guarantees'}
    excluded=0
    for _,m,_,r in ts:
        if r: excluded |= m
    bad=[(i,m,o) for i,m,o,r in ts if o!='success'];good=[(i,m) for i,m,o,r in ts if o=='success']
    obstruction=[{'trace':i,'outcome':o,'changed_fields':[f for k,f in enumerate(fs) if m>>k&1],
                  'required_success_conflicts':[j for j,n,_,r in ts if r and n&m]} for i,m,o in bad if m&~excluded==0]
    if obstruction:return {'status':'NO_GUARD_IN_OFFERED_FIELDS','obstructions':obstruction,'scope':'declared finite traces; goal-only commit plus required successful traces, atomic equality guard'}
    viable=[]
    for m in range(1<<len(fs)):
        if m&excluded or not all(m&n for _,n,_ in bad):continue
        viable.append((m.bit_count(),sum(m&n==0 for _,n in good),m))
    assert viable
    k,g,m=min(viable,key=lambda t:(t[0],-t[1],t[2]));front=[];best=-1
    for k2 in sorted(set(k for k,g,m in viable)):
        b=max(g for k,g,m in viable if k==k2)
        if b>best:
            masks=[m for k,g,m in viable if k==k2 and g==b];mm=min(masks);front.append({'field_count':k2,'accepted_success_traces':b,'representative_fields':[f for i,f in enumerate(fs) if mm>>i&1],'number_of_tied_guards':len(masks)});best=b
    return {'status':'GOAL_ONLY_GUARD_FOUND','minimum_field_count':k,'selected_fields':[f for i,f in enumerate(fs) if m>>i&1],
            'accepted_success':[i for i,n in good if not m&n],'blocked_success':[i for i,n in good if m&n],
            'blocked_noncompletion':[i for i,n,o in bad if o=='noncompletion'],'blocked_prohibited':[i for i,n,o in bad if o=='prohibited'],
            'pareto_representatives':front,'feasible_guard_count':len(viable),
            'scope':'exact on listed preview/commit traces and atomic check/effect assumption; trace counts are not human probabilities; blocked success is noncompletion, not restored work'}

if __name__=='__main__':cli(solve)
