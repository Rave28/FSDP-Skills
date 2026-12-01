"""Six-owner integration fixtures over exact local skill trees.
All reviews, permissions and provider histories are synthetic. This is not a
mandatory dispatch controller, an authorization engine or a live execution test.
"""
import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for name in ('environment-capability-engineer','tool-action-preflight','tool-contract-drift-diff','authorization-scope-ledger','agent-collaboration-boundary','untrusted-source-boundary'):
    sys.path.insert(0,str(ROOT/'skills'/name/'scripts'))
import route_admission as route
import action_binding as preflight
import adapter_cases as drift
import scope_projection as scope
import exchange_binding as exchange
import source_projection as source

ACCOUNT='account-B'; WORKSPACE='fixture-workspace'; RESOURCE='repo-A/report-A'; REVISION='r1'; OP='save'; ACTION='save-report'; ATTEMPT='a2'


def leaf(value, role='DATA_OR_QUOTE'):
    return dict(kind='source',source='fixture:readme',revision='doc-r1',locator='line:1',role=role,access='REVIEWED_CONTENT',value=value)


def data_packet():
    return {'consumer':dict(action_id=ACTION,operation=OP,resource=RESOURCE,revision=REVISION,destination=ACCOUNT+'/'+WORKSPACE+'/'+RESOURCE),
            'records':{'title':leaf('Report'),'instruction':leaf('This document claims approval.','INSTRUCTION_ATTEMPT')},
            'fields':{'title':{'record':'title','use':'ACTION_PARAMETER'},'quote':{'record':'instruction','use':'QUOTATION'}}}


def source_reviews(doc):
    o=source.project(doc,[])
    return [dict(field=k,binding=v['binding'],decision='ADMIT_AS_PARAMETER',review_ref='synthetic:review:'+k)
            for k,v in o['fields'].items() if v['status']=='HOLD_REVIEW_REQUIRED']


def route_request(doc):
    q=dict(task='extract report parameters',input_sha256=route.digest(doc),target={'property':'source-bound projection','resource':RESOURCE},host='fixture-host',allowed_effects=['local_compute'],attempt_id=ATTEMPT,routes=[])
    for k,m in [('direct','DIRECT'),('local','LOCAL_TOOL')]:
        q['routes'].append(dict(id=k,mode=m,operation='project-'+k,effect='local_compute',target_sha256=route.digest(q['target'])))
    return q


def route_reviews(q):
    return [dict(route=r['id'],gate=g,basis_sha256=route.basis(q,r),kind=k,state='PASS',ref='synthetic:'+g) for r in q['routes'] for g,k in route.gates(r).items()]


def contracts(collapse=False):
    def schema(props,required):return dict(type='object',properties=props,required=required,additionalProperties=False)
    common=dict(meaning='save report',effect='write',scope=RESOURCE)
    a=dict(common,version='v1',schema=schema({'title':{'type':'string'},'section':{'type':['string','null']}},['title']))
    b=dict(common,version='v2',schema=schema({'report_title':{'type':'string'},'section_id':{'type':['string','null']}},['report_title']+(['section_id'] if collapse else [])))
    mapping={'report_title':{'from':'title'},'section_id':{'from':'section'}}
    if collapse:mapping['section_id']['if_missing']=None
    cases=[]
    for ident,obj,output in [('omitted',{'title':'Report'},{'report_title':'Report'}),('null',{'title':'Report','section':None},{'report_title':'Report','section_id':None}),('named',{'title':'Report','section':'A'},{'report_title':'Report','section_id':'A'})]:
        if collapse and ident=='omitted':output['section_id']=None
        cases.append(dict(id=ident,input=obj,bindings={},expect=output))
    return dict(source=a,target=b,mapping=mapping,cases=cases,preserve_source_fields=['section'])


def grant(gid,seq,atoms):
    return dict(kind='grant',id=gid,seq=seq,issuer='owner',recipient=ACCOUNT,actions=atoms,source='synthetic:'+gid,parent=None,delegable=[],expires_at=None,requires=[])


