#!/usr/bin/env python3
"""As-of projection of declared full-record revisions. No source admission or effects."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

MAX_ROWS=50000
MAX_BYTES=16_000_000


def need(ok,reason):
    if not ok: raise ValueError(reason)


def text(v): return isinstance(v,str) and bool(v.strip())
def integer(v): return type(v) is int
def sha(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()


def unique_text_list(v):
    return isinstance(v,list) and all(text(x) for x in v) and len(v)==len(set(v))


def validate(model):
    need(isinstance(model,dict) and set(model)=={'stream_id','time_basis','fields','expected_ids','window','observations'},'invalid ledger fields')
    need(text(model['stream_id']) and text(model['time_basis']),'missing stream or common time basis')
    need(unique_text_list(model['fields']) and model['fields'] and unique_text_list(model['expected_ids']),'invalid fields or expected IDs')
    w=model['window'];need(isinstance(w,list) and len(w)==2 and all(integer(t) for t in w) and w[0]<w[1],'invalid half-open event window')
    rows=model['observations'];need(isinstance(rows,list) and len(rows)<=MAX_ROWS and len(model['expected_ids'])<=MAX_ROWS,'invalid row count')
    ids=set()
    for r in rows:
        need(isinstance(r,dict) and set(r)=={'observation_id','record_id','revision','known_at','event_at','operation','values'},'invalid row fields')
        need(text(r['observation_id']) and text(r['record_id']) and integer(r['revision']) and r['revision']>0 and integer(r['known_at']),'invalid row identity or time')
        need(r['observation_id'] not in ids,'duplicate observation ID');ids.add(r['observation_id'])
        need(r['operation'] in ('UPSERT','RETRACT') and isinstance(r['values'],dict),'invalid operation or values')
        if r['operation']=='UPSERT':
            need(integer(r['event_at']) and r['event_at']<=r['known_at'],'invalid observed event time')
            need(set(r['values'])==set(model['fields']) and all(isinstance(v,str) for v in r['values'].values()),'full string-valued row required')
        else:need(r['event_at'] is None and not r['values'],'retraction must have null event and empty values')


def _snapshot(model,cutoff):
    need(integer(cutoff),'integer information cutoff required')
    metadata={k:model[k] for k in ('stream_id','time_basis','fields','expected_ids','window')}
    admitted=sorted((r for r in model['observations'] if r['known_at']<=cutoff),key=lambda r:(r['record_id'],r['revision'],r['observation_id']))
    by_key=defaultdict(list)
    for r in admitted: by_key[r['record_id']].append(r)
    records={};active=[]
    for key in sorted(set(model['expected_ids'])|set(by_key)):
        history=by_key[key]
        entry={'state':'NOT_OBSERVED','revision':None,'event_at':None,'values':None,'observation_ids':[r['observation_id'] for r in history], 'issues':[]}
        if history:
            revisions=defaultdict(list)
            for r in history:revisions[r['revision']].append(r)
            nums=sorted(revisions)
            if nums[0]!=1 or any(b!=a+1 for a,b in zip(nums,nums[1:])):entry['issues'].append('INCOMPLETE_REVISION_CHAIN')
            if any(len({sha({k:r[k] for k in ('operation','event_at','values')}) for r in rs})>1 for rs in revisions.values()):entry['issues'].append('CONFLICTING_REVISION')
            if nums[0]==1 and revisions[1][0]['operation']=='RETRACT':entry['issues'].append('RETRACTION_WITHOUT_ORIGINAL')
            if entry['issues']:entry['state']='UNRESOLVED'
            else:
                r=revisions[nums[-1]][0]
                entry.update(revision=r['revision'],event_at=r['event_at'],values=dict(r['values']) if r['operation']=='UPSERT' else None)
                if r['operation']=='RETRACT':entry['state']='RETRACTED'
                elif model['window'][0]<=r['event_at']<model['window'][1]:
                    entry['state']='ACTIVE';active.append({'record_id':key,'event_at':r['event_at'],'values':dict(r['values'])})
                else:entry['state']='OUTSIDE_WINDOW'
        # Includes every admitted record, not only the latest revision. A newly arriving
        # missing ancestor or duplicate changes provenance even when the value survives.
        entry['evidence_sha256']=sha(history)
        records[key]=entry
    return {'query':{**metadata,'as_of':cutoff},'admitted_sha256':sha(admitted),'admitted_count':len(admitted),'records':records,'active_rows':active,
            'status':'UNRESOLVED_RECORDS' if any(r['state']=='UNRESOLVED' for r in records.values()) else 'AS_OF_PROJECTION',
            'limits':'Declared single stream and full revisions only; no authentication, completeness, truth, domain aggregation or action authority.'}


def snapshot(model,cutoff):
    validate(model);return _snapshot(model,cutoff)


def semantic(r):
    if r is None:return None
    return {k:r[k] for k in ('state','event_at','values','issues')}


def compare(model,earlier,later):
    validate(model);need(integer(earlier) and integer(later) and earlier<=later,'invalid ordered cutoffs')
    old=_snapshot(model,earlier);new=_snapshot(model,later)
    semantic_changes=[];evidence_only=[];unchanged=[]
    for k in sorted(old['records'].keys()|new['records'].keys()):
        a=old['records'].get(k);b=new['records'].get(k)
        if semantic(a)!=semantic(b):semantic_changes.append(k)
        elif a!=b:evidence_only.append(k)
        else:unchanged.append(k)
    return {'earlier':old,'later':new,'semantic_changes':semantic_changes,'evidence_only_changes':evidence_only,'unchanged_records':unchanged,
            'limits':'Same declared ledger, window and expected population. Changes to cutoff or provenance can still affect consumers of unchanged values. No automatic effects.'}


def no_duplicates(pairs):
    out={}
    for k,v in pairs:need(k not in out,'duplicate JSON key');out[k]=v
    return out


def main():
    try:
        need(len(sys.argv) in (3,4),'usage: revision_projection.py LEDGER.json AS_OF [LATER_AS_OF]')
        with Path(sys.argv[1]).open('rb') as f: raw=f.read(MAX_BYTES+1)
        need(len(raw)<=MAX_BYTES,'input too large')
        def invalid_constant(_):raise ValueError('nonfinite JSON constant')
        m=json.loads(raw,object_pairs_hook=no_duplicates,parse_constant=invalid_constant)
        result=snapshot(m,int(sys.argv[2])) if len(sys.argv)==3 else compare(m,int(sys.argv[2]),int(sys.argv[3]))
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2

if __name__=='__main__':sys.exit(main())
