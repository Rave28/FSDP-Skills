import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from learning_loop import Loop,run
ROOT=Path(__file__).resolve().parents[1]
class TestLoop(unittest.TestCase):
 def load(self):return json.loads((ROOT/'examples/pickup-learning-loop.json').read_text())
 def prefix(self,n):
  d=self.load();l=Loop(d)
  for e in d['events'][:n]:l.apply(e)
  return l,d
 def test_full(self):
  r=run(self.load())['final'];self.assertEqual(r['current_version'],'v3');self.assertEqual(r['trials']['T1']['status'],'ROLLED_BACK_IN_MODEL');self.assertFalse(r['trials']['T1']['guard_met']);self.assertEqual(r['trials']['T2']['status'],'ADOPTED_IN_MODEL');self.assertTrue(all(c['status']=='CORRECTED_IN_SCOPE' for c in r['cases'].values()))
 def test_approval_not_enactment(self):
  l,d=self.prefix(8);self.assertEqual(l.version,'v1');self.assertEqual(l.trials['T1']['status'],'APPROVED')
 def test_no_review_no_adopt(self):
  l,d=self.prefix(9);self.assertRaises(ValueError,l.apply,dict(op='adopt',actor='manager',id='T1',time=9))
 def test_bad_guard(self):
  l,d=self.prefix(10);self.assertEqual(l.trials['T1']['status'],'ROLLBACK_REQUIRED');self.assertRaises(ValueError,l.apply,dict(op='adopt',actor='manager',id='T1',time=10));l.apply(d['events'][10]);self.assertEqual(l.version,'v1')
 def test_same_evidence(self):
  l,d=self.prefix(9);e=dict(d['events'][9],evidence='E2');self.assertRaises(ValueError,l.apply,e)
 def test_wrong_version(self):
  l,d=self.prefix(9);self.assertRaises(ValueError,l.apply,dict(d['events'][9],version='v1'))
 def test_unauthorized_actor(self):
  l,d=self.prefix(7);self.assertRaises(ValueError,l.apply,dict(d['events'][7],actor='desk'))
 def test_same_time(self):
  l,d=self.prefix(9);self.assertRaises(ValueError,l.apply,dict(d['events'][9],time=8))
 def test_same_actor(self):
  d=self.load();d['roles']['coordinator'].append('review');l=Loop(d)
  for e in d['events'][:9]:l.apply(e)
  self.assertRaises(ValueError,l.apply,dict(d['events'][9],actor='coordinator'))
