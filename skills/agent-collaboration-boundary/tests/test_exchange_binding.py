import copy, hashlib, json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import exchange_binding as eb

H=lambda t:hashlib.sha256(t.encode()).hexdigest()
def digest(o): return H(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False))
def task(**kw):
    return dict(task_id='compare-1', revision='r1', issuer='account-A', worker='account-B',
        action=dict(account='account-B',workspace='workspace-1',resource='report-1',operation='save'),
        effect_id='effect-1', mode='SIDE_EFFECT', payload_sha256=H('request'), grant_ref='grant-1', classification='INTERNAL') | kw

def msg(t,attempt='a1',mid='m1',key='k1',kind='REQUEST',**kw):
    a,b=(t['issuer'],t['worker']) if kind=='REQUEST' else (t['worker'],t['issuer'])
    return dict(schema=1,kind=kind,message_id=mid,idempotency_key=key,sender=a,recipient=b,
        attempt_id=attempt,task_sha256=digest(t),payload_sha256=t['payload_sha256'] if kind=='REQUEST' else H('result'), expires_at=20,route=[a,b]) | kw

def obs(m, **kw):
    return dict(message_sha256=digest(m),as_of=10,origin='MATCHED',recipient_permission='ALLOW',data_scope='ALLOW',source='synthetic:observation') | kw

def record(t=None,m=None,state='UNKNOWN',**kw):
    t=t or task();m=m or msg(t)
    return dict(task=t,request=m,state=state,source='synthetic:admitted-record') | kw

def coverage(t,m,history,as_of=10):
    relevant=sorted((h for h in history if h['task']['effect_id']==t['effect_id']),key=lambda h:h['request']['attempt_id'])
    context=dict(schema=1,effect_id=t['effect_id'],action=t['action'],message_sha256=digest(m),as_of=as_of,records=relevant)
    return dict(state='ADMITTED_COMPLETE_FOR_EFFECT',context_sha256=digest(context),source='synthetic:current-history-review')

def packet(t=None,m=None,history=None,**kw):
    t=t or task();m=m or msg(t); history=history or []
    return dict(schema=1,task=t,message=m,history=history,as_of=10,expected_attempt_id=m['attempt_id'],max_hops=3,observations=obs(m),history_coverage=coverage(t,m,history)) | kw

