import unittest,sys,pathlib,json,random,itertools
from fractions import Fraction as F
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from linear_certificate import run

def example(n):return json.loads((pathlib.Path(__file__).resolve().parents[1]/'examples'/n).read_text())
class LinearTests(unittest.TestCase):
 def test_scaled(self):
  r=run(example('scaled-box.json'));self.assertEqual(r['status'],'CERTIFIED_UNIQUE_ALL_BOX_MATRICES');self.assertLess(F(r['weighted_norm']),1);self.assertGreater(sum(map(F,r['comparison_matrix'][0])),1)
 def test_dual(self):self.assertEqual(run(example('target-dual.json'))['target']['intersection'],['0','0'])
 def test_uncertified(self):self.assertEqual(run(example('uncertified.json'))['status'],'NOT_CERTIFIED')
 def test_singular_nominal(self):self.assertEqual(run({'A':[[0]],'b':[0],'x':[0]})['status'],'NOT_CERTIFIED')
 def test_bad_scale(self):
  d=example('scaled-box.json');d['scale']=[1,1];self.assertEqual(run(d)['status'],'NOT_CERTIFIED')
 def test_zero_residual(self):
  r=run({'A':[[2,1],[1,3]],'b':[3,4],'x':[1,1]});self.assertEqual(r['component_error_bound'],['0','0'])
 def test_negative_radius(self):
  with self.assertRaises(ValueError):run({'A':[[1]],'b':[0],'x':[0],'A_radius':[[-1]]})
 def test_dual_without_target(self):
  with self.assertRaises(ValueError):run({'A':[[1]],'b':[0],'x':[0],'dual':[1]})
 def test_generated_uncertain_corners(self):
  rng=random.Random(117)
  for _ in range(20):
   a,b,c,d=F(3),F(rng.randint(-2,2),4),F(rng.randint(-2,2),4),F(2)
   u,v=F(rng.randint(-4,4)),F(rng.randint(-4,4));x0=[F(rng.randint(-1,1)),F(rng.randint(-1,1))];h=F(1,10)
   r=run({'A':[[str(a),str(b)],[str(c),str(d)]],'b':[str(u),str(v)],'x':list(map(str,x0)),'A_radius':[[str(h)]*2]*2,'b_radius':[str(h)]*2,'target':[1,-2]})
   self.assertEqual(r['status'],'CERTIFIED_UNIQUE_ALL_BOX_MATRICES');B=list(map(F,r['component_error_bound']));L,U=map(F,r['target']['intersection'])
   for s in itertools.product([-1,1],repeat=6):
    aa,bb,cc,dd,uu,vv=[z+h*k for z,k in zip([a,b,c,d,u,v],s)];det=aa*dd-bb*cc;y=[(dd*uu-bb*vv)/det,(aa*vv-cc*uu)/det]
    self.assertTrue(all(abs(t-z)<=k for t,z,k in zip(y,x0,B)));self.assertLessEqual(L,y[0]-2*y[1]);self.assertLessEqual(y[0]-2*y[1],U)
if __name__=='__main__':unittest.main()
