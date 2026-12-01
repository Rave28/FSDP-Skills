import unittest,sys,json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from continuation import plan
class TestContinuation(unittest.TestCase):
 def setUp(self):
  self.d=json.loads((ROOT/'examples/continuation.json').read_text())
 def actions(self): return {a['action'] for a in plan(self.d)['actions']}
 def test_unknown_effect_lookup_not_duplicate(self):
  self.assertIn('LOOKUP_STATUS',self.actions());self.assertNotIn('SUBMIT',self.actions());self.assertNotIn('RETRY_SAME',self.actions())
 def test_verified_same_key_retry(self):
  self.d['effects']['submit:A']['idempotency_verified']=True;self.assertIn('RETRY_SAME',self.actions())
 def test_payload_conflict(self):
  self.d['effects']['submit:A']['payload']='other';self.d['effects']['submit:A']['idempotency_verified']=True;self.assertNotIn('RETRY_SAME',self.actions());self.assertIn('LOOKUP_STATUS',self.actions())
 def test_no_history_does_not_mean_absence(self):
  self.d['effects']={};self.d['history_complete']=False;self.assertIn('LOOKUP_STATUS',self.actions());self.assertNotIn('PREPARE',self.actions())
 def test_matching_applied_receipt_not_completion(self):
  self.d['effects']['submit:A']['state']='APPLIED';self.assertEqual(self.actions(),{'SHOW_RECEIPT'})
 def test_previous_revision_applied_amend(self):
  e=self.d['effects']['submit:A'];e['revision']='r0';e['seen_revisions']=['r0'];e['state']='APPLIED';self.assertIn('REVIEW_AMENDMENT',self.actions());self.assertNotIn('SUBMIT',self.actions())
 def test_missing_context_blocks_retry(self):
  self.d['observation']['ready']=['need'];self.d['effects']['submit:A']['idempotency_verified']=True;self.assertNotIn('RETRY_SAME',self.actions())
 def test_privacy(self):
  self.d['intent']['required_fields'].append('private-note');self.d['observation']['ready'].append('private-note');p=plan(self.d);self.assertEqual(p['outside_view_count'],1);self.assertNotIn('private-note',json.dumps(p));self.assertFalse(p['context_ready'])
 def test_new_offer_preserves_owner(self):
  self.d['access']['available'].append('web');p=plan(self.d);self.assertEqual(p['owner'],'assistant');self.assertIn('REQUEST_HANDOFF',{a['action'] for a in p['actions']})
 def test_stale_case_scope(self):
  self.d['case']['revision']='r2';self.assertEqual(plan(self.d)['status'],'SCOPE_CONFLICT')
 def test_quiescent_absent_can_submit(self):
  self.d['effects']['submit:A']['state']='ABSENT';self.assertIn('SUBMIT',self.actions())
 def test_completion_preserves_unknown(self):
  self.d['case']['status']='COMPLETED_IN_MODEL';self.assertEqual(self.actions(),{'SHOW_COMPLETION','LOOKUP_STATUS'})
if __name__=='__main__':unittest.main()
