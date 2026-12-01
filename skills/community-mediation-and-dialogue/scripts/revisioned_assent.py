"""Revision- and scope-bound declared responses; no inferred or real consent."""
import hashlib,json,sys
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def ident(x):
    require(isinstance(x,str) and 0<len(x.strip())<=1000,'invalid identifier or text');return x
def distinct(xs):
    require(isinstance(xs,list) and 1<=len(xs)<=100,'identifier list');s={ident(x) for x in xs};require(len(s)==len(xs),'duplicate identifier');return s

def run(d):
    parties=distinct(d['parties']);guards=distinct(d['protected_conditions']);authority=ident(d['authority_role']);versions={};used=set();grants={};responses={};direct={};withdrawn=set();history=[];ignored=[];auth={};authority_history=[];revocations=[];p=d['participation']
    require(isinstance(p,dict) and set(p)==parties and all(v in ('voluntary','unknown','withdrawn') for v in p.values()),'participation coverage')
    withdrawn.update(k for k,v in p.items() if v=='withdrawn')
    require(isinstance(d['versions'],list) and 1<=len(d['versions'])<=50,'versions')
    for v in d['versions']:
        k=ident(v['id']);require(k not in versions,'duplicate revision');ident(v['scope']);ident(v['proposal']);require(set(v['guards'])==guards and all(x in ('pass','fail','unknown') for x in v['guards'].values()),'guard coverage');versions[k]=v
    current=d['current'];require(current in versions,'unknown current version')
    def evidence(e):
        key=ident(e['evidence']);require(key not in used,'duplicate evidence ID');used.add(key)
    def key(e):return (e['party'],e['revision'],e['scope'])
    require(isinstance(d['delegations'],list) and len(d['delegations'])<=200,'delegations')
    for g in d['delegations']:
        evidence(g);k=key(g);require(k[0] in parties and k[1] in versions and k[2]==versions[k[1]]['scope'],'delegation scope');require(k not in grants,'ambiguous delegation');a=ident(g['actor']);require(a!=k[0],'self delegation');grants[k]=a
    require(isinstance(d['records'],list) and len(d['records'])<=1000,'records')
    for e in d['records']:
        evidence(e);op=e['op'];actor=ident(e['actor']);v=e['revision'];require(op in ('response','revoke','authority') and v in versions,'invalid event or revision')
        if e['scope']!=versions[v]['scope']:ignored.append({'evidence':e['evidence'],'reason':'WRONG_SCOPE'});continue
        if op=='authority':
            require(e['decision'] in ('approve','deny','pending'),'authority decision')
            if actor!=authority:ignored.append({'evidence':e['evidence'],'reason':'WRONG_AUTHORITY'});continue
            auth[v]=e['decision'];authority_history.append(dict(e));continue
        subject=e['party'];require(subject in parties,'unknown party');k=key(e)
        if op=='revoke':
            if actor!=subject:ignored.append({'evidence':e['evidence'],'reason':'WRONG_REVOKER'});continue
            grants.pop(k,None);responses.pop(k,None);revocations.append(dict(e));continue
        decision=e['decision'];require(decision in ('accept','reject','withdraw','unknown'),'decision')
        if subject in withdrawn:ignored.append({'evidence':e['evidence'],'reason':'PARTICIPATION_WITHDRAWN'});continue
        if actor==subject:
            if decision=='withdraw':withdrawn.add(subject)
            direct[k]=decision
        elif grants.get(k)==actor and decision!='withdraw' and k not in direct:
            responses[k]=decision
        else:ignored.append({'evidence':e['evidence'],'reason':'REPRESENTATION_NOT_ADMITTED_OR_DIRECT_RESPONSE_CONTROLS'});continue
        history.append({'party':subject,'revision':v,'scope':e['scope'],'decision':decision,'evidence':e['evidence'],'actor':actor})
    v=versions[current];scope=v['scope'];r={}
    for subject in sorted(parties):
        k=(subject,current,scope);r[subject]='withdraw' if subject in withdrawn else direct.get(k,responses.get(k,'unknown'))
    a=auth.get(current,'pending')
    if 'fail' in v['guards'].values():status='REJECT_PROTECTED_CONDITION'
    elif any(x in ('reject','withdraw') for x in r.values()):status='NO_UNANIMOUS_ASSENT'
    elif a=='deny':status='AUTHORITY_DENIED'
    elif any(x!='pass' for x in v['guards'].values()) or any(r[x]!='accept' or p[x]!='voluntary' for x in parties):status='UNRESOLVED'
    elif a!='approve':status='ASSENT_AUTHORITY_PENDING'
    else:status='PROVISIONALLY_ELIGIBLE_IN_MODEL'
    return {'status':status,'current':current,'scope':scope,'proposal_digest':hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'authority':a,'responses':r,'prior_dissent':[e for e in history if e['revision']!=current and e['decision'] in ('reject','withdraw')],'response_history':history,'authority_history':authority_history,'revocations':revocations,'ignored':ignored,'withdrawn':sorted(withdrawn),'limits':'Declared voluntary participation, representation, guards and authority only. No authentication, actual consent or authority; no deployment.'}
if __name__=='__main__':
    try:
        def pairs(p):
            d=dict(p);require(len(d)==len(p),'duplicate JSON key');return d
        with Path(sys.argv[1]).open('rb') as f:b=f.read(2_000_001)
        require(len(b)<=2_000_000,'input too large');print(json.dumps(run(json.loads(b,object_pairs_hook=pairs)),indent=2))
    except (ValueError,KeyError,TypeError,IndexError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
