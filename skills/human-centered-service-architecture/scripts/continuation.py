"""Read-only case-bound next-action projection over admitted service/effect states.
Recovered from the reader-exposed v1.3 contract; no real actions or authentication.
"""
from pathlib import Path
import json, sys

def require(condition, message):
    if not condition: raise ValueError(message)
def text(x):
    require(isinstance(x,str) and 0<len(x.strip())<=512,'invalid identifier or binding');return x
def ids(x):
    require(isinstance(x,list) and len(x)<=200,'invalid bounded list');s={text(v) for v in x};require(len(s)==len(x),'duplicate list member');return s
def shape(d,keys,label):
    require(isinstance(d,dict) and set(d)==set(keys.split()),'invalid '+label)

def plan(data):
    shape(data,'intent case observation effects history_complete access','input')
    i,c,obs,effects,access=(data[k] for k in ('intent','case','observation','effects','access'))
    shape(i,'case_id revision effect_key payload required_fields','intent')
    case_id,revision,effect_key,payload=(text(i[k]) for k in ('case_id','revision','effect_key','payload'));required=ids(i['required_fields'])
    require(isinstance(c,dict),'case record required')
    if (c.get('id'),c.get('revision'))!=(case_id,revision):return {'status':'SCOPE_CONFLICT','actions':[],'authority':'NOT_GRANTED'}
    owner,channel=text(c['owner']),text(c['channel']);require(type(c['epoch']) is int and c['epoch']>=0,'invalid epoch')
    require(c['status'] in ('OPEN','COMPLETED_IN_MODEL'),'unsupported case status');completed=c['status']=='COMPLETED_IN_MODEL'
    visible,stored,case_channels=(ids(c[k]) for k in ('owner_visible','fields','channels'));require(visible<=stored and channel in case_channels,'inconsistent case context')
    shape(obs,'case_id revision ready','field observation');text(obs['case_id']);text(obs['revision']);declared_ready=ids(obs['ready'])
    obs_current=(obs['case_id'],obs['revision'])==(case_id,revision)
    if obs_current:require(declared_ready<=stored,'ready field absent from admitted case')
    ready=(declared_ready&visible&required) if obs_current else set();missing=(required&visible)-ready;outside_count=len(required-visible);context_ready=ready==required
    require(type(data['history_complete']) is bool,'explicit history coverage required')
    require(isinstance(effects,dict) and set(effects)<={effect_key},'effect projection must use independent logical key')
    e=effects.get(effect_key);state,binding='NO_RECORD','NO_RECORD';revisions=set()
    if effect_key in effects:
        require(isinstance(e,dict),'invalid effect record');state=e['state'];require(state in ('PREPARED','IN_FLIGHT','UNCERTAIN','APPLIED','ABSENT'),'unsupported effect state')
        text(e['revision']);text(e['payload']);require(type(e['idempotency_verified']) is bool,'idempotency status required')
        revisions=ids(e['seen_revisions']);require(e['revision'] in revisions,'current effect revision missing from history')
        binding='OTHER_REVISION' if e['revision']!=revision else 'MATCH' if e['payload']==payload else 'PAYLOAD_CONFLICT'
    shape(access,'available roles handoff_candidates pending','access');available=ids(access['available']);roles=access['roles']
    require(isinstance(roles,dict) and 1<=len(roles)<=50 and owner in roles,'owner access record required')
    for name,role in roles.items():
        text(name);shape(role,'channels operations','role access');ids(role['channels']);require(ids(role['operations'])<={'lookup','submit','recover'},'unsupported access operation')
    candidates=access['handoff_candidates'];require(isinstance(candidates,list) and len(candidates)<=50,'handoff candidate list');alternatives=[];seen=set()
    for candidate in candidates:
        shape(candidate,'role channel','handoff candidate');who,where=text(candidate['role']),text(candidate['channel']);require(who in roles and (who,where) not in seen,'invalid or repeated candidate');seen.add((who,where))
        if who!=owner and where in available&case_channels&set(roles[who]['channels']):alternatives.append((who,where))
    assigned_available=channel in available and channel in roles[owner]['channels'];ops=set(roles[owner]['operations']) if assigned_available else set();actions=[]
    def add(kind,**fields):actions.append({'action':kind,**fields})
    def local(kind,operation):
        if operation in ops:add(kind,channel=channel)
    def draft(kind):
        if context_ready:local(kind,'submit')
        else:
            if missing and 'recover' in ops:add('RECOVER_CONTEXT',channel=channel)
            if outside_count or (missing and 'recover' not in ops):add('REVIEW_CONTEXT_ACCESS')
    coverage=data['history_complete'];unresolved=(not coverage or state in ('UNCERTAIN','IN_FLIGHT') or binding=='PAYLOAD_CONFLICT' or (binding=='OTHER_REVISION' and revision in revisions))
    if completed:
        add('SHOW_COMPLETION')
        if unresolved:local('LOOKUP_STATUS','lookup')
    elif unresolved:
        local('LOOKUP_STATUS','lookup')
        if coverage and state=='UNCERTAIN' and binding=='MATCH' and e['idempotency_verified'] and context_ready:local('RETRY_SAME','submit')
    elif state=='APPLIED':add('SHOW_RECEIPT' if binding=='MATCH' else 'REVIEW_AMENDMENT')
    elif state=='NO_RECORD':draft('PREPARE')
    elif binding=='OTHER_REVISION':draft('REPREPARE')
    else:draft('SUBMIT')
    pending=access['pending']
    if pending is not None:
        shape(pending,'case sender receiver revision epoch channel status transfer','pending transfer');text(pending['transfer']);text(pending['receiver']);text(pending['channel'])
        matched=(pending['case'],pending['sender'],pending['revision'],pending['epoch'],pending['status'])==(case_id,owner,revision,c['epoch'],'OFFERED')
        matched=matched and type(pending['epoch']) is int and pending['receiver'] in roles and pending['receiver']!=owner
        matched=matched and pending['channel'] in case_channels and pending['channel'] in roles[pending['receiver']]['channels']
        if not completed:
            if matched and pending['channel'] in available:add('WAIT_HANDOFF',receiver=pending['receiver'],channel=pending['channel'])
            else:add('REVIEW_HANDOFF')
    elif not completed and (state!='APPLIED' or binding!='MATCH' or not coverage or not assigned_available):
        for who,where in alternatives:add('REQUEST_HANDOFF',receiver=who,channel=where)
    if not actions:add('WAIT_CHANNEL' if not assigned_available else 'REVIEW_WITH_OWNER')
    return {'status':'CONDITIONAL_PLAN','case_id':case_id,'revision':revision,'owner':owner,'epoch':c['epoch'],'assigned_channel':channel,'service_status':c['status'],'submission_status':state,'submission_binding':binding,'history_complete':coverage,'context_observation_current':obs_current,'context_ready':context_ready,'ready_required':sorted(ready),'missing_visible_required':sorted(missing),'outside_view_count':outside_count,'actions':actions,'authority':'NOT_GRANTED','scope':'Declared current case and scoped effect observations; no authenticated action, access, capacity acceptance or real completion.'}

def load(path):
    def unique(pairs):
        d=dict(pairs);require(len(d)==len(pairs),'duplicate JSON member');return d
    with Path(path).open('rb') as f:data=f.read(1000001)
    require(len(data)<=1000000,'input too large');return json.loads(data,object_pairs_hook=unique)
if __name__=='__main__':
    try:print(json.dumps(plan(load(sys.argv[1])),indent=2,ensure_ascii=False))
    except (ValueError,KeyError,TypeError,IndexError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e),'authority':'NOT_GRANTED'}));sys.exit(2)
