#!/usr/bin/env python3
"""Review explicitly supplied rubric observations, never infer learner ability."""
import json,sys
from pathlib import Path

def req(ok,msg):
    if not ok:raise ValueError(msg)
def fields(d,keys):req(isinstance(d,dict) and set(d)==set(keys.split()),'invalid fields: '+keys)
def text(x):return isinstance(x,str) and bool(x.strip()) and len(x)<=1024
def integer(x,lo=0):return type(x) is int and lo<=x<=10**12
def labels(x,required=False):
    req(isinstance(x,list) and len(x)<=1000 and all(text(v) for v in x) and len(set(x))==len(x) and (not required or x),'invalid labels');return set(x)
def review(d):
    fields(d,'scope history_complete min_delay items events');req(d['scope'] in ('synthetic','supplied_observations') and type(d['history_complete']) is bool and integer(d['min_delay'],1),'scope/history/delay')
    items={};req(isinstance(d['items'],list) and 1<=len(d['items'])<=1000,'item list')
    for i in d['items']:
        fields(i,'id revision family target rubric_revision criteria allowed_supports');req(all(text(i[k]) for k in ('id','revision','family','target','rubric_revision')) and i['id'] not in items,'invalid/duplicate item');labels(i['criteria'],True);labels(i['allowed_supports']);items[i['id']]=i
    targets={}
    for i in items.values():
        contract=(i['rubric_revision'],frozenset(i['criteria']));req(i['target'] not in targets or targets[i['target']]==contract,'incompatible rubrics for common target; split target or explicitly reconcile criteria before review');targets[i['target']]=contract
    exposed=set();last=-1;instruction={};immediate={};out=[];req(isinstance(d['events'],list) and len(d['events'])<=10000,'event list')
    for idx,e in enumerate(d['events']):
        req(isinstance(e,dict) and integer(e.get('time')) and e['time']>=last,'events must be ordered');t=e['time'];last=t;k=e.get('kind')
        if k in ('instruction','exposure'):
            fields(e,'kind time families evidence_ref'+(' target' if k=='instruction' else ''));req(text(e['evidence_ref']),'evidence reference');exposed|=labels(e['families'])
            if k=='instruction':req(text(e['target']),'target');instruction[e['target']]=t
            continue
        req(k=='attempt','unknown event kind');fields(e,'kind time item revision rubric_revision phase response_ref supports results');req(text(e['item']) and e['item'] in items and e['phase'] in ('baseline','immediate','delayed'),'unknown item or phase');i=items[e['item']];s=labels(e['supports']);r=e['results'];req(isinstance(r,dict) and set(r)==set(i['criteria']) and all(x in ('PASS','FAIL','UNOBSERVED') for x in r.values()),'rubric criteria mismatch');req(text(e['revision']) and text(e['rubric_revision']) and isinstance(e['response_ref'],str),'invalid revision/response reference')
        target=i['target'];fam=i['family'];was_exposed=fam in exposed;exposed.add(fam)
        if e['revision']!=i['revision'] or e['rubric_revision']!=i['rubric_revision']:status='STALE_ITEM_OR_RUBRIC'
        elif not text(e['response_ref']):status='UNRESOLVED_RESPONSE'
        elif was_exposed:status='EXPOSED_FAMILY'
        elif s-set(i['allowed_supports']):status='UNAPPROVED_SUPPORT'
        elif not d['history_complete']:status='UNRESOLVED_HISTORY'
        elif e['phase']=='baseline' and target in instruction:status='BASELINE_ALREADY_TAUGHT'
        elif e['phase']!='baseline' and target not in instruction:status='INSTRUCTION_NOT_ESTABLISHED'
        elif 'FAIL' in r.values():status='FRESH_CRITERION_FAILURE'
        elif 'UNOBSERVED' in r.values():status='UNRESOLVED_CRITERIA'
        elif e['phase']=='baseline':status='BASELINE_IN_LEDGER'
        elif e['phase']=='immediate':status='INDEPENDENT_IN_LEDGER';immediate[target]=t
        elif target not in immediate or t-max(instruction[target],immediate[target])<d['min_delay']:status='DELAY_NOT_ESTABLISHED'
        else:status='DELAYED_IN_LEDGER'
        out.append({'event_index':idx,'time':t,'item':i['id'],'family':fam,'target':target,'phase':e['phase'],'status':status,'criterion_results':r,'response_ref':e['response_ref'],'supports':e['supports']})
    return {'scope':d['scope'],'history_complete_declared':d['history_complete'],'attempts':out,'exposed_families':sorted(exposed),'limits':'Checks supplied ordered event and rubric records only; no validation of identity, actual responses, rubric accuracy, family equivalence, access supports, complete history, actual learning or durable mastery.'}

def main():
    try:
        req(len(sys.argv)==2,'usage: transfer_evidence.py INPUT.json');p=Path(sys.argv[1]);req(p.stat().st_size<=4_000_000,'input too large');print(json.dumps(review(json.loads(p.read_text())),indent=2,ensure_ascii=False));return 0
    except (ValueError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
