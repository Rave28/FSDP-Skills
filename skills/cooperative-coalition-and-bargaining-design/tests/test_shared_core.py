import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from shared_core import run

class TestShared(unittest.TestCase):
 def model(self):return {'players':['a','b'],'worlds':{'left':{'':0,'a':8,'b':0,'a,b':10},'right':{'':0,'a':0,'b':8,'a,b':10}}}
 def test_incompatible_singletons(self):
  z=run(self.model());self.assertEqual(z['status'],'NO_COMMON_INDIVIDUAL_PARTICIPATION');self.assertEqual(z['outside_option_deficit'],'6');self.assertEqual(z['world_status'],{'left':'CORE_NONEMPTY','right':'CORE_NONEMPTY'})
 def test_common_core(self):
  d=self.model();d['worlds']['right']['b']=2;z=run(d);self.assertEqual(z['status'],'COMMON_CORE');self.assertEqual(z['allocation'],['8','2'])
 def test_efficiency(self):
  d=self.model();d['worlds']['right']['a,b']=11;self.assertEqual(run(d)['status'],'INCOMPATIBLE_GRAND_TOTALS')
 def test_soft_pair(self):
  d={'players':['a','b','c'],'worlds':{'one':{'':0,'a':0,'b':0,'c':0,'a,b':6,'a,c':0,'b,c':0,'a,b,c':6},'two':{'':0,'a':0,'b':0,'c':0,'a,b':0,'a,c':6,'b,c':6,'a,b,c':6}}};z=run(d);self.assertEqual(z['status'],'COMMON_LEAST_CORE');self.assertEqual(z['epsilon'],'2');self.assertEqual(z['allocation'],['2','2','2'])
 def test_invalid(self):
  d=self.model();del d['worlds']['left']['a'];self.assertRaises(ValueError,run,d)
 def test_fraction(self):
  d=self.model();d['worlds']['left']['a']='1/3';d['worlds']['right']['b']='2/3';z=run(d);self.assertEqual(z['epsilon'],'0')

if __name__=="__main__": unittest.main()