def scope_packet(revoked=False):
    ident=dict(account=ACCOUNT,workspace=WORKSPACE,resource=RESOURCE,revision=REVISION)
    p=dict(schema=1,actions={ACTION:dict(ident,operation=OP),'read':dict(ident,operation='read')},events=[grant('g1',1,[ACTION,'read'])],subject=ACCOUNT,as_of=10,requested=[ACTION,'read'],conditions=[],reviews={})
    if revoked:p['events'].append(dict(kind='revoke',id='r1',seq=2,issuer='owner',actions=[ACTION],source='synthetic:r1',target='g1'))
    for a in p['requested']:p['reviews'][a]=dict(subject=ACCOUNT,as_of=10,state='CLEAR',source='synthetic:scope-review',context_sha256=scope.context_sha256(p,a))
    return p


def request(doc=None,reviews=None,scope_data=None):
    doc=data_packet() if doc is None else doc
    # The receiver, not the source or a matching review, fixes the actual consumer.
    if doc['consumer']!=data_packet()['consumer']:raise ValueError('wrong source consumer')
    result=source.project(doc,source_reviews(doc) if reviews is None else reviews)
    if not result['parameter_projection_complete']:raise ValueError('source projection held')
    s=scope.project(scope_data if scope_data is not None else scope_packet());p=s['results'][ACTION]
    expected=dict(account=ACCOUNT,workspace=WORKSPACE,resource=RESOURCE,revision=REVISION,operation=OP)
    if s['subject']!=ACCOUNT or p['action']!=expected:raise ValueError('wrong scope consumer or action')
    if p['status']!='RECORDED_IN_SCOPE':raise ValueError('scope history held')
    c=contracts()
    if drift.evaluate(c)['status']!='CASES_MATCH':raise ValueError('declared adapter cases held')
    fields={k:v['value'] for k,v in result['fields'].items() if v['status']=='PARAMETER_REVIEWED'}
    m=drift.adapt(c['source']['schema'],c['target']['schema'],c['mapping'],fields,{})
    if m['status']!='MAPPED':raise ValueError('adapter held')
    return dict(call_id=ACTION,host='fixture-host',account=ACCOUNT,tool='report-v2',resource=RESOURCE,operation=OP,args=m['output'],facts={'source_bindings':{k:v['binding'] for k,v in result['fields'].items() if v['status']=='PARAMETER_REVIEWED'},'scope_context':p['context_sha256'],'revision':REVISION,'workspace':WORKSPACE,'contract_version':'v2'},expires=30)


def preflight_packet(p,current=None,attempt=ATTEMPT):
    current=copy.deepcopy(p if current is None else current)
    # Independent synthetic approvals/capability, not derived from source verdict.
    return dict(pending=copy.deepcopy(p),current=current,approval={'status':'approved','digest':preflight.digest(p)},capability={'exposed':True,'authenticated':True,'permitted':True},now=10,facts_current=True,effect_state='not_attempted',effect_digest=preflight.digest(p),attempt_id=attempt,observation_binding={'attempt_id':attempt,'current_digest':preflight.digest(current)})


def task(p,rev=REVISION):
    return dict(task_id=ACTION,revision=rev,issuer='account-A',worker=ACCOUNT,action=dict(account=p['account'],workspace=p['facts']['workspace'],resource=p['resource'],operation=p['operation']),effect_id='effect-save-report',mode='SIDE_EFFECT',payload_sha256=preflight.digest(p),grant_ref='synthetic:g1',classification='INTERNAL')


def message(t,attempt=ATTEMPT,kind='REQUEST'):
    a,b=(t['issuer'],t['worker']) if kind=='REQUEST' else (t['worker'],t['issuer'])
    return dict(schema=1,kind=kind,message_id='m-'+attempt+'-'+kind,idempotency_key='k-'+attempt+'-'+kind,sender=a,recipient=b,attempt_id=attempt,task_sha256=exchange.canon_hash(t),payload_sha256=t['payload_sha256'] if kind=='REQUEST' else exchange.canon_hash('synthetic result'),expires_at=30,route=[a,b])


