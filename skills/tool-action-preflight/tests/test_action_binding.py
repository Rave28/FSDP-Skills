import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from action_binding import evaluate,digest

def sample():
 x=json.loads((ROOT/'examples/pending-action.json').read_text());x['approval']['digest']=digest(x['pending']);x['effect_digest']=digest(x['pending']);return x
class BindingTests(unittest.TestCase):
 def test_exact(self): self.assertEqual(evaluate(sample())['status'],'READY_FOR_HOST_PREFLIGHT')
 def test_payload_change(self):
  x=sample();x['current']['args']['amount_minor']=9000;self.assertEqual(evaluate(x)['status'],'STALE_PROPOSAL')
 def test_evidence_change(self):
  x=sample();x['current']['facts']['quote']='q2';self.assertEqual(evaluate(x)['status'],'STALE_PROPOSAL')
 def test_other_account(self):
  x=sample();x['current']['account']='different';self.assertEqual(evaluate(x)['status'],'STALE_PROPOSAL')
 def test_expiry(self):
  x=sample();x['now']=30;self.assertEqual(evaluate(x)['status'],'EXPIRED_PROPOSAL')
 def test_revocation(self):
  x=sample();x['approval']['status']='revoked';self.assertEqual(evaluate(x)['status'],'SPECIFIC_APPROVAL_REQUIRED')
 def test_wrong_approval(self):
  x=sample();x['approval']['digest']='0'*64;self.assertEqual(evaluate(x)['status'],'SPECIFIC_APPROVAL_REQUIRED')
 def test_unavailable(self):
  x=sample();x['capability']['exposed']=False;self.assertEqual(evaluate(x)['status'],'TOOL_UNAVAILABLE')
 def test_connection_unknown(self):
  x=sample();x['capability']['authenticated']=None;self.assertEqual(evaluate(x)['status'],'UNRESOLVED')
 def test_permission_denied(self):
  x=sample();x['capability']['permitted']=False;self.assertEqual(evaluate(x)['status'],'HOST_PERMISSION_BLOCKED')
 def test_timeout(self):
  x=sample();x['effect_state']='uncertain';self.assertEqual(evaluate(x)['status'],'RECONCILE_EFFECT')
 def test_prior_effect_not_repeat(self):
  x=sample();x['effect_state']='applied';self.assertEqual(evaluate(x)['status'],'ALREADY_APPLIED')
 def test_absence_requires_quiescence(self):
  x=sample();x['effect_state']='absent';self.assertEqual(evaluate(x)['status'],'RECONCILE_EFFECT')
 def test_invalid_fact(self):
  x=sample();x['facts_current']=False;self.assertEqual(evaluate(x)['status'],'REVALIDATE_FACTS')
 def test_no_execution_claim(self): self.assertEqual(evaluate(sample())['execution'],'NOT_EXECUTED')
 def test_key_order_irrelevant(self):
  x=sample();x['current']=dict(reversed(list(x['current'].items())));self.assertEqual(evaluate(x)['status'],'READY_FOR_HOST_PREFLIGHT')
 def test_applied_with_changed_plan_preserved(self):
  x=sample();x['effect_state']='applied';x['current']['args']['amount_minor']=7000;r=evaluate(x)
  self.assertEqual(r['status'],'ALREADY_APPLIED');self.assertIn('STALE_PROPOSAL',r['all_blockers'])
 def test_quiescent_absence_does_not_refresh_approval(self):
  x=sample();x['effect_state']='absent_quiescent';x['approval']['status']='revoked';self.assertEqual(evaluate(x)['status'],'SPECIFIC_APPROVAL_REQUIRED')
 def test_float_rejected(self):
  x=sample();x['current']['args']['amount_minor']=7800.0;self.assertRaises(ValueError,evaluate,x)
 def test_wrong_effect_binding_not_already_applied(self):
  x=sample();x['effect_state']='applied';x['effect_digest']='0'*64;r=evaluate(x)
  self.assertEqual(r['status'],'EFFECT_BINDING_UNRESOLVED');self.assertNotIn('ALREADY_APPLIED',r['all_blockers'])
if __name__=='__main__': unittest.main()
