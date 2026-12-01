import unittest,sys,json,copy
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from fiducial_instrument import solve
class TestFiducial(unittest.TestCase):
 def setUp(self):self.d=json.loads((ROOT/'examples/fiducial-wide-band.json').read_text())
 def test_exact_interval(self):
  r=solve(self.d);self.assertEqual(r['interval'],[F(99,5),F(101,5)]);self.assertEqual(r['status'],'WITHIN_CONDITIONAL_BAND')
 def test_narrow_band(self):
  self.d['target_band']=['199/10','201/10'];self.assertEqual(solve(self.d)['status'],'UNRESOLVED_BAND')
 def test_stale_reference(self):
  self.d['configuration']='r2';self.assertEqual(solve(self.d)['status'],'RECALIBRATE_REQUIRED')
 def test_stale_capture(self):
  self.d['readings'][1]['capture']='other';self.assertEqual(solve(self.d)['status'],'RECALIBRATE_REQUIRED')
 def test_affine_invariance(self):
  for row in self.d['readings']:row['value']=3*row['value']+7;row['error_radius']*=3
  self.assertEqual(solve(self.d)['interval'],[F(99,5),F(101,5)])
 def test_denominator_crosses_zero(self):
  self.d['readings'][1]['value']=101;self.assertEqual(solve(self.d)['status'],'UNRESOLVED_DENOMINATOR')
 def test_incompatible_bracket(self):
  self.d['readings'][2]['value']=600;self.assertEqual(solve(self.d)['status'],'INCOMPATIBLE_BRACKET_MODEL')
 def test_negative_radius_rejected(self):
  self.d['readings'][0]['error_radius']=-1
  with self.assertRaises(ValueError):solve(self.d)
 def test_extreme_witness(self):
  for w in solve(self.d)['unrestricted_extrema']:
   a,b,c=w['corrected_readings'];self.assertEqual(w['value'],40*(c-a)/(b-a))
 def test_shared_error_not_separate_interval(self):
  # Same zero coordinate occurs in both differences.
  self.assertNotEqual(solve(self.d)['interval'][0],F(40*198,402))
if __name__=='__main__':unittest.main()
