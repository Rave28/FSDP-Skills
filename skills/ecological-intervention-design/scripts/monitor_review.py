"""Join declared measurement and visit receipts for conservative monitoring proposals only."""
from fractions import Fraction
from datetime import datetime,timezone
import json,re,sys
from pathlib import Path

def q(x):
    if type(x) not in (str,int):raise ValueError('exact rational required')
    return Fraction(x)
def ts(x):
    d=datetime.fromisoformat(x)
    if d.tzinfo is None:raise ValueError('cutoff needs timezone')
    return d.astimezone(timezone.utc)
def digest(x):return isinstance(x,str) and bool(re.fullmatch('[0-9a-f]{64}',x))
def idx(xs,key):
    if not isinstance(xs,list) or len(xs)>10000:raise ValueError('bounded row list required')
    out={}
    for x in xs:
        k=x[key]
        if not isinstance(k,str) or not k.strip() or k in out:raise ValueError('duplicate/missing '+key)
        out[k]=x
    return out

def review(d,m,g):
    cut=ts(d['cutoff'])
    if not cut==ts(m['cutoff'])==ts(g['cutoff']):raise ValueError('cross-cutoff receipt')
    for target,receipt,key in [('measurement_policy_sha256',m,'policy_sha256'),('calibration_set_sha256',m,'calibration_set_sha256'),('visit_plan_sha256',g,'plan_sha256'),('record_set_sha256',m,'record_set_sha256'),('record_set_sha256',g,'record_set_sha256')]:
        if not digest(d.get(target)) or d[target]!=receipt[key]:raise ValueError('stale/mismatched '+target)
    mr=idx(m['records'],'observation_id');idx(m['records'],'event_id');vis=idx(g['visits'],'visit_id');guards=idx(d['guards'],'id')
    if not guards or d['evidence_kind'] not in ('SYNTHETIC','OBSERVED','REPORTED') or not all(isinstance(d.get(k),str) and d[k].strip() for k in ('review_id','revision')):raise ValueError('review identity, regime and nonempty guards required')
    required=d['required_visits']
    if not isinstance(required,list) or not required or len(set(required))!=len(required) or set(required)!={t['visit_id'] for t in guards.values()}:raise ValueError('required visit omitted from guards or scope changed')
    # Distinct visits may not silently reuse an observation/event. Multiple guards of one visit are fine.
    used_ids=set();used_events=set()
    for v in vis.values():
        for k in v['matches']:
            oid,eid=k['observation_id'],k['event_id']
            if oid in used_ids or eid in used_events:raise ValueError('observation reused across visits or duplicate match')
            used_ids.add(oid);used_events.add(eid)
    results=[]
    for gid,t in guards.items():
        threshold=q(t['threshold']);rel=t['relation']
        if rel not in ('<=','>=') or not isinstance(t.get('configuration_id'),str) or not t['configuration_id'].strip():raise ValueError('unsupported relation or missing required configuration')
        r={'guard_id':gid,'visit_id':t['visit_id'],'station_id':t['station_id'],'configuration_id':t['configuration_id'],'quantity':t['quantity'],'unit':t['unit'],'relation':rel,'threshold':str(threshold),'status':'UNRESOLVED'}
        try:
            v=vis[t['visit_id']]
            if v['station_id']!=t['station_id'] or v['quantity']!=t['quantity'] or v['status']!='COVERED' or len(v['matches'])!=1:raise ValueError('required visit support not uniquely covered')
            match=v['matches'][0];z=mr[match['observation_id']]
            if not digest(match['record_sha256']) or z['record_sha256']!=match['record_sha256'] or z['event_id']!=match['event_id']:raise ValueError('receipts describe different records')
            if z['status']!='ADMITTED_CONDITIONAL' or z['configuration_id']!=t['configuration_id'] or z['quantity']!=t['quantity'] or z['unit']!=t['unit'] or z['evidence_kind']!=d['evidence_kind']:raise ValueError('measurement not admitted in target scope')
            lo,hi=map(q,z['interval'])
            if lo>hi:raise ValueError('inverted interval')
            r.update(observation_id=z['observation_id'],record_sha256=z['record_sha256'],interval=[str(lo),str(hi)])
            if rel=='<=':r['status']='SATISFIED_CONDITIONAL' if hi<=threshold else 'BREACH_CONDITIONAL' if lo>threshold else 'UNRESOLVED'
            else:r['status']='SATISFIED_CONDITIONAL' if lo>=threshold else 'BREACH_CONDITIONAL' if hi<threshold else 'UNRESOLVED'
            if r['status']=='UNRESOLVED':r['reason']='hard interval crosses guard'
        except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError) as e:r['reason']=str(e)
        results.append(r)
    state='REVIEW_PAUSE_PROPOSAL' if any(r['status']=='BREACH_CONDITIONAL' for r in results) else 'REINSPECT_REQUIRED' if any(r['status']=='UNRESOLVED' for r in results) else 'GUARDS_MET_IN_DECLARED_SCOPE'
    return {'review_id':d['review_id'],'revision':d['revision'],'cutoff':cut.isoformat(),'evidence_kind':d['evidence_kind'],'status':state,'guards':results,'authority':'NOT_GRANTED','scope':'Proposals under supplied guard meanings, records and hard-bound assumptions only. Not field verification, environmental safety, ecological causality or permission to intervene.'}

if __name__=='__main__':
    x=json.loads(Path(sys.argv[1]).read_text());print(json.dumps(review(x['review'],x['measurement_receipt'],x['coverage_receipt']),indent=2,sort_keys=True))
