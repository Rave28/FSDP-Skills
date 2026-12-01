"""Admit supplied point readings against a declared setup/calibration contract.
No physical authentication, statistical confidence, automatic recalibration or device calls.
"""
from datetime import datetime,timezone
from fractions import Fraction
import hashlib,json,sys
from pathlib import Path

def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def ts(x):
    if not isinstance(x,str):raise ValueError('timestamp string required')
    d=datetime.fromisoformat(x)
    if d.tzinfo is None:raise ValueError('timezone required')
    return d.astimezone(timezone.utc)
def exact(x):
    if type(x) not in (str,int):raise ValueError('exact number required')
    return Fraction(x)
def nonempty(x):return isinstance(x,str) and bool(x.strip())
def idx(rows,k):
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError('bounded list required')
    out={}
    for r in rows:
        v=r.get(k)
        if not nonempty(v) or v in out:raise ValueError('missing or duplicate '+k)
        out[v]=r
    return out

def admit(policy,calibrations,records,cutoff):
    cut=ts(cutoff);configs=idx(policy['configurations'],'id');cal=idx(calibrations,'id');rs=idx(records,'observation_id');idx(records,'event_id')
    if not configs or not all(nonempty(policy.get(k)) for k in ('policy_id','revision')):raise ValueError('policy identity/configuration required')
    for c in configs.values():
        if not isinstance(c['binding'],dict) or not c['binding'] or any(not nonempty(k) or not nonempty(v) for k,v in c['binding'].items()):raise ValueError('invalid setup binding')
        if not all(nonempty(c[k]) for k in ('quantity','unit')):raise ValueError('quantity/unit required')
        if type(c.get('max_setup_age_seconds')) is not int or c['max_setup_age_seconds']<0:raise ValueError('setup age limit required')
        e=c['required_error_terms']
        if not isinstance(e,list) or not e or any(not nonempty(x) for x in e) or len(set(e))!=len(e):raise ValueError('required hard error components')
    out=[]
    for oid,r in rs.items():
        item={'observation_id':oid,'event_id':r['event_id'],'record_sha256':sha(r),'evidence_kind':r.get('evidence_kind'),'quantity':r.get('quantity'),'unit':r.get('unit'),'configuration_id':r.get('configuration_id'),'calibration_id':r.get('calibration_id'),'status':'HELD'}
        try:
            obs,res,av=map(ts,(r['observed_at'],r['result_at'],r['available_at']))
            if not obs<=res<=av<=cut:raise ValueError('time order or unavailable observation')
            if not nonempty(r.get('source')) or r.get('evidence_kind') not in ('SYNTHETIC','OBSERVED','REPORTED'):raise ValueError('unresolved observation provenance')
            p=configs[r['configuration_id']];c=cal[r['calibration_id']]
            ck=r['setup_check']
            if not isinstance(ck,dict) or ck.get('status')!='PASS' or ck.get('binding')!=p['binding'] or ck.get('evidence_kind')!=r['evidence_kind'] or not nonempty(ck.get('source')):raise ValueError('setup inspection not established for current configuration')
            checked,known=ts(ck['checked_at']),ts(ck['available_at'])
            if not checked<=obs or not checked<=known<=cut or (obs-checked).total_seconds()>p['max_setup_age_seconds']:raise ValueError('setup inspection timing not admitted')
            if r['binding']!=p['binding'] or c['binding']!=p['binding']:raise ValueError('configuration/datum binding mismatch')
            if any(r[k]!=p[k] or c[k]!=p[k] for k in ('quantity','unit')):raise ValueError('quantity/unit mismatch')
            if c['status']!='ADMITTED' or c['evidence_kind']!=r['evidence_kind'] or not nonempty(c.get('source')):raise ValueError('calibration provenance/status mismatch')
            established,ca,start,end=map(ts,(c['established_at'],c['available_at'],c['valid_from'],c['valid_until']))
            if not (established<=start<end and established<=ca<=cut and start<=obs<end):raise ValueError('calibration validity or availability not established')
            if ('invalidated_at' in c)!=('invalidation_available_at' in c):raise ValueError('incomplete calibration invalidation')
            if 'invalidated_at' in c:
                invalid,known=ts(c['invalidated_at']),ts(c['invalidation_available_at'])
                if known<invalid or (known<=cut and invalid<=obs):raise ValueError('calibration invalidated at observation')
            lo,hi=map(exact,c['raw_range']);v=exact(r['reading']);scale,offset=map(exact,(c['scale'],c['offset']))
            if lo>hi or not lo<=v<=hi or scale<=0:raise ValueError('raw range or scale invalid')
            e=c['hard_errors']
            if not isinstance(e,dict) or not set(p['required_error_terms'])<=set(e) or any(not nonempty(k) for k in e):raise ValueError('hard-error terms missing')
            terms={k:exact(v) for k,v in e.items()}
            if any(v<0 for v in terms.values()):raise ValueError('negative hard-error radius')
            y=scale*v+offset;rad=sum(terms.values(),Fraction(0));item.update(status='ADMITTED_CONDITIONAL',interval=[str(y-rad),str(y+rad)],corrected_value=str(y),hard_radius=str(rad),calibration_sha256=sha(c),observed_at=obs.isoformat())
        except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError) as e:item['reason']=str(e)
        out.append(item)
    return {'policy_sha256':sha(policy),'calibration_set_sha256':sha(calibrations),'record_set_sha256':sha(records),'cutoff':cut.isoformat(),'records':out,'scope':'Conditional hard intervals for supplied records only; no authentication, correlation cancellation, field accuracy or safety claim.'}

if __name__=='__main__':
    x=json.loads(Path(sys.argv[1]).read_text());print(json.dumps(admit(x['policy'],x['calibrations'],x['records'],x['cutoff']),indent=2,sort_keys=True))
