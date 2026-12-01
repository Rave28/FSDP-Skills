#!/usr/bin/env python3
"""Compile a declared current workfront without executing it or inventing authority.

The caller independently establishes live intent, task contracts, evidence
admission, equivalent routes and scope. A checked local result is not a proof
that these supplied descriptions are true. No dispatcher or memory backend.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

MAX_BYTES=4_000_000
MAX_ROWS=256


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def exact_fields(x,fields,label):
    need(isinstance(x,dict) and set(x)==set(fields.split()),f'{label}: unexpected or missing fields')


def text(x,label):
    need(isinstance(x,str) and 0<len(x)<=4096 and bool(x.strip()),f'{label}: nonblank bounded text required')
    return x


def rows(x,label):
    need(isinstance(x,list) and len(x)<=MAX_ROWS,f'{label}: expected bounded list')
    return x


def enum(x,values,label):
    text(x,label);need(x in values,f'{label}: invalid value')


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def sha(x,label):
    need(isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None,f'{label}: SHA-256 required')


def names(x,label):
    a=[text(v,label) for v in rows(x,label)]
    need(len(a)==len(set(a)),f'{label}: duplicate')
    return set(a)


def keyed(x,label):
    d={}
    for row in rows(x,label):
        need(isinstance(row,dict),f'{label}: object required')
        k=text(row.get('id'),label+' id');need(k not in d,f'{label}: duplicate id {k}');d[k]=row
    return d


def scope(x):
    exact_fields(x,'project branch goal_revision','scope')
    for k,v in x.items():text(v,k)


def cap(x,observed=False):
    exact_fields(x,'id revision kind status ref' if observed else 'id revision kind','capability')
    for k in ('id','revision'):text(x[k],k)
    enum(x['kind'],{'SKILL','TOOL','RESOURCE'},'kind')
    if observed:
        enum(x['status'],{'AVAILABLE','READ','READY','UNKNOWN','UNAVAILABLE'},'capability status')
        need(x['status']!='READ' or x['kind']=='SKILL','READ only describes a Skill')
        need(x['status']!='READY' or x['kind']!='SKILL','Skill readiness requires an observed read')
        text(x['ref'],'capability ref')
    return (x['id'],x['revision'],x['kind'])


def capset(x,skills_only=False):
    keys=[cap(a) for a in rows(x,'capability list')]
    need(len(keys)==len(set(keys)) and len({(k[0],k[2]) for k in keys})==len(keys),'duplicate or competing required resource revisions')
    need(not skills_only or all(k[2]=='SKILL' for k in keys),'required_skills must be Skills')
    return set(keys)


def task_binding(t):
    # The complete semantic acceptance contract is caller supplied. Mandatory
    # process requirements are independently checked against the applied list.
    return digest(t['contract'])


def basis(plan,route):
    tasks={t['id']:t for t in plan['tasks']};t=tasks[route['task']]
    # Goal/route label change alone must not clear a previous failure.
    return digest({'task_contract':task_binding(t),'operation':route['operation'],
        'prerequisites':{k:task_binding(tasks[k]) for k in sorted(set(t['needs'])|set(route['needs']))},
        'capabilities':sorted([list(cap(c)) for c in route['capabilities']]),'effect_key':route['effect_key'],'payload_inputs':route['payload_inputs']})


def validate(plan,observations,pin):
    sha(pin,'independent plan pin');need(digest(plan)==pin,'independently pinned current plan differs')
    exact_fields(plan,'schema_version scope tasks routes','plan')
    need(type(plan['schema_version']) is int and plan['schema_version']==1,'schema_version must be 1')
    scope(plan['scope']); tasks=keyed(plan['tasks'],'tasks');routes=keyed(plan['routes'],'routes')
    need(bool(tasks),'at least one task required')
    prereq={}
    for k,t in tasks.items():
        exact_fields(t,'id state contract needs required_skills reuse_goal_revisions allowed_evidence','task')
        enum(t['state'],{'ACTIVE','DEFERRED','PROTECTED'},'task state')
        need(isinstance(t['contract'],dict) and bool(t['contract']),'explicit acceptance contract required')
        # Ensure canonicalizable exact finite contract.
        task_binding(t);deps=names(t['needs'],'task needs');need(deps<=set(tasks) and k not in deps,'unknown/self dependency')
        prereq[k]=set(deps);capset(t['required_skills'],True)
        names(t['reuse_goal_revisions'],'admitted historical goal revisions')
        need(names(t['allowed_evidence'],'allowed evidence')<={'LOCAL_CHECKED','EXTERNAL_OBSERVED'} and bool(t['allowed_evidence']),'checked evidence required for completion')
    for r in routes.values():
        exact_fields(r,'id task operation goal_revision needs capabilities admission effect_key payload_inputs','route')
        need(text(r['task'],'route task') in tasks,'unknown route task')
        text(r['operation'],'operation');text(r['goal_revision'],'proposal goal revision')
        deps=names(r['needs'],'route needs');need(deps<=set(tasks) and r['task'] not in deps,'unknown/self route dependency')
        # Reject cyclic offered graphs, even when a cyclic alternative could be dropped.
        # This is deliberately a DAG planner, not recursive AND/OR inference.
        prereq[r['task']]|=deps
        need(isinstance(r['payload_inputs'],dict) and set(r['payload_inputs'])<=set(tasks[r['task']]['needs'])|deps,'payload inputs must be declared prerequisites')
        for k,h in r['payload_inputs'].items():
            if h is not None:sha(h,'expected dependency payload')
        need(capset(tasks[r['task']]['required_skills'],True)<=capset(r['capabilities']),'route omits mandatory Skill requirement')
        enum(r['admission'],{'LOCAL_ALLOWED','EXTERNAL_PREFLIGHT','DENIED','UNKNOWN'},'route admission')
        if r['effect_key'] is not None:text(r['effect_key'],'effect key')
    order=[];unseen=set(tasks)
    while unseen:
        ready=sorted(k for k in unseen if prereq[k]<=set(order))
        need(bool(ready),'cyclic offered task/route dependency graph');order.extend(ready);unseen-=set(ready)
    exact_fields(observations,'receipts capabilities attempts','observations')
    receipts=keyed(observations['receipts'],'receipts');attempts=keyed(observations['attempts'],'attempts')
    caps={}
    for c in rows(observations['capabilities'],'capabilities'):
        key=cap(c,True);need(key not in caps,'duplicate exact capability observation');caps[key]=c
    for r in receipts.values():
        exact_fields(r,'id task scope contract_sha256 kind verdict applicability ref applied_skills dependency_bindings payload_sha256','receipt')
        text(r['task'],'receipt task');scope(r['scope']);sha(r['contract_sha256'],'receipt contract');sha(r['payload_sha256'],'receipt payload')
        enum(r['kind'],{'LOCAL_CHECKED','EXTERNAL_OBSERVED','SOURCE_REPORTED','UNVERIFIED'},'receipt evidence')
        enum(r['verdict'],{'SUPPORTED','REFUTED'},'receipt verdict')
        enum(r['applicability'],{'ADMITTED','HISTORICAL','REVIEW','RETRACTED'},'applicability');text(r['ref'],'receipt ref')
        capset(r['applied_skills'],True)
        need(isinstance(r['dependency_bindings'],dict) and len(r['dependency_bindings'])<=MAX_ROWS,'dependency bindings map required')
        for dep,binding in r['dependency_bindings'].items():
            text(dep,'dependency id');exact_fields(binding,'contract_sha256 payload_sha256','dependency binding');sha(binding['contract_sha256'],'dependency contract');
            if binding['payload_sha256'] is not None:sha(binding['payload_sha256'],'dependency payload')
    for a in attempts.values():
        exact_fields(a,'id scope basis_sha256 effect_key state ref','attempt')
        scope(a['scope']);sha(a['basis_sha256'],'attempt basis')
        enum(a['state'],{'IN_FLIGHT','UNKNOWN_EFFECT','CHECKED_FAILURE','NO_EFFECT','RESULT_REPORTED'},'attempt state')
        if a['effect_key'] is not None:text(a['effect_key'],'attempt effect key')
        need(a['state']!='UNKNOWN_EFFECT' or a['effect_key'] is not None,'uncertain effect requires stable identity')
        text(a['ref'],'attempt ref')
    return tasks,routes,order,receipts,caps,attempts


def same_branch(a,b):return a['project']==b['project'] and a['branch']==b['branch']


def compile_frontier(plan,observations,expected_plan_sha256):
    tasks,routes,order,receipts,caps,attempts=validate(plan,observations,expected_plan_sha256)
    current=plan['scope']; task_results={}; receipt_reviews={}
    allowed_dependencies={k:set(t['needs']) for k,t in tasks.items()}
    for route in routes.values():allowed_dependencies[route['task']].update(route['needs'])
    for k,r in receipts.items():
        t=tasks.get(r['task']);reason=None
        if t is None:reason='NOT_IN_CURRENT_PLAN'
        elif t['state']=='PROTECTED':reason='PROTECTED_NOT_ADMITTED'
        elif not same_branch(r['scope'],current):reason='OTHER_BRANCH_NOT_ADMITTED'
        elif r['scope']['goal_revision']!=current['goal_revision'] and r['scope']['goal_revision'] not in t['reuse_goal_revisions']:reason='HISTORICAL_GOAL_NOT_ADMITTED'
        elif r['contract_sha256']!=task_binding(t):reason='CONTRACT_CHANGED'
        elif r['applicability']!='ADMITTED':reason=r['applicability']
        elif r['kind'] not in t['allowed_evidence']:reason='INSUFFICIENT_EVIDENCE_KIND'
        elif r['verdict']=='SUPPORTED' and not capset(t['required_skills'],True)<=capset(r['applied_skills'],True):reason='REQUIRED_SKILL_APPLICATION_NOT_ESTABLISHED'
        elif not set(t['needs'])<=set(r['dependency_bindings']):reason='MISSING_REQUIRED_DEPENDENCY_BINDING'
        elif not set(r['dependency_bindings'])<=allowed_dependencies[r['task']]:reason='UNADMITTED_DEPENDENCY_BINDING'
        elif any(h['contract_sha256']!=task_binding(tasks[dep]) for dep,h in r['dependency_bindings'].items()):reason='DEPENDENCY_CONTRACT_CHANGED'
        receipt_reviews[k]=reason or 'ADMITTED_FOR_DECLARED_CONTRACT'
    for k in order:
        t=tasks[k];admitted=[r for r in receipts.values() if r['task']==k and receipt_reviews[r['id']]=='ADMITTED_FOR_DECLARED_CONTRACT']
        ready_receipts=[r for r in admitted if all(task_results[d]['status']=='REUSE_SUPPORTED' and (binding['payload_sha256'] is None or binding['payload_sha256'] in task_results[d]['supported_payloads']) for d,binding in r['dependency_bindings'].items())]
        supported=sorted(r['id'] for r in ready_receipts if r['verdict']=='SUPPORTED');refuted=sorted(r['id'] for r in ready_receipts if r['verdict']=='REFUTED')
        blocked_receipts=sorted(r['id'] for r in admitted if r not in ready_receipts)
        missing=sorted(d for d in t['needs'] if task_results[d]['status']!='REUSE_SUPPORTED')
        if t['state']=='PROTECTED':status='PROTECTED'
        elif supported and refuted:status='REVIEW_CONFLICT'
        elif refuted:status='REFUTED'
        elif (supported and missing) or (not supported and blocked_receipts) or (supported and any(r['verdict']=='REFUTED' for r in admitted if r['id'] in blocked_receipts)):status='REVIEW_DEPENDENCIES'
        elif supported:status='REUSE_SUPPORTED'
        else:status='OPEN'
        task_results[k]={'status':status,'state':t['state'],'support_ids':supported,'supported_payloads':sorted({receipts[i]['payload_sha256'] for i in supported}) if status=='REUSE_SUPPORTED' else [],'refutation_ids':refuted,'blocked_receipt_ids':blocked_receipts,'unmet_dependencies':missing,'contract_sha256':task_binding(t)}
    route_results=[]
    for k,r in routes.items():
        t=tasks[r['task']];tr=task_results[r['task']];b=basis(plan,r)
        required=sorted(set(t['needs'])|set(r['needs']));unmet=[d for d in required if task_results[d]['status']!='REUSE_SUPPORTED']
        unbound=sorted(k for k,h in r['payload_inputs'].items() if h is None or h not in task_results[k]['supported_payloads'])
        loads=[];recover=[]
        for c in r['capabilities']:
            key=cap(c);o=caps.get(key);s=o['status'] if o else 'MISSING_EXACT_REVISION'
            if c['kind']=='SKILL' and s=='AVAILABLE':loads.append(c)
            elif not ((c['kind']=='SKILL' and s=='READ') or (c['kind']!='SKILL' and s=='READY')):recover.append(dict(c,observed_status=s))
        same=[a for a in attempts.values() if same_branch(a['scope'],current)]
        unresolved=sorted(a['id'] for a in attempts.values() if a['state'] in {'IN_FLIGHT','UNKNOWN_EFFECT'} and ((same_branch(a['scope'],current) and a['basis_sha256']==b) or (a['scope']['project']==current['project'] and r['effect_key'] is not None and a['effect_key']==r['effect_key'])))
        failed=sorted(a['id'] for a in same if a['basis_sha256']==b and a['state']=='CHECKED_FAILURE')
        reported=sorted(a['id'] for a in same if a['basis_sha256']==b and a['state']=='RESULT_REPORTED')
        # Review unresolved effect independently even for already-supported work.
        # Deferred/protected/stale actions remain outside the executable frontier.
        if t['state']=='PROTECTED':status='PROTECTED'
        elif t['state']=='DEFERRED':status='DEFERRED'
        elif r['goal_revision']!=current['goal_revision']:status='STALE_PROPOSAL'
        elif unresolved:status='RECONCILE_EFFECT'
        elif tr['status']=='REUSE_SUPPORTED':status='ALREADY_SUPPORTED'
        elif tr['status'] in {'REVIEW_CONFLICT','REVIEW_DEPENDENCIES','REFUTED'}:status='REVIEW_EVIDENCE'
        elif r['admission']=='DENIED':status='DENIED'
        elif r['admission']=='UNKNOWN':status='AUTHORITY_UNRESOLVED'
        elif unmet:status='WAIT_DEPENDENCY'
        elif unbound:status='BIND_DEPENDENCY_INPUT'
        elif reported:status='VERIFY_REPORTED_RESULT'
        elif failed:status='RECONSIDER_METHOD'
        elif r['admission']=='EXTERNAL_PREFLIGHT':status='EXTERNAL_PREFLIGHT'
        elif recover:status='RECOVER_CAPABILITY'
        elif loads:status='LOAD_REQUIRED_SKILLS'
        else:status='LOCAL_ACTION_CANDIDATE'
        route_results.append({'id':k,'task':r['task'],'operation':r['operation'],'status':status,'basis_sha256':b,'unmet_dependencies':unmet,'unbound_payload_inputs':unbound,'skills_to_read':loads,'capabilities_to_recover':recover,'unresolved_attempt_ids':unresolved,'matching_failed_attempts':failed,'matching_reported_attempts':reported})
    return {'schema_version':1,'scope':current,'plan_sha256':expected_plan_sha256,'tasks':task_results,'receipt_reviews':receipt_reviews,'routes':route_results,
        'local_action_candidates':[x['id'] for x in route_results if x['status']=='LOCAL_ACTION_CANDIDATE'],
        'skill_load_candidates':[x['id'] for x in route_results if x['status']=='LOAD_REQUIRED_SKILLS'],
        'historical_attempts_retained':sorted(attempts),'execution_authorized':False,'execution_performed':False,
        'limitations':'Explicit declared finite DAG, independently supplied current intent and evidence admission; no semantic certification, automatic authorization, hidden Skill dispatcher, or actual execution.'}


def load(path):
    need(path.stat().st_size<=MAX_BYTES,'input exceeds supported size')
    def unique(pairs):
        d={}
        for k,v in pairs:need(k not in d,'duplicate JSON key');d[k]=v
        return d
    def bad(x):raise ValueError('nonfinite JSON constant')
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=bad)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('observations',type=Path);p.add_argument('--plan-sha256',required=True);a=p.parse_args()
    try:print(json.dumps(compile_frontier(load(a.plan),load(a.observations),a.plan_sha256),indent=2,sort_keys=True,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
