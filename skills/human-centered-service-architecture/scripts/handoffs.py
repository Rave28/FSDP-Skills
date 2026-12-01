"""Serialized institutional handoff design replay; supplied assertions only."""
import json,sys
from copy import deepcopy
from pathlib import Path

def require(ok,msg):
    if not ok: raise ValueError(msg)
def ident(x):
    require(isinstance(x,str) and 0<len(x.strip())<=160,'invalid identifier');return x
def ids(x):
    require(isinstance(x,list) and len(x)<=100,'invalid identifier list')
    s={ident(v) for v in x};require(len(s)==len(x),'duplicate identifier');return s
def read_json(path):
    def pairs(p):
        d=dict(p);require(len(d)==len(p),'duplicate JSON key');return d
    with Path(path).open('rb') as f: b=f.read(2_000_001)
    require(len(b)<=2_000_000,'input too large')
    return json.loads(b,object_pairs_hook=pairs)

def run(data):
    d=deepcopy(data);roles=d['roles'];raw=d['cases'];events=d['events']
    require(isinstance(roles,dict) and 1<=len(roles)<=30,'roles')
    require(isinstance(raw,list) and 1<=len(raw)<=100,'cases')
    require(isinstance(events,list) and len(events)<=1000,'events')
    for name,r in roles.items():
        ident(name);require(type(r['capacity']) is int and 0<=r['capacity']<=100,'capacity')
        ids(r['channels']);require(ids(r['required'])<=ids(r['allowed']),'role required outside allowed fields')
    cases={};transfers={};pending={};used=set();trace=[];rev_history={}
    def validate_disclosure(c):
        g=c['disclosure'];require(isinstance(g,dict) and set(g)<=set(roles),'disclosure destinations')
        for role,fields in g.items():require(ids(fields)<=ids(c['fields']),'disclosure of unavailable field')
    for c in raw:
        k=ident(c['id']);require(k not in cases,'duplicate case')
        require(c['owner'] in roles and c['verifier'] in roles and c['owner']!=c['verifier'],'invalid owner/verifier')
        require(c['channel'] in ids(c['channels']) and c['channel'] in roles[c['owner']]['channels'],'initial channel')
        ident(c['revision']);ids(c['fields']);validate_disclosure(c)
        require(ids(c['fields'])<=set(roles[c['owner']]['allowed']),'initial visible fields exceed role allowance')
        c.update(epoch=0,status='OPEN',owner_visible=sorted(c['fields']));cases[k]=c;rev_history[k]={c['revision']}
    def load(role): return sum(c['owner']==role and c['status']=='OPEN' for c in cases.values())
    require(all(load(r)<=roles[r]['capacity'] for r in roles),'initial capacity exceeded')
    def invalidate(k):
        if k in pending:transfers[pending.pop(k)]['status']='STALE_TRANSFER'
    def apply(e):
        k=ident(e['case']);actor=ident(e['actor']);op=e['op'];require(k in cases and actor in roles,'unknown case or actor')
        c=cases[k]
        require(op in ('offer','accept','decline','withdraw','revise','verify'),'unknown operation')
        if op in ('accept','decline','verify'):
            ev=ident(e['evidence'])
            if ev in used:return 'DUPLICATE_EVIDENCE'
            used.add(ev)
        if c['status']!='OPEN':return 'ALREADY_COMPLETED'
        if op=='offer':
            tid=ident(e['transfer']);receiver=ident(e['receiver']);require(receiver in roles,'unknown receiver')
            if actor!=c['owner'] or actor==receiver or receiver==c['verifier']:return 'NOT_ADMITTED_ACTOR'
            if e['revision']!=c['revision']:return 'STALE_TRANSFER'
            if tid in transfers:return 'TRANSFER_ID_USED'
            if k in pending:return 'PENDING_TRANSFER'
            if e['channel'] not in c['channels'] or e['channel'] not in roles[receiver]['channels']:return 'CHANNEL_UNAVAILABLE'
            fields=ids(e['fields'])
            if not fields<=set(c['owner_visible']) & set(c['fields']) & set(c['disclosure'].get(receiver,[])) & set(roles[receiver]['allowed']):return 'NOT_ADMITTED_FIELDS'
            if not set(roles[receiver]['required'])<=fields:return 'WAIT_CONTEXT'
            transfers[tid]={'case':k,'sender':actor,'receiver':receiver,'revision':c['revision'],'epoch':c['epoch'],'channel':e['channel'],'fields':sorted(fields),'status':'OFFERED'}
            pending[k]=tid;return 'OFFERED_NOT_TRANSFERRED'
        if op in ('accept','decline','withdraw'):
            tid=ident(e['transfer']);t=transfers.get(tid)
            if not t or t['case']!=k or pending.get(k)!=tid or t['revision']!=c['revision'] or t['epoch']!=c['epoch'] or e['revision']!=c['revision']:return 'STALE_TRANSFER'
            if actor!=(t['sender'] if op=='withdraw' else t['receiver']):return 'NOT_ADMITTED_ACTOR'
            if op=='accept':
                if load(actor)>=roles[actor]['capacity']:return 'WAIT_CAPACITY'
                c.update(owner=actor,channel=t['channel'],epoch=c['epoch']+1,owner_visible=t['fields'][:]);t.update(status='ACCEPTED',evidence=e['evidence']);pending.pop(k);return 'ACCEPTED'
            t['status']='DECLINED' if op=='decline' else 'WITHDRAWN';pending.pop(k);return t['status']
        if op=='revise':
            if actor!=c['owner']:return 'NOT_ADMITTED_ACTOR'
            rev=ident(e['revision']);require(rev not in rev_history[k],'revision reused')
            require(ids(e['fields'])<=set(roles[actor]['allowed']),'revision fields exceed role allowance');new=dict(c,revision=rev,fields=e['fields'],disclosure=e.get('disclosure',{}));validate_disclosure(new)
            invalidate(k);rev_history[k].add(rev);c.update(revision=rev,fields=new['fields'],disclosure=new['disclosure'],epoch=c['epoch']+1,owner_visible=sorted(new['fields']));return 'REVISED_OLD_OFFER_INVALIDATED'
        if actor!=c['verifier'] or actor==c['owner']:return 'NOT_ADMITTED_ACTOR'
        if e['revision']!=c['revision'] or e['owner']!=c['owner'] or type(e['epoch']) is not int or e['epoch']!=c['epoch']:return 'STALE_OUTCOME'
        require(type(e['target_met']) is bool,'explicit outcome required')
        c['last_outcome_evidence']=e['evidence']
        if not e['target_met']:return 'OUTCOME_NOT_MET_OWNER_RETAINED'
        invalidate(k);c['status']='COMPLETED_IN_MODEL';return 'COMPLETED_IN_MODEL'
    for e in events:
        result=apply(e);k=e['case'];trace.append({'op':e['op'],'case':k,'status':result,'owner':cases[k]['owner'],'epoch':cases[k]['epoch'],'pending':pending.get(k),'loads':{r:load(r) for r in roles}})
        require(all(load(r)<=roles[r]['capacity'] for r in roles),'capacity invariant violated')
    return {'cases':cases,'transfers':transfers,'trace':trace,'scope':'Supplied serialized role, permission, capacity and evidence model only; no real service, consent, disclosure, authentication, or concurrency guarantee.'}
if __name__=='__main__':
    try: print(json.dumps(run(read_json(sys.argv[1])),indent=2))
    except (ValueError,KeyError,TypeError,IndexError,OSError) as e: print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
