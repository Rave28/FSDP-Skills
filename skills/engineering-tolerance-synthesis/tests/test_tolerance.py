import unittest,sys,pathlib,json,random,itertools
from fractions import Fraction as F
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from tolerance import run

def example(n):return json.loads((pathlib.Path(__file__).resolve().parents[1]/'examples'/n).read_text())
class ToleranceTests(unittest.TestCase):
 def test_shared(self):
  r=run(example('shared-datum.json'));self.assertEqual(r['selected_halfwidths'][0],2);self.assertEqual(r['objective'],3)
 def test_center(self):
  r=run(example('centering.json'));self.assertEqual(r['nominal_adjustment_interval'],[2,2]);self.assertEqual(r['objective'],1)
 def test_infeasible(self):self.assertEqual(run(example('infeasible.json'))['status'],'NO_FEASIBLE_OFFERED_TIERS')
 def test_negative_sensitivity(self):
  d=example('centering.json');d['sensitivity']=[[-1],[1]];r=run(d);self.assertEqual(r['functional_bounds'][0]['upper_primitive_witness'],[-1])
 def test_zero_weight(self):
  d=example('centering.json');d['weights']=[0]
  with self.assertRaises(ValueError):run(d)
 def test_reversed(self):
  d=example('centering.json');d['limits'][0]=[3,1]
  with self.assertRaises(ValueError):run(d)
 def test_negative_tier(self):
  d=example('centering.json');d['tiers']=[[-1]]
  with self.assertRaises(ValueError):run(d)
 def test_generated_corner_reference(self):
  rng=random.Random(119)
  for _ in range(80):
   b=[rng.randrange(-2,3) for i in range(2)];c=[rng.randrange(-2,3) for i in range(2)];A=[[rng.randrange(-2,3) for j in range(2)] for i in range(2)];d={'design_interval':[-2,2],'nominal':b,'adjustment':c,'sensitivity':A,'limits':[[-2,2],[-2,2]],'tiers':[[0,'1/2',1]]*2};r=run(d);best=None
   for t in itertools.product([F(0),F(1,2),F(1)],repeat=2):
    l,u=F(-2),F(2);ok=True
    for s in itertools.product([-1,1],repeat=2):
     for row,bi,ci in zip(A,b,c):
      f=bi+sum(a*sg*v for a,sg,v in zip(row,s,t))
      if ci==0:ok&=-2<=f<=2
      else:
       z=sorted([F(-2-f,ci),F(2-f,ci)]);l=max(l,z[0]);u=min(u,z[1])
    if ok and l<=u:best=max(best if best is not None else F(0),sum(t))
   self.assertEqual(best,r.get('objective'))
if __name__=='__main__':unittest.main()
