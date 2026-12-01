"""Compose case-owned validity routes with the existing single-traveler planner."""
import copy,json,sys
from pathlib import Path
from dossier_contract import fields,require,names,binding,digest,validate_packet
from logistics import plan

def plan_dossier(req):
    fields(req,'logistics logistics_time_basis expected packet filing_task preparation_tasks')
    p=validate_packet(req['packet']);expected=req['expected'];binding(expected)
    require(expected==p['binding'],'case binding differs from independent consumer requirement')
    require(req['logistics_time_basis']==expected['time_basis'],'different logistics and case time basis')
    m=req['logistics'];require(m['now']==expected['cutoff'],'recompile routes at actual planning cutoff')
    require(len(m['tasks'])<=8,'at most 8 unfinished tasks')
    # Validate the complete base through the native planner; retain all its constraints.
    plan(m)
    tasks={t['id']:t for t in m['tasks']};f=req['filing_task'];preps=req['preparation_tasks'];require(names(preps) and set(preps)<=tasks.keys() and f in tasks and f not in preps,'invalid filing/preparation identities')
    ft=tasks[f];require(ft['kind']=='required' and ft['fixed'] is None,'filing must be a distinct nonprotected proposal; protect any booking separately')
    require(all(tasks[k]['kind']=='optional' and tasks[k]['fixed'] is None for k in preps),'preparation proposals cannot be protected or mandatory independent tasks')
    removable=set(preps)|{f}
    for t in tasks.values():require(not set(t['after'])&removable,'this adapter requires independent preparation and filing proposals; no dependent task may be silently dropped')
    require(len(p['options'])<=128,'at most 128 declared route options for itinerary search; narrow alternatives explicitly')
    def projection(chosen,window=None,filing=True):
        removed=set(preps)-set(chosen)
        if not filing:removed.add(f)
        cfg=copy.deepcopy(m);cfg['tasks']=[t for t in cfg['tasks'] if t['id'] not in removed]
        omitted=[t for t in cfg.get('prior',[]) if t['id'] in removed];cfg['prior']=[t for t in cfg.get('prior',[]) if t['id'] not in removed]
        for t in cfg['tasks']:
            if t['id'] in chosen:t['kind']='required'
            if t['id']==f:
                t['window']=window;t['after']=sorted(set(t['after'])|set(chosen))
        return cfg,omitted
    results=[]
    for o in p['options']:
        chosen=o['required_preparation'];a=max(ft['window'][0],o['window'][0]);b=min(ft['window'][1],o['window'][1]);row=dict(option_id=o['option_id'],rule_revision=o['rule_revision'],rule_source=o['rule_source'],filing_window=[a,b] if a<=b else None,selected=o['selected'],groups=o['groups'],required_preparation=chosen,omitted_preparation=sorted(set(preps)-set(chosen)),plan=None,omitted_prior_proposals=[],retained_filing_start=None)
        if not set(chosen)<=set(preps):row['status']='ACQUISITION_NOT_PLANNABLE'
        elif b-a<ft['duration']:row['status']='NO_FILING_WINDOW'
        else:
            cfg,omitted=projection(chosen,[a,b]);row['omitted_prior_proposals']=omitted;result=plan(cfg);row['plan']=result
            if result['status']=='SUPPORTED_IN_MODEL':row['status']='CONDITIONAL_ACQUISITION' if chosen else 'OBSERVED_EVIDENCE_PLAN'
            elif result['status']=='UNRESOLVED':row['status']='TRAVEL_OR_TIMING_UNRESOLVED'
            else:row['status']='NO_JOINT_SCHEDULE_IN_MODEL'
            old=next((t['start'] for t in m.get('prior',[]) if t['id']==f),None)
            if old is not None:
                witness=dict(start=old,status='EXCLUDED',plan=None,scope='retain filing proposal only; no new binding reservation')
                if a<=old and old+ft['duration']<=b:
                    pinned=copy.deepcopy(cfg);next(t for t in pinned['tasks'] if t['id']==f)['fixed']=old
                    rp=plan(pinned);witness.update(status=rp['status'],plan=rp)
                row['retained_filing_start']=witness
        results.append(row)
    # This is explicitly a partial alternative, not a successful filing and not a cancellation.
    cfg,omitted=projection([],filing=False);recovery=dict(filing='NOT_SCHEDULED',plan=plan(cfg),omitted_prior_proposals=omitted,omitted_preparation=sorted(preps))
    statuses={r['status'] for r in results}
    if p['stage']!='PREPARING':status=p['status']
    elif 'OBSERVED_EVIDENCE_PLAN' in statuses:status='PLAN_AVAILABLE'
    elif 'CONDITIONAL_ACQUISITION' in statuses:status='CONDITIONAL_PLAN_AVAILABLE'
    elif p['uncovered_windows'] or statuses&{'TRAVEL_OR_TIMING_UNRESOLVED','ACQUISITION_NOT_PLANNABLE'}:status='FILING_PLAN_UNRESOLVED'
    else:status='NO_SUPPORTED_FILING_PLAN'
    return dict(status=status,case_binding=expected,case_packet_sha256=p['packet_sha256'],request_sha256=digest(req),case_stage=p['stage'],uncovered_windows=p['uncovered_windows'],routes=results,recovery=recovery,submission='NOT_PERFORMED',execution='PLAN_ONLY',limits='Supplied case and evidence labels only. Conditional collection requires actual successful acquisition and revalidation before filing. Independent recovery omits filing/preparation proposals, not commitments. No institutional acceptance, authenticity, booking, cancellation, transfer or real-world guarantee.')

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: dossier_itinerary.py REQUEST.json')
    print(json.dumps(plan_dossier(json.loads(Path(sys.argv[1]).read_text())),indent=2,ensure_ascii=False,sort_keys=True))
