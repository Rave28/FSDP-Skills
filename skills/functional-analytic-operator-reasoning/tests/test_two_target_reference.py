import sys,unittest
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from two_target_reference import solve

class TestSharedReference(unittest.TestCase):
 def case(self, **updates):
  d=dict(regime='exact_unit_targets_residual_euclidean_ball',r_squared='16',s_squared='0',g1=['1','0'],g2=['3/5','4/5'])
  d.update(updates);return solve(d)
 def test_sharp_bisector(self):
  self.assertEqual(self.case()['optimum_worst_squared'],'16/5')
 def test_either_target(self):
  self.assertEqual(self.case(direction=['1','0'])['selected_worst_squared'],'256/25')
 def test_conditional(self):
  self.assertEqual(self.case(s_squared='4')['selected_worst_squared'],'12/5')
 def test_antiparallel(self):
  self.assertEqual(self.case(g2=['-1','0'])['optimum_worst_squared'],'0')
 def test_orthogonal(self):
  self.assertEqual(self.case(g2=['0','1'])['optimum_worst_squared'],'8')
 def test_saturated(self):
  self.assertEqual(self.case(s_squared='16')['selected_worst_squared'],'0')
 def test_incompatible(self):
  for d in (dict(s_squared='17'),dict(r_squared='-1'),dict(s_squared='-1')):
   with self.assertRaises(ValueError):self.case(**d)
 def test_reject_nonunit_or_zero(self):
  for d in (dict(g2=['1','1']),dict(direction=['0','0']),dict(g2=['1'])):
   with self.assertRaises(ValueError):self.case(**d)
 def test_reject_changed_regime(self):
  with self.assertRaises(ValueError):self.case(regime='noisy')
 def test_direction_scaling(self):
  self.assertEqual(self.case(direction=['2','1']),self.case(direction=['4','2']))
