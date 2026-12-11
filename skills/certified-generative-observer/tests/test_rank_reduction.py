"""Independent exact acceptance examples for uniform-grid rank reduction."""
import sys, unittest
from pathlib import Path
from fractions import Fraction as F
import sympy as S
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from rank_reduction import solve, robust_vertices

def raw(m,r,qs=None):
    qs=qs or [F(i+1,r+2) for i in range(r+1)]
    return [str(sum((i+1)*q**k for i,q in enumerate(qs)) + sum(F(j+2,3)*k**j for j in range(m))) for k in range(m+2*r+1)]

def case(m=1,r=2):return {'m':m,'r':r,'raw':raw(m,r),'support':['0','1']}

class RankReduction(unittest.TestCase):
    def check_model(self,c,d):
        Q=S.Rational; m=c['m']; r=c['r']; A=S.Matrix(d['metric']); T=S.Matrix(d['multiplication']); e=S.eye(r)[:,0]
        w=(S.eye(r)-T)**(-m)*e; poly=list(map(Q,d['polynomial_monomial']))
        for k,y in enumerate(c['raw']):
            fit=(e.T*A*T**k*w)[0]+sum(a*k**j for j,a in enumerate(poly));self.assertEqual(Q(y)-fit,(-1)**k*Q(d['distance']))
        self.assertEqual(A*T,(A*T).T)
        self.assertTrue((A*(T-Q(c['support'][0])*S.eye(r))).is_positive_definite)
        self.assertTrue((A*(Q(c['support'][1])*S.eye(r)-T)).is_positive_definite)
        self.assertEqual(d['rank'],r)

    def test_r1_exact_ex14_reduction(self):
        c={'m':1,'r':1,'raw':['1','1/2','5/16','7/32'],'support':['0','1']};d=solve(c)
        a,b,h=map(F,['1/2','3/16','3/32']);self.assertEqual(F(d['distance']),(a*h-b*b)/(2*(a+2*b+h)));self.check_model(c,d)
    def test_higher_r_and_nuisance(self):
        for m,r in [(0,2),(1,2),(2,3),(4,4)]:
            with self.subTest(m=m,r=r):self.check_model(case(m,r),solve(case(m,r)))
    def test_narrow_support(self):
        c=case(1,2);c['support']=['1/8','7/8'];self.check_model(c,solve(c))
    def test_scale_equivariance(self):
        c=case();a=solve(c);b=solve({**c,'raw':[str(7*F(y)) for y in c['raw']]});self.assertEqual(F(b['distance']),7*F(a['distance']))
    def test_exact_polynomial_cancellation(self):
        c=case(2,2);a=solve(c);b=solve({**c,'raw':[str(F(y)+17+9*k) for k,y in enumerate(c['raw'])]});self.assertEqual(a['distance'],b['distance'])
    def test_robust_min_vertex(self):
        c=case();V=[c['raw'],[str(2*F(y)) for y in c['raw']]];d=robust_vertices({'m':1,'r':2,'support':['0','1'],'vertices':V});self.assertEqual(d['distance'],solve(c)['distance']);self.assertEqual(d['minimizing_vertices'],[0]);
    def test_rank_deficient_rejected_not_zero_claim(self):
        c=case(0,2);c['raw']=[str(F(1,2)**k) for k in range(5)]
        with self.assertRaises(ValueError):solve(c)
    def test_outside_support_rejected(self):
        c=case();c['support']=['1/2','3/4']
        with self.assertRaises(ValueError):solve(c)
    def test_schema_strict(self):
        for c in [{**case(),'closed':True},{**case(),'m':True},{**case(),'raw':[1.0]*6},{**case(),'support':['0','2']},{**case(),'r':0},{**case(),'raw':['1']}]:
            with self.subTest(c=c):
                with self.assertRaises(ValueError):solve(c)
    def test_robust_bad_vertex_rejected(self):
        c=case(0,2);V=[c['raw'],[str(F(1,2)**k) for k in range(5)]]
        with self.assertRaises(ValueError):robust_vertices({'m':0,'r':2,'support':['0','1'],'vertices':V})
if __name__=='__main__':unittest.main()
