# Historical contract tests restored; two access expectations reconciled to the newer explicit-permission contract.
import copy, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from continuation import plan


def example():
    return dict(intent=dict(case_id='A',revision='r1',effect_key='submit:A',payload='p1',required_fields=['need','reference']),
        case=dict(id='A',revision='r1',owner='digital',epoch=0,channel='web',channels=['web','desk'],fields=['need','reference','private'],owner_visible=['need','reference','private'],status='OPEN'),
        observation=dict(case_id='A',revision='r1',ready=['need','reference']),
        effects={'submit:A':dict(revision='r1',payload='p1',state='UNCERTAIN',idempotency_verified=False,attempts=1,seen_revisions=['r1'])},
        history_complete=True,access=dict(available=['web','desk'],roles={'digital':{'channels':['web'],'operations':['lookup','submit']},'assistant':{'channels':['desk'],'operations':['lookup','submit']}},handoff_candidates=[{'role':'assistant','channel':'desk'}],pending=None))

def actions(x):return [a['action'] for a in plan(x)['actions']]

class ContinuationTests(unittest.TestCase):
    def test_uncertain_not_fresh_submit(self):
        self.assertEqual(actions(example()),['LOOKUP_STATUS','REQUEST_HANDOFF'])
    def test_receipt_not_service_completion(self):
        x=example();x['effects']['submit:A']['state']='APPLIED';r=plan(x);self.assertEqual(r['service_status'],'OPEN');self.assertIn('SHOW_RECEIPT',actions(x));self.assertNotIn('SUBMIT',actions(x))
    def test_no_effect_requires_coverage(self):
        x=example();x['effects']={};x['history_complete']=False;self.assertIn('LOOKUP_STATUS',actions(x));self.assertNotIn('PREPARE',actions(x))
    def test_known_empty_history(self):
        x=example();x['effects']={};self.assertIn('PREPARE',actions(x))
    def test_quiescent_absence(self):
        x=example();x['effects']['submit:A']['state']='ABSENT';self.assertIn('SUBMIT',actions(x))
    def test_prepared(self):
        x=example();x['effects']['submit:A']['state']='PREPARED';self.assertIn('SUBMIT',actions(x))
    def test_idempotent_exact_retry(self):
        x=example();x['effects']['submit:A']['idempotency_verified']=True;self.assertIn('RETRY_SAME',actions(x));self.assertNotIn('SUBMIT',actions(x))
    def test_no_retry_inflight(self):
        x=example();x['effects']['submit:A'].update(state='IN_FLIGHT',idempotency_verified=True);self.assertNotIn('RETRY_SAME',actions(x))
    def test_old_revision_uncertain(self):
        x=example();x['intent']['revision']=x['case']['revision']='r2';x['observation']['revision']='r2';x['effects']['submit:A']['idempotency_verified']=True;self.assertNotIn('RETRY_SAME',actions(x));self.assertNotIn('REPREPARE',actions(x));self.assertIn('LOOKUP_STATUS',actions(x))
    def test_old_applied_needs_amendment_review(self):
        x=example();x['intent']['revision']=x['case']['revision']='r2';x['effects']['submit:A']['state']='APPLIED';self.assertIn('REVIEW_AMENDMENT',actions(x));self.assertNotIn('PREPARE',actions(x))
    def test_old_absence_allows_reprepare(self):
        x=example();x['intent']['revision']=x['case']['revision']=x['observation']['revision']='r2';x['effects']['submit:A']['state']='ABSENT';self.assertIn('REPREPARE',actions(x));self.assertNotIn('SUBMIT',actions(x))
    def test_same_revision_conflict(self):
        x=example();x['effects']['submit:A'].update(payload='other',state='PREPARED');self.assertIn('LOOKUP_STATUS',actions(x));self.assertNotIn('SUBMIT',actions(x))
    def test_scope_mismatch(self):
        x=example();x['case']['id']='B';r=plan(x);self.assertEqual(r['status'],'SCOPE_CONFLICT');self.assertEqual(r['actions'],[])
    def test_revision_mismatch(self):
        x=example();x['case']['revision']='r2';self.assertEqual(plan(x)['status'],'SCOPE_CONFLICT')
    def test_outage_keeps_owner(self):
        x=example();x['access']['available']=['desk'];r=plan(x);self.assertEqual(r['owner'],'digital');self.assertEqual(actions(x),['REQUEST_HANDOFF'])
    def test_no_channel_wait(self):
        x=example();x['access']['available']=[];self.assertEqual(actions(x),['WAIT_CHANNEL'])
    def test_assisted_retains_fields(self):
        x=example();x['case'].update(owner='assistant',epoch=1,channel='desk',owner_visible=['need','reference']);x['access']['available']=['desk'];r=plan(x);self.assertEqual(r['ready_required'],['need','reference']);self.assertEqual(actions(x),['LOOKUP_STATUS']);self.assertNotIn('private',str(r))
    def test_unshared_required_field(self):
        x=example();x['case'].update(owner='assistant',epoch=1,channel='desk',owner_visible=['need']);x['effects']['submit:A']['state']='ABSENT';r=plan(x);self.assertEqual(r['outside_view_count'],1);self.assertNotIn('reference',str(r));self.assertNotIn('SUBMIT',actions(x));self.assertIn('REVIEW_CONTEXT_ACCESS',actions(x));self.assertNotIn('RECOVER_CONTEXT',actions(x))
    def test_stale_observation_not_current_ready(self):
        x=example();x['observation']['revision']='r0';x['effects']['submit:A']['state']='ABSENT';self.assertNotIn('SUBMIT',actions(x));self.assertIn('REVIEW_CONTEXT_ACCESS',actions(x));self.assertNotIn('RECOVER_CONTEXT',actions(x))
    def test_lookup_independent_of_context(self):
        x=example();x['observation']['ready']=[];self.assertIn('LOOKUP_STATUS',actions(x))
    def test_verified_outcome_preserved_even_uncertain(self):
        x=example();x['case']['status']='COMPLETED_IN_MODEL';r=plan(x);self.assertIn('SHOW_COMPLETION',actions(x));self.assertIn('LOOKUP_STATUS',actions(x));self.assertNotIn('REQUEST_HANDOFF',actions(x));self.assertEqual(r['submission_status'],'UNCERTAIN')
    def test_completion_no_submit(self):
        x=example();x['case']['status']='COMPLETED_IN_MODEL';x['effects']={};self.assertNotIn('PREPARE',actions(x));self.assertIn('SHOW_COMPLETION',actions(x))
    def test_missing_history_never_submit_even_if_prepared(self):
        x=example();x['history_complete']=False;x['effects']['submit:A']['state']='PREPARED';self.assertNotIn('SUBMIT',actions(x))
    def test_unavailable_role_operation(self):
        x=example();x['access']['roles']['digital']['operations']=[];self.assertNotIn('LOOKUP_STATUS',actions(x))
    def test_channel_must_be_permitted(self):
        x=example();x['access']['roles']['digital']['channels']=[];self.assertNotIn('LOOKUP_STATUS',actions(x))
    def test_unavailable_candidate_not_offered(self):
        x=example();x['access']['available']=['web'];self.assertNotIn('REQUEST_HANDOFF',actions(x))
    def test_no_mutation(self):
        x=example();y=copy.deepcopy(x);plan(x);self.assertEqual(x,y)
    def test_invalid_input(self):
        x=example();x['case']['owner_visible']=['unavailable'];self.assertRaises(ValueError,plan,x)
    def test_no_ready_field_leak(self):
        x=example();x['case']['owner_visible']=['need'];self.assertNotIn('private',str(plan(x)));self.assertNotIn('reference',str(plan(x)))
    def test_stale_revision_cannot_reprepare_reused_revision(self):
        x=example();x['effects']['submit:A'].update(revision='r2',state='ABSENT',seen_revisions=['r1','r2']);self.assertNotIn('REPREPARE',actions(x));self.assertIn('LOOKUP_STATUS',actions(x))
    def test_foreign_effect_key_rejected(self):
        x=example();x['effects']['submit:B']=x['effects'].pop('submit:A');self.assertRaises(ValueError,plan,x)
    def test_claimed_ready_field_must_be_stored(self):
        x=example();x['observation']['ready'].append('new');self.assertRaises(ValueError,plan,x)
    def test_pending_offer_is_not_new_handoff(self):
        x=example();x['access']['pending']=dict(case='A',sender='digital',receiver='assistant',revision='r1',epoch=0,channel='desk',status='OFFERED',transfer='T1');r=plan(x);self.assertEqual(r['owner'],'digital');self.assertIn('WAIT_HANDOFF',actions(x));self.assertNotIn('REQUEST_HANDOFF',actions(x))
    def test_wrong_pending_scope_needs_review(self):
        x=example();x['access']['pending']=dict(case='B',sender='digital',receiver='assistant',revision='r1',epoch=0,channel='desk',status='OFFERED',transfer='T1');self.assertIn('REVIEW_HANDOFF',actions(x));self.assertNotIn('REQUEST_HANDOFF',actions(x))
    def test_authority_not_granted(self):self.assertEqual(plan(example())['authority'],'NOT_GRANTED')

if __name__=='__main__':unittest.main()
