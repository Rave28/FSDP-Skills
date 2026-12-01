import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from logistics import plan

def sample(): return json.loads((ROOT/'examples/day.json').read_text())
class LogisticsTests(unittest.TestCase):
 def test_prior_valid(self): self.assertEqual(plan(sample())['prior']['status'],'SUPPORTED_IN_MODEL')
 def test_confirmed_time(self):
  r=plan(sample());self.assertTrue(all(next(t for t in s['stops'] if t['id']=='appointment')['start']==100 for s in r['frontier']))
 def test_replan_after_delay(self):
  x=sample();x['now']=65;x['location']='depot';r=plan(x)
  self.assertEqual(r['prior']['status'],'EXCLUDED');self.assertEqual(r['status'],'SUPPORTED_IN_MODEL')
  self.assertTrue(all('errand' not in [t['id'] for t in s['stops']] for s in r['frontier']))
 def test_completed_not_replanned(self):
  r=plan(sample());self.assertTrue(all('done' not in [t['id'] for t in s['stops']] for s in r['frontier']));self.assertEqual(r['completed'],['done'])
 def test_unknown_leg_not_zero(self):
  x=sample();x['travel']=[r for r in x['travel'] if r['to']!='office'];self.assertEqual(plan(x)['status'],'UNRESOLVED')
 def test_hard_blocked_legs(self):
  x=sample();x['travel']=[dict(r,range=None) if r['to']=='office' else r for r in x['travel']];self.assertEqual(plan(x)['status'],'INFEASIBLE_IN_MODEL')
 def test_missed_confirmation(self):
  x=sample();x['now']=101;self.assertEqual(plan(x)['status'],'INFEASIBLE_IN_MODEL')
 def test_uncertain_reservation_protected(self):
  x=sample();x['tasks'][1]['kind']='uncertain';r=plan(x);self.assertIn('appointment',r['unconfirmed_reservations']);self.assertEqual(r['status'],'SUPPORTED_IN_MODEL')
 def test_deadline_end(self):
  x=sample();x['end']['deadline']=105;self.assertEqual(plan(x)['status'],'INFEASIBLE_IN_MODEL')
 def test_dependency_order(self):
  r=plan(sample());self.assertTrue(all(s['stops'][0]['id']!='appointment' for s in r['frontier']))
 def test_optional_dependency_required(self):
  x=sample();x['tasks'][0]['kind']='optional';r=plan(x);self.assertTrue(all('pickup' in [t['id'] for t in s['stops']] for s in r['frontier']))
 def test_cycle_rejected(self):
  x=sample();x['tasks'][0]['after']=['appointment'];self.assertRaises(ValueError,plan,x)
 def test_confirmed_without_fixed_rejected(self):
  x=sample();x['tasks'][1]['fixed']=None;self.assertRaises(ValueError,plan,x)
 def test_prior_has_completed_prefix(self): self.assertEqual(plan(sample())['prior']['completed_ignored'],['done'])
 def test_no_synthetic_confirmation(self): self.assertEqual(plan(sample())['execution'],'PLAN_ONLY')
 def test_prior_witness_retained(self):
  r=plan(sample());self.assertEqual(r['prior']['witness']['stops'][1]['start'],50)
 def test_unknown_optional_does_not_erase_known_path(self):
  x=sample();x['travel']=[r for r in x['travel'] if r['from']!='shop' and r['to']!='shop']
  r=plan(x);self.assertEqual(r['status'],'SUPPORTED_IN_MODEL');self.assertEqual(max(p['optional_count'] for p in r['frontier']),0)
  self.assertEqual(max(p['optional_count'] for p in r['optimistic_frontier']),1)
 def test_released_not_completed(self):
  x=sample();x['released']=['errand'];x['tasks']=x['tasks'][:2];r=plan(x)
  self.assertEqual(r['prior']['released_ignored'],['errand']);self.assertNotIn('errand',r['completed'])
 def test_released_prerequisite_not_satisfied(self):
  x=sample();x['released']=['pickup'];x['tasks']=x['tasks'][1:];self.assertRaises(ValueError,plan,x)
 def test_full_eight_task_menu(self):
  x={'now':0,'location':'L','completed':[],'end':{'location':'L','deadline':10},'travel':[],'tasks':[{'id':str(i),'kind':'optional','location':'L','duration':1,'window':[0,10],'fixed':None,'after':[]} for i in range(8)]}
  r=plan(x);self.assertEqual(r['search']['upper_feasible_orders'],109601);self.assertEqual(len(r['frontier']),9)
if __name__=='__main__': unittest.main()
