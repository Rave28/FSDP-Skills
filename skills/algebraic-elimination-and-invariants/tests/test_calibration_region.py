import json, random, sys, unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from calibration_region import solve, interval, power

def ex(name):return json.loads((ROOT/'examples'/name).read_text())
class Calibration(unittest.TestCase):
    def test_sign(self):
        r=solve(ex('calibration-sign.json'));self.assertEqual(len(r['target_outer_union']),2);self.assertEqual(r['status'],'NONEMPTY_WITNESSED');self.assertLess(r['target_outer_union'][0][1],0);self.assertGreater(r['target_outer_union'][1][0],0);self.assertLessEqual(r['target_outer_union'][1][0],1);self.assertGreaterEqual(r['target_outer_union'][1][1],F(11,10))
    def test_shared(self):
        r=solve(ex('calibration-shared.json'));a,b=r['target_outer_union'][0];self.assertLessEqual(a,F(19,10));self.assertGreaterEqual(b,F(21,10));self.assertLess(b-a,F(1,2))
    def test_empty(self):
        d=ex('calibration-sign.json');d['observations'][0]['range']=[5,6];self.assertEqual(solve(d)['status'],'INFEASIBLE_PROVED')
    def test_budget_keeps_outer(self):
        d=ex('calibration-sign.json');d['max_boxes']=1;r=solve(d);self.assertGreater(r['unprocessed'],0);self.assertEqual(r['target_outer_union'],[(F(-2),F(2))])
    def test_nonempty_unresolved(self):
        d=ex('calibration-sign.json');d['observations'][0]['range']=[2,2];r=solve(d);self.assertEqual(r['status'],'NONEMPTINESS_UNRESOLVED');self.assertEqual(len(r['target_outer_union']),2)
    def test_interval_sample_oracle(self):
        rng=random.Random(1503)
        for _ in range(100):
            b=[tuple(sorted((F(rng.randrange(-4,5)),F(rng.randrange(-4,5))))) for j in range(2)];p=[(F(rng.randrange(-4,5)),(rng.randrange(5),rng.randrange(5))) for i in range(5)];l,u=interval(p,b)
            for x,y in product(*[[a+(z-a)*F(k,4) for k in range(5)] for a,z in b]):
                v=sum(c*x**e[0]*y**e[1] for c,e in p);self.assertTrue(l<=v<=u)
    def test_random_feasible_points_covered(self):
        rng=random.Random(1504)
        for _ in range(40):
            x=F(rng.randrange(-4,5),2);y=F(rng.randrange(-4,5),2);z=x*y+x*x
            d={'variables':['x','y'],'box':[[-2,2],[-2,2]],'observations':[{'poly':[[1,[1,1]],[1,[2,0]]],'range':[str(z-F(1,10)),str(z+F(1,10))]}],'target':[[1,[0,1]]],'max_depth':8,'max_boxes':200};r=solve(d);self.assertTrue(any(a<=y<=b for a,b in r['target_outer_union']));self.assertTrue(any(row['box'][0][0]<=x<=row['box'][0][1] and row['box'][1][0]<=y<=row['box'][1][1] for row in r['retained']))
    def test_invalid(self):
        d=ex('calibration-sign.json');d['box']=[[2,-2]];self.assertRaises(ValueError,solve,d)
        d=ex('calibration-sign.json');d['target']=[[1,[-1]]];self.assertRaises(ValueError,solve,d)
        d=ex('calibration-sign.json');d['target']=[[1.0,[1]]];self.assertRaises(ValueError,solve,d)
