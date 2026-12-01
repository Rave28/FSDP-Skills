import json,random,sys,unittest
from pathlib import Path
from fractions import Fraction as F
import sympy as S
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from signal_design import solve
from common import unique_pairs,q
E=Path(__file__).resolve().parents[1]/'examples'
def example(n):return json.loads((E/n).read_text())
class TestSignal(unittest.TestCase):
 def test_fir(self):
  o=solve(example('fir.json')); self.assertEqual(o['weights'],[F(2,5),F(2,5),F(1,10),F(1,10)]);self.assertEqual(o['variance'],F(2,5));self.assertEqual(o['estimate'],3);self.assertEqual(o['quarter_frequency_response'][2],[0,0])
 def test_equal_weights_comparison(self):
  o=solve(example('fir.json'));self.assertLess(o['variance'],F(5,8))
 def test_alias(self):
  o=solve(example('aliased.json'));self.assertEqual(o['status'],'TARGET_NOT_IDENTIFIED');self.assertEqual(sum(o['null_witness']),0);self.assertEqual(o['null_witness'][0],1)
 def test_deconvolution(self):
  o=solve(example('deconvolution.json'));self.assertEqual(o['estimate'],-1);self.assertEqual(o['weights'],[1,0,-1]);self.assertEqual(o['variance'],2)
 def test_target_only(self):
  d=example('aliased.json');d['target']=[1,1];self.assertEqual(solve(d)['weights'],[F(1,2),F(1,2)])
 def test_zero_operator(self):
  d={'mode':'linear','operator':[[0],[0]],'target':[0],'covariance':[[1,0],[0,1]]};self.assertEqual(solve(d)['variance'],0)
 def test_impossible_fir(self):
  d=example('fir.json');d['constraints'][0]['imag']=1;self.assertEqual(solve(d)['status'],'INCOMPATIBLE_FILTER_CONSTRAINTS')
 def test_correlated_covariance(self):
  d={'mode':'linear','operator':[[1],[1]],'target':[1],'covariance':[[2,1],[1,3]]};o=solve(d);self.assertEqual(o['weights'],[F(2,3),F(1,3)]);self.assertEqual(o['variance'],F(5,3))
 def test_bad_covariance(self):
  d=example('aliased.json');d['covariance']=[[1,1],[1,1]]
  with self.assertRaises(ValueError):solve(d)
 def test_bad_indices(self):
  d=example('deconvolution.json');d['sample_indices']=[0,0,2]
  with self.assertRaises(ValueError):solve(d)
 def test_moment_constraints(self):
  d={'mode':'fir','taps':3,'constraints':[{'kind':'moment','degree':0,'value':0},{'kind':'moment','degree':1,'value':1}],'covariance':[[1,0,0],[0,1,0],[0,0,1]]};self.assertEqual(solve(d)['weights'],[F(-1,2),0,F(1,2)])
 def test_generated_exact_optimality(self):
  rng=random.Random(5001)
  for _ in range(40):
   a=S.Matrix([[rng.randint(-3,3) for j in range(3)] for i in range(5)]); w0=S.Matrix([rng.randint(-3,3) for i in range(5)]);c=a.T*w0
   r=S.diag(*[rng.randint(1,5) for i in range(5)])
   d={'mode':'linear','operator':[[int(v) for v in row] for row in a.tolist()],'target':[int(v) for v in c],'covariance':[[int(v) for v in row] for row in r.tolist()]};o=solve(d);w=S.Matrix(o['weights'])
   self.assertEqual(a.T*w,c);self.assertEqual((w.T*r*w)[0],o['variance']);self.assertLessEqual((w.T*r*w)[0],(w0.T*r*w0)[0]);self.assertEqual((w0.T*r*w0-w.T*r*w)[0],((w0-w).T*r*(w0-w))[0])
 def test_bad_numeric(self):
  for x in [True,'sqrt(2)','1e999','NaN','1/0']:
   with self.assertRaises((ValueError,ArithmeticError)):q(x)
 def test_duplicate_fields(self):
  with self.assertRaises(ValueError):unique_pairs([('x',1),('x',2)])
if __name__=='__main__':unittest.main()