class ExchangeTests(unittest.TestCase):
    def status(self,p):
        r=eb.review(p);self.assertEqual(r['execution_state'],'NOT_EXECUTED');return r['status']
    def test_new_current_request(self):self.assertEqual(self.status(packet()),'REQUEST_CANDIDATE')
    def test_same_attempt_replay(self):self.assertEqual(self.status(packet(history=[record()])),'DUPLICATE_NO_ACTION')
    def test_same_idempotency_key_new_attempt_conflict(self):
        self.assertEqual(self.status(packet(m=msg(task(),attempt='a2',mid='m2'),history=[record()])),'IDENTITY_CONFLICT')
    def test_message_id_rebound(self):
        self.assertEqual(self.status(packet(m=msg(task(),attempt='a2',key='k2'),history=[record()])),'IDENTITY_CONFLICT')
    def test_attempt_id_rebound(self):
        self.assertEqual(self.status(packet(m=msg(task(),mid='m2',key='k2'),history=[record()])),'IDENTITY_CONFLICT')
    def test_unknown_prior_effect_new_request_id(self):
        self.assertEqual(self.status(packet(m=msg(task(),'a2','m2','k2'),history=[record()])),'HOLD_RECONCILE_EFFECT')
    def test_changed_task_revision_cannot_erase_unknown_effect(self):
        t=task(revision='r2',payload_sha256=H('changed request'))
        self.assertEqual(self.status(packet(t,msg(t,'a2','m2','k2'),[record()])),'HOLD_RECONCILE_EFFECT')
    def test_completed_effect_stops_retry(self):
        self.assertEqual(self.status(packet(m=msg(task(),'a2','m2','k2'),history=[record(state='EFFECT_OBSERVED')])),'EFFECT_ALREADY_OBSERVED')
    def test_final_no_effect_allows_new_attempt(self):
        self.assertEqual(self.status(packet(m=msg(task(),'a2','m2','k2'),history=[record(state='NO_EFFECT_FINAL')])),'REQUEST_CANDIDATE')
    def test_momentary_absence_not_final(self):
        self.assertEqual(self.status(packet(m=msg(task(),'a2','m2','k2'),history=[record(state='IN_FLIGHT')])),'HOLD_RECONCILE_EFFECT')
    def test_independent_effect_proceeds(self):
        t=task(task_id='compare-2',effect_id='effect-2',action=task()['action']|{'resource':'report-2'})
        self.assertEqual(self.status(packet(t,msg(t,'a2','m2','k2'),[record()])),'REQUEST_CANDIDATE')
    def test_same_effect_id_different_target(self):
        t=task(action=task()['action']|{'resource':'other'})
        self.assertEqual(self.status(packet(t,msg(t,'a2','m2','k2'),[record()])),'EFFECT_ID_CONFLICT')
    def test_incomplete_history_holds_side_effect(self):self.assertEqual(self.status(packet(history_coverage=None)),'HOLD_HISTORY')
    def test_read_only_does_not_require_effect_history(self):
        t=task(mode='READ_ONLY',effect_id=None,action=task()['action']|{'operation':'read'})
        self.assertEqual(self.status(packet(t,history_coverage=None)),'REQUEST_CANDIDATE')
    def test_permission_not_current(self):
        m=msg(task());self.assertEqual(self.status(packet(m=m,observations=obs(m,as_of=9))),'HOLD_CURRENT_OBSERVATIONS')
    def test_observation_wrong_message(self):
        m=msg(task());self.assertEqual(self.status(packet(m=m,observations=obs(msg(task(),mid='wrong')))),'HOLD_CURRENT_OBSERVATIONS')
    def test_peer_cannot_grant_permission(self):
        m=msg(task());self.assertEqual(self.status(packet(m=m,observations=obs(m,recipient_permission='UNKNOWN'))),'HOLD_PERMISSION')
    def test_data_scope_denied(self):
        m=msg(task());self.assertEqual(self.status(packet(m=m,observations=obs(m,data_scope='DENY'))),'HOLD_DATA_SCOPE')
    def test_origin_unverified(self):
        m=msg(task());self.assertEqual(self.status(packet(m=m,observations=obs(m,origin='UNKNOWN'))),'HOLD_ORIGIN')
    def test_sender_mismatch(self):self.assertEqual(self.status(packet(m=msg(task(),sender='account-C',route=['account-C','account-B']))),'REJECT_BINDING')
    def test_expired_message(self):self.assertEqual(self.status(packet(m=msg(task(),expires_at=10))),'EXPIRED')
    def test_cycle(self):self.assertEqual(self.status(packet(m=msg(task(),route=['account-A','account-C','account-A','account-B']))),'REJECT_ROUTE')
    def test_hop_bound(self):self.assertEqual(self.status(packet(m=msg(task(),route=['account-A','C','D','account-B']),max_hops=2)),'REJECT_ROUTE')
    def test_request_payload_mismatch(self):self.assertEqual(self.status(packet(m=msg(task(),payload_sha256=H('other')))),'REJECT_BINDING')
    def test_ack_is_receipt_not_result(self):
        self.assertEqual(self.status(packet(m=msg(task(),mid='ack',key='ack',kind='ACK'),history=[record()])),'RECEIPT_ONLY')
    def test_result_bound_but_peer_reported(self):
        self.assertEqual(self.status(packet(m=msg(task(),mid='result',key='res',kind='RESULT'),history=[record()])),'PEER_REPORTED')
    def test_stale_result_revision(self):
        t=task(revision='r2');self.assertEqual(self.status(packet(t,msg(task(),mid='result',key='res',kind='RESULT'),[record()])),'REJECT_BINDING')
    def test_result_wrong_attempt(self):
        m=msg(task(),'a1','result','res',kind='RESULT');self.assertEqual(self.status(packet(m=m,history=[record()],expected_attempt_id='a2')),'REJECT_BINDING')
    def test_result_unadmitted_request(self):
        self.assertEqual(self.status(packet(m=msg(task(),mid='result',key='res',kind='RESULT'))),'HOLD_REQUEST_RECORD')
    def test_independent_result_evidence_exact_binding(self):
        m=msg(task(),mid='result',key='res',kind='RESULT');p=packet(m=m,history=[record()],result_observation=dict(message_sha256=digest(m),source='synthetic:consumer-check',state='MATCHED'))
        self.assertEqual(self.status(p),'MATCHED_RESULT_EVIDENCE')
    def test_mismatched_result_evidence_not_promoted(self):
        m=msg(task(),mid='result',key='res',kind='RESULT');p=packet(m=m,history=[record()],result_observation=dict(message_sha256=H('other'),source='synthetic:consumer-check',state='MATCHED'))
        self.assertEqual(self.status(p),'PEER_REPORTED')
    def test_refusal_not_proof_of_no_effect(self):
        m=msg(task(),mid='refusal',key='ref',kind='REFUSAL');self.assertEqual(self.status(packet(m=m,history=[record()])),'PEER_REFUSAL_REPORTED')
    def test_bad_history_rejected(self):
        with self.assertRaises(ValueError):eb.review(packet(history=[record(),record()]))
    def test_unbound_history_rejected(self):
        with self.assertRaises(ValueError):eb.review(packet(history=[record(m=msg(task(),task_sha256=H('other')))]))
    def test_stale_coverage_after_attempt_change(self):
        t=task();old=packet(t);m=msg(t,'a2','m2','k2')
        self.assertEqual(self.status(packet(t,m,history_coverage=old['history_coverage'])),'HOLD_HISTORY')
    def test_stale_coverage_after_relevant_record_change(self):
        t=task();m=msg(t,'a2','m2','k2');old=packet(t,m)
        self.assertEqual(self.status(packet(t,m,[record(state='NO_EFFECT_FINAL')],history_coverage=old['history_coverage'])),'HOLD_HISTORY')
    def test_independent_record_does_not_invalidate_effect_coverage(self):
        t=task();m=msg(t,'a2','m2','k2');old=packet(t,m)
        other=task(task_id='other',effect_id='other-effect',action=t['action']|{'resource':'other'})
        self.assertEqual(self.status(packet(t,m,[record(other,msg(other),state='UNKNOWN')],history_coverage=old['history_coverage'])),'REQUEST_CANDIDATE')
    def test_candidate_is_not_an_atomic_reservation(self):
        t=task();a=packet(t);b=packet(t,msg(t,'a2','m2','k2'))
        self.assertEqual(self.status(a),'REQUEST_CANDIDATE');self.assertEqual(self.status(b),'REQUEST_CANDIDATE')
        for p in (a,b):
            result=eb.review(p);self.assertEqual(result['authority'],'ADVISORY_ONLY');self.assertEqual(result['delivery_guarantee'],'AT_LEAST_ONCE_OR_UNKNOWN')
    def test_refusal_does_not_release_unknown_prior_effect(self):
        t=task();h=[record()];r=msg(t,mid='ref',key='ref',kind='REFUSAL')
        self.assertEqual(self.status(packet(t,r,h)),'PEER_REFUSAL_REPORTED')
        self.assertEqual(self.status(packet(t,msg(t,'a2','m2','k2'),h)),'HOLD_RECONCILE_EFFECT')
    def test_multi_attempt_states_independent_oracle(self):
        import itertools
        for s1,s2 in itertools.product(('IN_FLIGHT','UNKNOWN','EFFECT_OBSERVED','NO_EFFECT_FINAL'),repeat=2):
            history=[record(state=s1),record(m=msg(task(),'a2','m2','k2'),state=s2)]
            expect='EFFECT_ALREADY_OBSERVED' if 'EFFECT_OBSERVED' in (s1,s2) else 'REQUEST_CANDIDATE' if (s1,s2)==('NO_EFFECT_FINAL','NO_EFFECT_FINAL') else 'HOLD_RECONCILE_EFFECT'
            with self.subTest(s1=s1,s2=s2):self.assertEqual(self.status(packet(m=msg(task(),'a3','m3','k3'),history=history)),expect)

if __name__=='__main__':unittest.main()
