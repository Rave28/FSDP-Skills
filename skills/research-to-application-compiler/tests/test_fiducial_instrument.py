import sys,unittest,json,copy,random
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).parents[1]/'scripts'))
from fiducial_instrument import *
EX=Path(__file__).parents[1]/'examples'
class InstrumentTests(unittest.TestCase):
 def case(self):return json.loads((EX/'fiducial-narrow-band.json').read_text())
 def test_exact_interval(self):
  r=solve(self.case());self.assertEqual(r['status'],'UNRESOLVED_BAND');self.assertEqual(r['interval'],[F(99,5),F(101,5)])
 def test_band_and_boundary(self):
  a=self.case();a['target_band']=['99/5','101/5'];self.assertEqual(solve(a)['status'],'WITHIN_CONDITIONAL_BAND');a['target_band']=[0,10];self.assertEqual(solve(a)['status'],'OUTSIDE_CONDITIONAL_BAND')
 def test_stale_config_and_capture(self):
  a=self.case();a['configuration']='v2';r=solve(a);self.assertEqual(r['status'],'RECALIBRATE_REQUIRED');self.assertEqual(len(r['mismatched_readings']),3);a=self.case();a['readings'][0]['capture']='old';self.assertEqual(solve(a)['mismatched_readings'],['zero'])
 def test_small_span(self):
  a=self.case();a['readings'][1]['value']=102;self.assertEqual(solve(a)['status'],'UNRESOLVED_DENOMINATOR')
 def test_incompatible_bracket(self):
  a=self.case();a['readings'][2]['value']=800;self.assertEqual(solve(a)['status'],'INCOMPATIBLE_BRACKET_MODEL')
 def test_common_affine_transform(self):
  a=self.case();b=copy.deepcopy(a)
  for r in b['readings']:r['value']=7*r['value']+53;r['error_radius']=7*r['error_radius']
  self.assertEqual(solve(a)['interval'],solve(b)['interval'])
 def test_interior_and_endpoint_witness(self):
  rng=random.Random(33)
  for _ in range(60):
   a=self.case();a['readings'][2]['value']=rng.randint(120,480);r=solve(a);lo,hi=r['interval'];self.assertLessEqual(lo,hi)
   for _ in range(20):
    x=[F(v['value'])+F(rng.randint(-10,10),10) for v in a['readings']];actual=40*(x[2]-x[0])/(x[1]-x[0]);self.assertLessEqual(lo,actual);self.assertLessEqual(actual,hi)
   for v in r['unrestricted_extrema']:
    x=v['corrected_readings'];self.assertEqual(v['value'],40*(x[2]-x[0])/(x[1]-x[0]))
 def test_negative_radius(self):
  a=self.case();a['readings'][0]['error_radius']=-1
  with self.assertRaises(ValueError):solve(a)
if __name__=='__main__':unittest.main()
