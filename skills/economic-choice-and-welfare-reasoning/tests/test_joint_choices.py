import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from joint_choices import run

class TestChoices(unittest.TestCase):
 def model(self):return {'prices':[[1,1]],'bundles':[[0,0]],'budgets':[0],'menus':[{'price':[2,1],'budget':2,'offers':[[1,0],[0,2]]},{'price':[1,2],'budget':2,'offers':[[2,0],[0,1]]}]}
 def test_joint_incompatible(self):
  z=run(self.model());self.assertEqual(z['status'],'JOINT_OFFER_PROFILES');self.assertNotIn([0,1],z['compatible_profiles']);self.assertEqual(z['marginally_possible'],[[0,1],[0,1]]);self.assertEqual(z['compatible_count'],3)
 def test_each_certificate(self):
  from revealed_choice import solve
  d=self.model();z=run(d)
  for rec in z['witnesses']:
   bs=d['bundles']+[m['offers'][i] for m,i in zip(d['menus'],rec['profile'])];ps=d['prices']+[m['price'] for m in d['menus']];q=solve({'mode':'verify','prices':ps,'bundles':bs,'utility':rec['utility'],'slopes':rec['slopes']});self.assertEqual(q['status'],'AFRIAT_CERTIFICATE_VALID')
 def test_nonexhausted(self):
  d=self.model();d['menus'][0]['offers'][0]=[0,0];self.assertRaises(ValueError,run,d)
 def test_inconsistent_baseline(self):
  d=self.model();d.update(prices=[[2,1],[1,2]],bundles=[[1,0],[0,1]],budgets=[2,2]);self.assertEqual(run(d)['status'],'BASELINE_GARP_VIOLATION')
 def test_no_duplicate(self):
  d=self.model();d['menus'][0]['offers']=[[1,0],[1,0]];self.assertRaises(ValueError,run,d)
 def test_rejected_cycle(self):
  z=run(self.model());self.assertEqual(len(z['rejected']),1);self.assertTrue(z['rejected'][0]['revealed_cycle'])

if __name__=="__main__": unittest.main()
