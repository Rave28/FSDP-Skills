#!/usr/bin/env python3
"""Evaluate a finite menu of common prefixes and observation-conditioned suffixes.

All worlds, observations and future dossier snapshots are declared scenarios.
No booking, acquisition, document authentication or filing is performed.
"""
import copy,json,sys
from pathlib import Path
from dossier_contract import fields, require, name, names, time, digest, binding, validate_packet
from logistics import plan

LIMITS='Exact offered finite menu; common pre-observation schedule and full outcome-cell intersections. Hypothetical future packets are not current evidence. Re-admit actual time, state, documents, source rules, status and authority before any action. No completeness of real worlds, new bookings, filing or institutional acceptance.'

def _key(r):return (r['id'],r['revision'],r['source'])

def _stops(stops,tasks):
    require(isinstance(stops,list) and len(stops)<=len(tasks),'invalid stop list')
    ids=[]
    for s in stops:
        fields(s,'id start');require(name(s['id']) and s['id'] in tasks and s['id'] not in ids and time(s['start']),'invalid stop identity or time')
        ids.append(s['id'])
    return ids

def _check_schedule(base,tasks,stops,done,now,location,end):
    ids=_stops(stops,tasks); selected=set(ids)
    if not all(set(tasks[k]['after'])<=selected|set(done) for k in ids):
        return 'MISSING_DEPENDENCY',None
    cfg=copy.deepcopy(base);cfg.update(now=now,location=location,completed=list(done),end=end,tasks=[copy.deepcopy(tasks[k]) for k in ids],prior=copy.deepcopy(stops))
    # Validate the exact ordered schedule; a different feasible search witness cannot rescue it.
    for t in cfg['tasks']:
        if t['kind']=='optional':t['kind']='required'
    res=plan(cfg)['prior'];status=res['status']
    if status!='SUPPORTED_IN_MODEL':return 'SCHEDULE_'+status,None
    return 'SUPPORTED',res['witness']

def _evidence(keys):
    require(isinstance(keys,list) and len(keys)<=32 and all(isinstance(k,list) and len(k)==3 and all(name(v) for v in k) for k in keys),'invalid selected evidence keys')
    ks=[tuple(k) for k in keys];require(len(ks)==len(set(ks)) and len({k[0] for k in ks})==len(ks),'duplicate evidence identity');return set(ks)

