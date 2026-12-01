"""Compile time-bound AND/OR evidence routes from declared, versioned case inputs."""
import itertools,json,sys
from pathlib import Path
from dossier_contract import (SCHEMA,STAGES,fields,require,name,names,time,interval,record,digest,seal,validate_packet,packet_status)

def compile_routes(m):
    fields(m,'case_id revision time_basis cutoff horizon stage stage_source stage_known_at rules records')
    lo,hi=m['cutoff'],m['horizon'];require(time(lo) and time(hi) and lo<hi,'invalid cutoff/horizon')
    require(all(name(m[k]) for k in ('case_id','revision','time_basis','stage_source')) and m['stage'] in STAGES,'invalid case identity or stage')
    require(time(m['stage_known_at']) and m['stage_known_at']<=lo,'stage evidence not available at cutoff')
    records=m['records'];require(isinstance(records,list) and len(records)<=32,'at most 32 records')
    by_role={};seen=set();review=[]
    for r in records:
        record(r);require(r['id'] not in seen,'duplicate current evidence identity');seen.add(r['id'])
        if r['known_at']>lo:state='FUTURE_INFORMATION_EXCLUDED'
        elif r['state'] not in ('PLANNED','SUPPORTED'):state=r['state']
        elif r['valid'][1]<=lo:state='EXPIRED_AT_CUTOFF'
        else:
            state='CONDITIONAL_ACQUISITION' if r['state']=='PLANNED' else 'OBSERVED_SUPPORTED'
            by_role.setdefault(r['role'],[]).append(r)
        review.append({'id':r['id'],'disposition':state})
    rules=m['rules'];require(isinstance(rules,list) and 0<len(rules)<=16,'1..16 rule segments required')
    admitted=[];revs=set()
    for r in rules:
        fields(r,'revision source known_at window groups')
        require(name(r['revision']) and r['revision'] not in revs and name(r['source']) and time(r['known_at']) and interval(r['window']),'invalid rule revision');revs.add(r['revision'])
        groups=r['groups'];require(isinstance(groups,list) and 0<len(groups)<=8,'1..8 groups required')
        ids=set()
        for g in groups:
            fields(g,'id alternatives');require(name(g['id']) and g['id'] not in ids,'duplicate requirement group');ids.add(g['id'])
            a=g['alternatives'];require(isinstance(a,list) and 0<len(a)<=8 and all(names(x) and 0<len(x)<=8 for x in a),'invalid alternatives')
        if r['known_at']<=lo:admitted.append(r)
    admitted.sort(key=lambda r:r['window']);require(all(a['window'][1]<=b['window'][0] for a,b in zip(admitted,admitted[1:])),'overlapping admitted rule segments: reconcile source applicability')
    gaps=[];cursor=lo
    for r in admitted:
        a,b=max(lo,r['window'][0]),min(hi,r['window'][1])
        if a>=b:continue
        if a>cursor:gaps.append([cursor,a])
        cursor=max(cursor,b)
    if cursor<hi:gaps.append([cursor,hi])
    options={};budget=0
    if m['stage']=='PREPARING':
        for r in admitted:
            if max(lo,r['window'][0])>=min(hi,r['window'][1]):continue
            groups=r['groups']
            for combo in itertools.product(*(g['alternatives'] for g in groups)):
                budget+=1;require(budget<=4096,'combination bound exceeded; narrow declared case')
                roles=sorted(set().union(*map(set,combo)))
                if not all(role in by_role for role in roles):continue
                for chosen in itertools.product(*(by_role[k] for k in roles)):
                    budget+=1;require(budget<=4096,'combination bound exceeded; narrow declared case')
                    a=max(lo,r['window'][0],*(x['valid'][0] for x in chosen));b=min(hi,r['window'][1],*(x['valid'][1] for x in chosen))
                    if a>=b:continue
                    lookup={x['role']:x['id'] for x in chosen};prep=sorted({x['after'] for x in chosen if x['after'] is not None})
                    body=dict(rule_revision=r['revision'],rule_source=r['source'],rule_window=r['window'],rule_known_at=r['known_at'],window=[a,b],groups=[{'id':g['id'],'records':sorted(lookup[k] for k in alt)} for g,alt in zip(groups,combo)],selected=list(chosen),required_preparation=prep,evidence_status='CONDITIONAL_ACQUISITION' if prep else 'OBSERVED_EVIDENCE')
                    oid=digest(body);options[oid]=dict(option_id=oid,**body)
    os=sorted(options.values(),key=lambda o:(o['window'],o['rule_revision'],o['option_id']))
    p=seal(dict(schema=SCHEMA,binding={**{k:m[k] for k in ('case_id','revision','time_basis','cutoff','horizon')},'input_sha256':digest(m)},stage=m['stage'],stage_source=m['stage_source'],stage_known_at=m['stage_known_at'],status=packet_status(m['stage'],os),uncovered_windows=gaps,record_review=review,options=os,submission='NOT_PERFORMED'))
    return validate_packet(p)

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: timed_routes.py CASE.json')
    print(json.dumps(compile_routes(json.loads(Path(sys.argv[1]).read_text())),indent=2,ensure_ascii=False,sort_keys=True))
