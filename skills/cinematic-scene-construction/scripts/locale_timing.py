#!/usr/bin/env python3
"""Earliest fixed-order cue schedule under declared upper durations and windows."""
import json,re,sys
from pathlib import Path


def need(ok,msg):
    if not ok: raise ValueError(msg)

def integer(x): return type(x) is int and x>=0

def name(x): return isinstance(x,str) and bool(x.strip()) and len(x)<=256


def schedule(data):
    need(isinstance(data,dict) and set(data)=={'duration_ms','min_gap_ms','locale','cues'},'invalid timing contract')
    total=data['duration_ms']; gap=data['min_gap_ms']; cues=data['cues']; locale=data['locale']
    need(integer(total) and total>0 and integer(gap) and gap<=total and name(locale),'invalid timeline')
    need(isinstance(cues,list) and 0<len(cues)<=1000,'invalid cue list')
    ids=set(); unknown=[]
    for c in cues:
        need(isinstance(c,dict) and set(c)=={'id','claim_ids','earliest_ms','latest_end_ms','duration_upper_ms','basis'},'invalid cue fields')
        k=c['id']; need(name(k) and k not in ids,'duplicate/invalid cue');ids.add(k)
        claims=c['claim_ids'];need(isinstance(claims,list) and all(name(x) for x in claims) and len(set(claims))==len(claims),'invalid claim IDs')
        a,b,d,base=(c[x] for x in ('earliest_ms','latest_end_ms','duration_upper_ms','basis'))
        need(integer(a) and integer(b) and a<b<=total,'invalid cue window')
        need(base in ('measured','bounded_estimate','unmeasured'),'invalid duration basis')
        if d is None:
            need(base=='unmeasured','missing duration must be unmeasured');unknown.append(k)
        else: need(integer(d) and d>0 and base!='unmeasured','invalid duration bound')
    limits='Only declared fixed order, independent allowed windows, shared track gap and upper durations. No text translation, reading speed, audio measurement, sync/render check, visual timing or audience reception.'
    if unknown: return {'status':'UNRESOLVED_DURATION','locale':locale,'unknown_cues':unknown,'limits':limits}
    out=[]; prev=None
    for c in cues:
        start=max(c['earliest_ms'],0 if prev is None else prev+gap);end=start+c['duration_upper_ms']
        if end>c['latest_end_ms']:
            return {'status':'INFEASIBLE_FIXED_ORDER','locale':locale,'prefix':out,'obstruction':{'cue':c['id'],'earliest_end_ms':end,'latest_end_ms':c['latest_end_ms'],'shortfall_ms':end-c['latest_end_ms']},'limits':limits}
        out.append({'id':c['id'],'claim_ids':c['claim_ids'],'start_ms':start,'end_ms':end,'basis':c['basis']});prev=end
    return {'status':'MEASURED_DURATION_FIT' if all(c['basis']=='measured' for c in cues) else 'CONDITIONAL_FIT','locale':locale,'schedule':out,'limits':limits}


def main():
    try:
        need(len(sys.argv)==2,'usage: locale_timing.py INPUT.json')
        with Path(sys.argv[1]).open('rb') as f: raw=f.read(2_000_001)
        need(len(raw)<=2_000_000,'input too large')
        print(json.dumps(schedule(json.loads(raw)),indent=2));return 0
    except (ValueError,TypeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