def evaluate(m,expected_sha256):
    fields(m,'logistics case_id time_basis horizon filing_task preparation_tasks world_ids prefixes')
    require(digest(m)==expected_sha256,'independent input pin mismatch')
    base=m['logistics'];plan(base) # retain native baseline validation
    require(name(m['case_id']) and name(m['time_basis']) and time(m['horizon']) and base['now']<m['horizon'],'case/time binding')
    tasks={t['id']:t for t in base['tasks']};f=m['filing_task'];preps=m['preparation_tasks']
    require(name(f) and f in tasks and tasks[f]['kind']=='required' and tasks[f]['fixed'] is None,'filing must be a separate nonprotected proposal')
    require(names(preps) and f not in preps and all(k in tasks and tasks[k]['kind']=='optional' and tasks[k]['fixed'] is None for k in preps),'invalid preparation proposals')
    worlds=m['world_ids'];require(names(worlds) and 1<=len(worlds)<=8,'1..8 distinct worlds')
    ps=m['prefixes'];require(isinstance(ps,list) and 1<=len(ps)<=8,'1..8 prefix offers');pids=set();results=[]
    initial_done=base['completed'];required={k for k,t in tasks.items() if t['kind']!='optional'}-{f}
    for p in ps:
        fields(p,'id stops worlds actions');require(name(p['id']) and p['id'] not in pids,'duplicate prefix');pids.add(p['id'])
        ids=_stops(p['stops'],tasks);require(f not in ids,'filing before checkpoint prohibited')
        if ids:
            last=tasks[ids[-1]];at=last['location'];now=p['stops'][-1]['start']+last['duration']
        else:at=base['location'];now=base['now']
        require(now>=base['now'] and now<m['horizon'],'checkpoint outside case horizon')
        done=list(initial_done)+ids
        prefix_status,prefix_witness=_check_schedule(base,tasks,p['stops'],initial_done,base['now'],base['location'],{'deadline':now,'location':at})
        # Prefix feasibility is not a completion plan; all remaining protected and required obligations survive.
        rem={k:t for k,t in tasks.items() if k not in ids}
        wm={};cells={}
        require(isinstance(p['worlds'],list) and len(p['worlds'])==len(worlds),'world catalog incomplete')
        for w in p['worlds']:
            fields(w,'id observation expected packet');require(w['id'] in worlds and w['id'] not in wm and name(w['observation']),'invalid world/observation')
            b=w['expected'];binding(b);packet=validate_packet(w['packet']);require(b==packet['binding'],'branch packet differs from independent consumer binding')
            require(b['case_id']==m['case_id'] and b['time_basis']==m['time_basis'] and b['cutoff']==now and b['horizon']==m['horizon'],'branch case or checkpoint binding mismatch')
            wm[w['id']]=packet;cells.setdefault(w['observation'],[]).append(w['id'])
        require(set(wm)==set(worlds),'world catalog incomplete')
        require(bool(ids) or len(cells)==1,'empty prefix cannot reveal a new distinction; restrict initial compatible worlds first')
        actions=p['actions'];require(isinstance(actions,list) and 1<=len(actions)<=64,'1..64 continuation offers');aids=set();checks={w:{} for w in worlds}
        for a in actions:
            fields(a,'id stops evidence');aid=a['id'];require(name(aid) and aid not in aids,'duplicate action');aids.add(aid)
            ss=a['stops'];sids=_stops(ss,rem);selected=set(sids);ev=_evidence(a['evidence']);filing=f in selected
            require(bool(ev)==filing,'filing needs exact evidence selection; recovery has none')
            missing=sorted(required-set(done)-selected)
            if missing:status='MISSING_COMMITMENT';wit=None
            else:status,wit=_check_schedule(base,rem,ss,done,now,at,base['end'])
            for wid,packet in wm.items():
                value=status;routes=[]
                if status=='SUPPORTED':
                    if not filing:value='RECOVERY_PLAN'
                    elif packet['stage']!='PREPARING':value='CASE_STATUS_REVIEW'
                    else:
                        start=next(s['start'] for s in ss if s['id']==f);finish=start+tasks[f]['duration']
                        candidates=[o for o in packet['options'] if {_key(r) for r in o['selected']}==ev and o['window'][0]<=start and finish<=o['window'][1]]
                        routes=[o['option_id'] for o in candidates if o['evidence_status']=='OBSERVED_EVIDENCE']
                        if routes:value='FILING_PLAN'
                        elif candidates:value='ACQUISITION_PENDING'
                        else:value='NO_SUPPORTED_DOSSIER'
                checks[wid][aid]={'status':value,'matching_observed_routes':sorted(routes),'missing_commitments':missing,'schedule_witness':wit if status=='SUPPORTED' else None}
        outcomes=[];coverage=[];safe=True
        for obs,ws in sorted(cells.items()):
            ws=sorted(ws)
            menus=[{a for a,c in checks[w].items() if c['status'] in {'FILING_PLAN','RECOVERY_PLAN'}} for w in ws]
            common=set.intersection(*menus)
            filing={a for a in common if all(checks[w][a]['status']=='FILING_PLAN' for w in ws)}
            recovery=common-filing
            if not common:safe=False
            if filing:coverage+=ws
            outcomes.append({'observation':obs,'worlds':ws,'common_safe':sorted(common),'common_filing':sorted(filing),'common_recovery':sorted(recovery),
                'selected_proposal':min(filing or recovery) if common and prefix_status=='SUPPORTED' else None,
                'individual_safe':{w:sorted(q) for w,q in zip(ws,menus)}})
        status=('PREFIX_'+prefix_status if prefix_status!='SUPPORTED' else 'NO_COMMON_SAFE_PLAN' if not safe else 'FILING_POLICY' if len(coverage)==len(worlds) else 'RECOVERY_POLICY')
        if not safe or prefix_status!='SUPPORTED':
            # Retain local cell witnesses, but do not publish a selection as
            # an executable global policy when another outcome is uncovered.
            for cell in outcomes:cell['selected_proposal']=None
        proposed={s['id']:s['start'] for s in base.get('prior',[]) if s['id'] in tasks}
        results.append({'id':p['id'],'status':status,'prefix_status':prefix_status,'prefix_witness':prefix_witness,'checkpoint':{'now':now,'location':at,'completed':done,'released':base.get('released',[]),'status':'HYPOTHETICAL_NOT_OBSERVED'},'cells':outcomes,'world_checks':checks,'filing_covered_worlds':sorted(coverage) if safe and prefix_status=='SUPPORTED' else [],'prior_proposals':proposed,'protected_occupancy':[{k:t[k] for k in ('id','kind','fixed','duration','location')} for t in tasks.values() if t['kind'] in {'confirmed','uncertain'}]})
    return {'input_sha256':expected_sha256,'case_id':m['case_id'],'prefixes':results,'execution':'PLAN_ONLY','submission':'NOT_PERFORMED','limits':LIMITS}

def _pairs(xs):
    out={}
    for k,v in xs:require(k not in out,'duplicate JSON key');out[k]=v
    return out

if __name__=='__main__':
    try:
        require(len(sys.argv)==4 and sys.argv[2]=='--sha256','usage: checkpoint_menu.py MODEL.json --sha256 PIN')
        p=Path(sys.argv[1]);require(p.stat().st_size<=8_000_000,'input too large');m=json.loads(p.read_text(),object_pairs_hook=_pairs)
        print(json.dumps(evaluate(m,sys.argv[3]),sort_keys=True,indent=2,ensure_ascii=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
