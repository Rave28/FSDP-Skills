import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from continuation import plan

class RecoveryPaths(unittest.TestCase):
 def setUp(self):
  self.d=json.loads((ROOT/'examples/continuation.json').read_text())
 def actions(self):return {a['action'] for a in plan(self.d)['actions']}
 def test_receipt_with_owner_offline_retains_handoff(self):
  self.d['effects']['submit:A']['state']='APPLIED';self.d['access']['available']=['web']
  self.assertEqual(self.actions(),{'SHOW_RECEIPT','REQUEST_HANDOFF'})
  self.assertEqual(plan(self.d)['owner'],'assistant')
 def test_completed_case_does_not_reopen(self):
  self.d['effects']['submit:A']['state']='APPLIED';self.d['access']['available']=['web'];self.d['case']['status']='COMPLETED_IN_MODEL'
  self.assertEqual(self.actions(),{'SHOW_COMPLETION'})
 def test_submit_permission_is_not_recovery_permission(self):
  self.d['effects']={};self.d['observation']['ready']=['need'];self.d['access']['roles']['assistant']['operations']=['submit']
  self.assertEqual(self.actions(),{'REVIEW_CONTEXT_ACCESS'})
 def test_outside_view_is_not_recoverable_context(self):
  self.d['effects']={};self.d['intent']['required_fields'].append('private-note')
  p=plan(self.d);self.assertEqual(self.actions(),{'REVIEW_CONTEXT_ACCESS'});self.assertNotIn('private-note',json.dumps(p))
 def test_admitted_recovery_of_missing_visible_fields(self):
  self.d['effects']={};self.d['observation']['ready']=['need']
  self.assertEqual(self.actions(),{'RECOVER_CONTEXT'})
 def test_unavailable_pending_destination_needs_review(self):
  self.d['access']['pending']={'case':'A','sender':'assistant','receiver':'digital','revision':'r1','epoch':1,'channel':'web','status':'OFFERED','transfer':'t1'}
  self.assertEqual(self.actions(),{'LOOKUP_STATUS','REVIEW_HANDOFF'})
  self.assertEqual(plan(self.d)['owner'],'assistant')
 def test_available_pending_destination_still_waits(self):
  self.d['access']['available'].append('web');self.d['access']['pending']={'case':'A','sender':'assistant','receiver':'digital','revision':'r1','epoch':1,'channel':'web','status':'OFFERED','transfer':'t1'}
  self.assertEqual(self.actions(),{'LOOKUP_STATUS','WAIT_HANDOFF'})
