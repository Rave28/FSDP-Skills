"""Pure comparison of supplied pending action, current evidence and approval binding."""
import hashlib,json,re,sys
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def valid_json(v):
    if v is None or type(v) in (str,int,bool):return True
    if isinstance(v,list):return all(valid_json(x) for x in v)
    if isinstance(v,dict):return all(type(k) is str and valid_json(x) for k,x in v.items())
    return False

def digest(v):
    require(valid_json(v),'use finite typed JSON without float/decimal ambiguity')
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()

def evaluate(cfg):
    p,c=cfg['pending'],cfg['current'];approval=cfg['approval'];cap=cfg['capability'];now=cfg['now'];facts=cfg['facts_current'];state=cfg['effect_state']
    fields={'call_id','host','account','tool','resource','operation','args','facts','expires'}
    for a in (p,c):
        require(isinstance(a,dict) and set(a)==fields,'invalid proposal fields')
        require(all(isinstance(a[k],str) and a[k].strip() for k in fields-{'args','facts','expires'}),'invalid action identity')
        require(isinstance(a['args'],dict) and isinstance(a['facts'],dict) and type(a['expires']) is int and a['expires']>=0,'invalid payload, facts or expiry')
    require(type(now) is int and now>=0,'invalid current time')
    require(isinstance(approval,dict) and set(approval)=={'status','digest'} and approval['status'] in ('approved','revoked','denied','unknown'),'invalid approval observation')
    require(isinstance(approval['digest'],str) and re.fullmatch('[0-9a-f]{64}',approval['digest']) is not None,'invalid approval digest')
    require(isinstance(cap,dict) and set(cap)=={'exposed','authenticated','permitted'} and all(x is None or type(x) is bool for x in cap.values()),'invalid capability observation')
    require(facts is None or type(facts) is bool,'invalid freshness observation')
    require(state in ('not_attempted','absent','absent_quiescent','in_flight','uncertain','applied'),'invalid effect observation')
    pd,cd=digest(p),digest(c)
    reasons=[];ed=cfg.get('effect_digest')
    require(ed is None or isinstance(ed,str) and re.fullmatch('[0-9a-f]{64}',ed) is not None,'invalid effect digest')
    if ed!=pd:reasons.append('EFFECT_BINDING_UNRESOLVED')
    elif state=='applied':reasons.append('ALREADY_APPLIED')
    elif state in ('absent','in_flight','uncertain'):reasons.append('RECONCILE_EFFECT')
    if pd!=cd:reasons.append('STALE_PROPOSAL')
    if now>=p['expires'] or now>=c['expires']:reasons.append('EXPIRED_PROPOSAL')
    # Attempt identity is independently supplied by the receiving context.
    # Historical effect evidence remains bound to the logical pending action.
    if 'attempt_id' in cfg or 'observation_binding' in cfg:
        attempt=cfg.get('attempt_id'); binding=cfg.get('observation_binding')
        require(type(attempt) is str and bool(attempt.strip()),'invalid expected attempt identity')
        if binding is not None:
            require(isinstance(binding,dict) and set(binding)=={'attempt_id','current_digest'},'invalid observation binding')
            require(type(binding['attempt_id']) is str and bool(binding['attempt_id'].strip()),'invalid observed attempt identity')
            require(type(binding['current_digest']) is str and re.fullmatch('[0-9a-f]{64}',binding['current_digest']) is not None,'invalid observation digest')
        if binding != {'attempt_id':attempt,'current_digest':cd}:
            reasons.append('REFRESH_CURRENT_OBSERVATIONS')
    if facts is not True:reasons.append('REVALIDATE_FACTS')
    if cap['exposed'] is False:reasons.append('TOOL_UNAVAILABLE')
    if cap['authenticated'] is False:reasons.append('CONNECT_OR_AUTH_REQUIRED')
    if cap['permitted'] is False:reasons.append('HOST_PERMISSION_BLOCKED')
    if any(v is None for v in cap.values()):reasons.append('UNRESOLVED')
    if approval['status']!='approved' or approval['digest']!=pd:reasons.append('SPECIFIC_APPROVAL_REQUIRED')
    return {'status':reasons[0] if reasons else 'READY_FOR_HOST_PREFLIGHT','all_blockers':reasons,'pending_digest':pd,'current_digest':cd,'effect_state':state,'effect_binding_matches':ed==pd,'execution':'NOT_EXECUTED','limits':'Equality and supplied observations only. No authentication, approval issuance, atomic conditional commit, provider status, idempotency or actual execution. Effect state must be independently bound to this exact pending logical effect.'}

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: action_binding.py MODEL.json')
    print(json.dumps(evaluate(json.loads(Path(sys.argv[1]).read_text())),indent=2))
