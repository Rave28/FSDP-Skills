import unittest,sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from interpolation_budget import solve

def row(p,q,t,L=1):return {'inner':str(p),'outer':str(q),'target':str(t),'gap':str(L)}
class BudgetTests(unittest.TestCase):
 def test_source(self):
  r=solve([row('1/8',1,'1/4')]);self.assertEqual(r['upper'],'1/6');self.assertEqual(r['status'],'FEASIBLE')
 def test_lower(self):self.assertEqual(solve([row(2,0,1)])['lower'],'1')
 def test_conflict(self):self.assertEqual(solve([row(0,3,1),row(2,0,1)])['status'],'INFEASIBLE')
 def test_joint_point(self):
  r=solve([row(0,2,1),row(2,0,1)]);self.assertEqual((r['lower'],r['upper'],r['witness']),('1','1','1'))
 def test_zero_not_admitted(self):self.assertEqual(solve([row(1,2,1)])['status'],'INFEASIBLE')
 def test_constant_violation(self):self.assertEqual(solve([row(2,1,1)])['status'],'INFEASIBLE')
 def test_constant_ok(self):self.assertIsNone(solve([row(0,1,1)])['upper'])
 def test_negative_exponents(self):self.assertEqual(solve([row(-3,-1,-2)])['upper'],'1')
 def test_bad_gap(self):
  with self.assertRaises(ValueError):solve([row(0,1,'1/2',0)])
 def test_empty(self):
  with self.assertRaises(ValueError):solve([])
 def test_bad_float(self):
  with self.assertRaises(ValueError):solve([dict(inner=0.5,outer=1,target=1,gap=1)])
 def test_inequality_at_witness(self):
  for p in range(-2,3):
   for q in range(-2,3):
    for t in range(-2,3):
     r=solve([row(p,q,t,2)])
     if r['status']=='FEASIBLE':
      x=F(r['witness']);self.assertGreater(x,0);self.assertLessEqual((2*p+q*x)/(2+x),t)
if __name__=='__main__':unittest.main()
