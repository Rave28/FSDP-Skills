import unittest,sys,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from constitutive import solve,interp,integral

M=[{'length':1,'area':1,'law':[[0,0],[1,2],[2,3]]},{'length':1,'area':1,'law':[[0,0],[1,1],[3,5]]}]
class Test(unittest.TestCase):
    def test_series(self):
        r=solve({'mode':'series','members':M,'displacement':3});self.assertEqual(r['force'],F(7,3));self.assertEqual(r['energy_from_member_lower_knots'],F(10,3));self.assertEqual(r['tangent_left_right'],[F(2,3)]*2)
    def test_kink(self):self.assertEqual(solve({'mode':'series','members':M,'displacement':'5/2'})['tangent_left_right'],[1,F(2,3)])
    def test_parallel(self):self.assertEqual(solve({'mode':'parallel','members':M,'displacement':1})['tangent_left_right'],[3,3])
    def test_area_length(self):
        r=solve({'mode':'series','members':[{'length':2,'area':3,'law':[[0,0],[1,4]]},{'length':3,'area':2,'law':[[0,0],[1,5]]}],'displacement':1});self.assertEqual(r['force'],F(15,7))
    def test_domain(self):self.assertEqual(solve({'mode':'series','members':M,'displacement':5})['status'],'OUTSIDE_COMPATIBLE_DOMAIN')
    def test_disjoint_force(self):self.assertEqual(solve({'mode':'series','members':[{'length':1,'area':1,'law':[[0,0],[1,1]]},{'length':1,'area':1,'law':[[0,2],[1,3]]}],'displacement':1})['status'],'NO_COMMON_FORCE_DOMAIN')
    def test_reject_softening_in_monotone_mode(self):
        with self.assertRaises(ValueError):solve({'mode':'series','members':[{'length':1,'area':1,'law':[[0,2],[1,1]]}],'displacement':0})
    def test_relax(self):
        r=solve({'mode':'relax','energy':[[-1,0],[0,2],[1,0]],'mean':0});self.assertEqual(r['gain'],2);self.assertEqual(r['fractions'],[F(1,2)]*2)
    def test_convex(self):self.assertEqual(solve({'mode':'relax','energy':[[-1,1],[0,0],[1,1]],'mean':'1/3'})['gain'],0)
    def test_hull_oracle_80(self):
        rng=random.Random(35)
        for _ in range(80):
            p=[[i,rng.randrange(-3,10)] for i in range(5)];x=F(rng.randrange(0,17),4);r=solve({'mode':'relax','energy':p,'mean':str(x)})
            cand=[a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in itertools.combinations(p,2) if a[0]<=x<=b[0]];self.assertEqual(r['energy'],min(cand))
    def test_series_linear_60(self):
        rng=random.Random(36)
        for _ in range(60):
            params=[(rng.randrange(1,5),rng.randrange(1,5),rng.randrange(1,5)) for _ in range(3)];m=[{'length':L,'area':A,'law':[[0,0],[10,10*k]]} for L,A,k in params];K=1/sum(F(L,A*k) for L,A,k in params)
            r=solve({'mode':'series','members':m,'displacement':1});self.assertEqual(r['force'],K);self.assertEqual(r['energy_from_member_lower_knots'],K/2)
if __name__=='__main__':unittest.main()
