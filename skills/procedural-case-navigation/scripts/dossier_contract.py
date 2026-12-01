"""timed-dossier/v1 producer-owned local wire contract. No source authentication."""
import hashlib,json

SCHEMA='timed-dossier/v1'
STAGES={'PREPARING','ACK_UNKNOWN','FILED','DECIDED'}
STATES={'SUPPORTED','PLANNED','MISSING','UNVERIFIED','CONFLICTING','AWAITING_DECISION','NOT_APPLICABLE'}

def require(ok,msg):
    if not ok: raise ValueError(msg)
def fields(x,keys):
    require(isinstance(x,dict) and set(x)==set(keys.split()),'unexpected or missing fields: '+keys)
def name(x):return isinstance(x,str) and bool(x.strip())
def names(xs):return isinstance(xs,list) and all(name(x) for x in xs) and len(xs)==len(set(xs))
def time(x):return type(x) is int and x>=0
def interval(x):return isinstance(x,list) and len(x)==2 and all(time(t) for t in x) and x[0]<x[1]
def sha(x):return isinstance(x,str) and len(x)==64 and all(c in '0123456789abcdef' for c in x)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def seal(p):
    b={k:v for k,v in p.items() if k!='packet_sha256'};return dict(b,packet_sha256=digest(b))
def binding(b):
    fields(b,'case_id revision time_basis cutoff horizon input_sha256')
    require(all(name(b[k]) for k in ('case_id','revision','time_basis')) and time(b['cutoff']) and time(b['horizon']) and b['cutoff']<b['horizon'] and sha(b['input_sha256']),'invalid case binding')
def record(r):
    fields(r,'id role revision source state known_at valid after')
    require(all(name(r[k]) for k in ('id','role','revision','source')) and r['state'] in STATES and time(r['known_at']),'invalid evidence record')
    require(r['valid'] is None or interval(r['valid']),'invalid evidence validity')
    if r['state'] in ('SUPPORTED','PLANNED'):require(interval(r['valid']),'usable evidence needs explicit validity')
    require(name(r['after']) if r['state']=='PLANNED' else r['after'] is None,'only planned evidence has preparation dependency')

def packet_status(stage,options):
    if stage=='ACK_UNKNOWN':return 'VERIFY_SUBMISSION_STATUS'
    if stage!='PREPARING':return 'REVIEW_EXISTING_CASE'
    return 'ROUTES_AVAILABLE' if options else 'NO_ADMITTED_ROUTE'

def validate_packet(p):
    fields(p,'schema binding stage stage_source stage_known_at status uncovered_windows record_review options submission packet_sha256')
    require(p['schema']==SCHEMA and p['submission']=='NOT_PERFORMED' and sha(p['packet_sha256']) and p==seal(p),'invalid packet digest or schema')
    b=p['binding'];binding(b);lo,hi=b['cutoff'],b['horizon']
    require(p['stage'] in STAGES and name(p['stage_source']) and time(p['stage_known_at']) and p['stage_known_at']<=lo,'stage evidence not available at cutoff')
    options=p['options'];require(isinstance(options,list) and len(options)<=4096,'invalid options')
    require(p['status']==packet_status(p['stage'],options) and (p['stage']=='PREPARING' or not options),'stage/status inconsistency')
    gaps=p['uncovered_windows'];require(isinstance(gaps,list) and all(interval(w) and lo<=w[0]<w[1]<=hi for w in gaps),'invalid uncovered windows')
    require(gaps==sorted(gaps) and all(a[1]<=c[0] for a,c in zip(gaps,gaps[1:])),'overlapping uncovered windows')
    review=p['record_review'];require(isinstance(review,list) and len(review)<=32,'invalid evidence review')
    review_ids=set();review_by_id={};selected_registry={};rule_registry={}
    for r in review:
        fields(r,'id disposition');require(name(r['id']) and r['id'] not in review_ids and r['disposition'] in STATES|{'FUTURE_INFORMATION_EXCLUDED','EXPIRED_AT_CUTOFF','OBSERVED_SUPPORTED','CONDITIONAL_ACQUISITION'},'invalid reviewed record');review_ids.add(r['id']);review_by_id[r['id']]=r['disposition']
    seen=set()
    for o in options:
        fields(o,'option_id rule_revision rule_source rule_window rule_known_at window groups selected required_preparation evidence_status')
        oid=o['option_id'];require(sha(oid) and oid not in seen and digest({k:v for k,v in o.items() if k!='option_id'})==oid,'invalid option identity');seen.add(oid)
        require(name(o['rule_revision']) and name(o['rule_source']) and interval(o['rule_window']) and time(o['rule_known_at']) and o['rule_known_at']<=lo,'invalid rule binding')
        rule_identity=[o['rule_source'],o['rule_window'],o['rule_known_at']];require(rule_registry.setdefault(o['rule_revision'],rule_identity)==rule_identity,'inconsistent rule revision across options')
        w=o['window'];rw=o['rule_window'];require(interval(w) and max(lo,rw[0])<=w[0]<w[1]<=min(hi,rw[1]) and not any(max(w[0],g[0])<min(w[1],g[1]) for g in gaps),'invalid route window')
        rs=o['selected'];require(isinstance(rs,list) and 0<len(rs)<=32,'invalid selected records')
        ids=set();roles=set();prep=set(); starts=[lo,rw[0]]; ends=[hi,rw[1]]
        for r in rs:
            record(r);require(r['id'] not in ids and r['role'] not in roles and r['known_at']<=lo and r['state'] in ('SUPPORTED','PLANNED'),'invalid selected evidence')
            require(review_by_id.get(r['id'])==('CONDITIONAL_ACQUISITION' if r['state']=='PLANNED' else 'OBSERVED_SUPPORTED'),'selected record contradicts evidence review')
            require(selected_registry.setdefault(r['id'],r)==r,'inconsistent selected record across options')
            ids.add(r['id']);roles.add(r['role']);starts.append(r['valid'][0]);ends.append(r['valid'][1]);
            if r['after'] is not None:prep.add(r['after'])
        require(w==[max(starts),min(ends)],'route must represent exact joint validity interval')
        require(o['required_preparation']==sorted(prep) and o['evidence_status']==('CONDITIONAL_ACQUISITION' if prep else 'OBSERVED_EVIDENCE'),'inconsistent preparation or evidence status')
        groups=o['groups'];require(isinstance(groups,list) and 0<len(groups)<=8,'invalid group witness')
        gids=set();used=set()
        for g in groups:
            fields(g,'id records');require(name(g['id']) and g['id'] not in gids and names(g['records']) and bool(g['records']) and set(g['records'])<=ids,'invalid group record binding');gids.add(g['id']);used.update(g['records'])
        require(used==ids,'unused selected record')
    return p