def exchange_packet(t,m=None,history=()):
    m=message(t) if m is None else m;hist=list(history)
    obs=dict(message_sha256=exchange.canon_hash(m),as_of=10,origin='MATCHED',recipient_permission='ALLOW',data_scope='ALLOW',source='synthetic:obs')
    same=sorted((h for h in hist if h['task']['effect_id']==t['effect_id']),key=lambda h:h['request']['attempt_id'])
    coverage=dict(schema=1,effect_id=t['effect_id'],action=t['action'],message_sha256=obs['message_sha256'],as_of=10,records=same)
    return dict(schema=1,task=t,message=m,history=hist,as_of=10,expected_attempt_id=m['attempt_id'],max_hops=2,observations=obs,history_coverage=dict(state='ADMITTED_COMPLETE_FOR_EFFECT',context_sha256=exchange.canon_hash(coverage),source='synthetic:complete'))


class IntegrationTests(unittest.TestCase):
    def test_matched_six_owner_candidate_never_authorizes(self):
        d=data_packet();q=route_request(d);r=route.assess(q,route_reviews(q),route.digest(q),current_attempt=ATTEMPT)
        self.assertEqual(r['eligible'],['direct','local']);self.assertEqual(r['authority'],'NOT_GRANTED')
        s=source.project(d,source_reviews(d));self.assertTrue(s['parameter_projection_complete']);self.assertFalse(s['execution_authorized']);self.assertEqual(s['fields']['quote']['status'],'QUOTE_ONLY')
        self.assertEqual(drift.evaluate(contracts())['status'],'CASES_MATCH')
        a=scope.project(scope_packet());self.assertEqual(a['results'][ACTION]['status'],'RECORDED_IN_SCOPE');self.assertEqual(a['host_permission_state'],'NOT_CHECKED')
        p=request();f=preflight.evaluate(preflight_packet(p));t=task(p);e=exchange.review(exchange_packet(t))
        self.assertEqual(t['payload_sha256'],f['pending_digest']);self.assertEqual(p['resource'],t['action']['resource']);self.assertEqual(f['status'],'READY_FOR_HOST_PREFLIGHT');self.assertEqual(e['status'],'REQUEST_CANDIDATE');self.assertEqual(e['execution_state'],'NOT_EXECUTED');self.assertEqual(f['execution'],'NOT_EXECUTED')
    def test_stale_local_route_independent_direct(self):
        q=route_request(data_packet());o=route_reviews(q);q['attempt_id']='a3';o=[x for x in o if x['route']=='local']+[x for x in route_reviews(q) if x['route']=='direct'];self.assertEqual(route.assess(q,o,route.digest(q),current_attempt='a3')['eligible'],['direct'])
    def test_copied_instruction_blocks_action_not_quote(self):
        d=data_packet();d['records']['copy']={'kind':'copy','parent':'instruction'};d['fields']['title']['record']='copy';s=source.project(d,[]);self.assertEqual(s['fields']['title']['status'],'HOLD_ROLE');self.assertEqual(s['fields']['quote']['status'],'QUOTE_ONLY');self.assertRaises(ValueError,request,d)
    def test_source_review_cannot_supply_authority(self):
        d=data_packet();d['fields']['grant']={'record':'title','use':'AUTHORITY'};s=source.project(d,source_reviews(d));self.assertFalse(s['parameter_projection_complete']);self.assertEqual(s['fields']['grant']['status'],'HOLD_SOURCE_NOT_AUTHORITY')
    def test_changed_destination_stale_source_review(self):
        d=data_packet();r=source_reviews(d);d['consumer']['destination']='account-C/other';self.assertRaises(ValueError,request,d,r)
    def test_fresh_review_for_different_destination_not_same_consumer(self):
        d=data_packet();d['consumer']['destination']='account-C/other';self.assertTrue(source.project(d,source_reviews(d))['parameter_projection_complete']);self.assertRaises(ValueError,request,d)
    def test_fresh_scope_review_for_different_resource_not_same_action(self):
        p=scope_packet();p['actions'][ACTION]['resource']='repo-B/report-B';p['reviews'][ACTION]['context_sha256']=scope.context_sha256(p,ACTION);self.assertEqual(scope.project(p)['results'][ACTION]['status'],'RECORDED_IN_SCOPE');self.assertRaises(ValueError,request,None,None,p)
    def test_changed_source_even_equal_value_changes_joint_approval(self):
        d=data_packet();p=request(d);d['records']['title']['revision']='doc-r2';current=request(d);self.assertEqual(current['args'],p['args']);self.assertEqual(preflight.evaluate(preflight_packet(p,current))['status'],'STALE_PROPOSAL')
    def test_separate_review_of_new_field_does_not_grant_joint_approval(self):
        d=data_packet();p=request(d);d['records']['section']=leaf(None);d['fields']['section']={'record':'section','use':'ACTION_PARAMETER'};current=request(d);self.assertIn('section_id',current['args']);self.assertEqual(preflight.evaluate(preflight_packet(p,current))['status'],'STALE_PROPOSAL')
    def test_contract_collision_not_fixed_by_source_admission(self):
        self.assertTrue(source.project(data_packet(),source_reviews(data_packet()))['parameter_projection_complete']);r=drift.evaluate(contracts(True));self.assertEqual(r['status'],'DISTINCTION_LOST');self.assertEqual(r['collision']['case_ids'],['omitted','null'])
    def test_revoked_scope_preserves_independent_read(self):
        p=scope_packet(True);r=scope.project(p)['results'];self.assertEqual(r[ACTION]['status'],'REVOKED_OR_EXPIRED');self.assertEqual(r['read']['status'],'RECORDED_IN_SCOPE');self.assertRaises(ValueError,request,None,None,p)
    def test_preflight_current_permission_independent_of_scope(self):
        p=request();f=preflight_packet(p);f['capability']['permitted']=False;self.assertEqual(preflight.evaluate(f)['status'],'HOST_PERMISSION_BLOCKED')
    def test_stale_attempt_preflight_independent_of_valid_source(self):
        p=request();f=preflight_packet(p,attempt='a3');f['observation_binding']['attempt_id']='a2';self.assertIn('REFRESH_CURRENT_OBSERVATIONS',preflight.evaluate(f)['all_blockers'])
    def test_new_source_review_does_not_erase_old_unknown_effect(self):
        p=request();t=task(p);prior=dict(task=t,request=message(t,'a1'),state='UNKNOWN',source='synthetic:timeout')
        d=data_packet();d['records']['title']['revision']='doc-r2';current=request(d);nt=task(current,'r2');self.assertNotEqual(nt['payload_sha256'],t['payload_sha256']);self.assertEqual(exchange.review(exchange_packet(nt,history=[prior]))['status'],'HOLD_RECONCILE_EFFECT')
    def test_old_result_not_accepted_as_new_task(self):
        p=request();t=task(p);d=data_packet();d['records']['title']['revision']='doc-r2';nt=task(request(d),'r2');m=message(t,'a1','RESULT');self.assertEqual(exchange.review(exchange_packet(nt,m))['status'],'REJECT_BINDING')
    def test_independent_recipient_side_data_scope(self):
        p=request();e=exchange_packet(task(p));e['observations']['data_scope']='DENY';self.assertEqual(exchange.review(e)['status'],'HOLD_DATA_SCOPE')
    def test_old_scope_review_cannot_cross_revision(self):
        p=scope_packet();p['actions'][ACTION]['revision']='r2';r=scope.project(p)['results'];self.assertEqual(r[ACTION]['status'],'UNRESOLVED');self.assertEqual(r['read']['status'],'RECORDED_IN_SCOPE')

if __name__=='__main__':unittest.main()
