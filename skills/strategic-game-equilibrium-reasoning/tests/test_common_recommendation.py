import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from common_recommendation import run

class TestCommon(unittest.TestCase):
 def model(self):return {'weights':[1,1],'worlds':{'up':{'row':[[1,1],[0,0]],'column':[[0,0],[0,0]]},'down':{'row':[[0,0],[1,1]],'column':[[0,0],[0,0]]}}}
 def test_incompatible(self):
  z=run(self.model());self.assertEqual(z['status'],'NO_COMMON_CORRELATED_EQUILIBRIUM');self.assertEqual(z['minimum_unconditional_regret'],'1/2')
 def test_common(self):
  d=self.model();d['worlds']['down']=d['worlds']['up'];z=run(d);self.assertEqual(z['status'],'COMMON_CORRELATED_OPTIMUM');self.assertEqual(z['worst_case_weighted_payoff'],'1');self.assertTrue(all(x['is_correlated_equilibrium'] for x in z['audits'].values()))
 def test_payoff_floor(self):
  d={'weights':[1,0],'worlds':{'x':{'row':[[1,0]],'column':[[0,0]]},'y':{'row':[[0,1]],'column':[[0,0]]}}};z=run(d);self.assertEqual(z['worst_case_weighted_payoff'],'1/2');self.assertEqual(z['distribution'],[['1/2','1/2']])
 def test_negative(self):
  d=self.model();d['weights']=[-1,1];self.assertRaises(ValueError,run,d)
 def test_shape(self):
  d=self.model();d['worlds']['up']={'row':[[1]],'column':[[0]]};self.assertRaises(ValueError,run,d)
 def test_negative_floor(self):
  d={'weights':[1,0],'worlds':{'x':{'row':[[-2]],'column':[[0]]}}};self.assertEqual(run(d)['worst_case_weighted_payoff'],'-2')

if __name__=="__main__": unittest.main()
