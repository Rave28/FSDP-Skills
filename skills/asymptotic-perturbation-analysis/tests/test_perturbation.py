import math, random, sys, unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from perturbation import solve, load, power

T=[[0,3,1],[1,1,1],[2,0,-1]]
class PerturbationTests(unittest.TestCase):
    def test_leading_minimum(self):
        r=solve(dict(mode='balances',terms=T)); self.assertEqual([a['p'] for a in r['candidates']],['1/2','1']);self.assertEqual(r['candidates'][0]['nonzero_real_leading_roots'],[]); self.assertEqual(r['candidates'][1]['nonzero_real_leading_roots'][0]['multiplicity'],1)
    def test_fractional_and_negative_scale(self):
        r=solve(dict(mode='balances',terms=[[2,2,1],[0,0,-1]]));self.assertEqual(r['candidates'][0]['p'],'-1');self.assertEqual(len(r['candidates'][0]['nonzero_real_leading_roots']),2)
        r=solve(dict(mode='balances',terms=[[0,2,1],[1,0,-1]]));self.assertEqual(r['candidates'][0]['p'],'1/2')
    def test_multiple_is_not_branch(self):
        r=solve(dict(mode='balances',terms=[[0,2,1],[1,1,-2],[2,0,1],[3,0,1]]));x=r['candidates'][0]['nonzero_real_leading_roots'][0];self.assertEqual(x['multiplicity'],2);self.assertFalse(x['local_real_branch_by_simple_root'])
    def test_monomial_cancellation(self):
        self.assertEqual(solve(dict(mode='balances',terms=[[0,1,1],[0,1,-1],[0,2,1]]))['candidates'],[])
        with self.assertRaises(ValueError):solve(dict(mode='balances',terms=[[0,1,1],[0,1,-1]]))
    def test_branch_uniform(self):
        d=dict(mode='branch',terms=T,p=1,c=1,radius='1/4',s_max='1/4');r=solve(d);self.assertEqual(r['status'],'UNIFORM_BRANCH_CERTIFIED');self.assertEqual(r['y_error_constant'],'1');self.assertEqual(r['epsilon_max'],'1/4')
        for s in [1e-6,.001,.05,.25]:
            l,h=.75,1.25
            for _ in range(60):
                mid=(l+h)/2
                if mid-1+s*mid**3<0:l=mid
                else:h=mid
            self.assertLessEqual(abs((l+h)/2-1),s+1e-14)
    def test_branch_negative_derivative_and_exact_residual(self):
        r=solve(dict(mode='branch',terms=[[1,0,1],[0,1,-1]],p=1,c=1,radius='1/2',s_max='1/2'));self.assertEqual(r['status'],'UNIFORM_BRANCH_CERTIFIED');self.assertEqual(r['y_error_constant'],'0')
    def test_inconclusive_not_failure(self):
        r=solve(dict(mode='branch',terms=T,p=1,c=1,radius='1/100',s_max='1/4'));self.assertEqual(r['status'],'INCONCLUSIVE_CERTIFICATE');self.assertFalse(r['existence_uniqueness_in_stated_interval'])
    def test_wrong_leading_root(self):
        with self.assertRaises(ValueError):solve(dict(mode='branch',terms=T,p=1,c=2,radius='1/4',s_max='1/4'))
    def test_even_power_interval(self):self.assertEqual(power((F(-2),F(1)),2),(0,4))
    def test_boundary_bounds(self):
        d=dict(mode='boundary_layer',delta='1/10',forcing=[0,0,0,0,1],left=1,right=0,order=0)
        self.assertEqual(solve(d)['uniform_absolute_error_upper_bound'],'3/25')
        self.assertEqual(solve(dict(d,order=1))['uniform_absolute_error_upper_bound'],'3/1250')
        self.assertEqual(solve(dict(d,order=2))['status'],'EXACT_BOUNDARY_MATCHED_SOLUTION')
    def test_boundary_analytic_composite_sample(self):
        rng=random.Random(29)
        def u(r,x,d):
            p=sum(float(F(v))*x**i for i,v in enumerate(r['outer_polynomial']));a,b=map(lambda v:float(F(v)),r['boundary_mismatch']);q=math.exp(-1/d)
            return p+(a-q*b)/(1-q*q)*math.exp(-x/d)+(b-q*a)/(1-q*q)*math.exp(-(1-x)/d)
        for _ in range(12):
            d=dict(mode='boundary_layer',delta='1/5',forcing=[rng.randrange(-4,5) for _ in range(7)],left=rng.randrange(-3,4),right=rng.randrange(-3,4),order=1)
            r=solve(d);truth=solve(dict(d,order=3));bound=float(F(r['uniform_absolute_error_upper_bound']))
            self.assertAlmostEqual(u(r,0,.2),d['left']);self.assertAlmostEqual(u(r,1,.2),d['right'])
            for j in range(101):self.assertLessEqual(abs(u(r,j/100,.2)-u(truth,j/100,.2)),bound+1e-10)
    def test_malformed(self):
        for s in ['{"mode":"a","mode":"b"}','{"x":Infinity}']:
            with self.assertRaises(ValueError):load(s)
        with self.assertRaises(ValueError):solve(dict(mode='boundary_layer',delta=0,forcing=[1],left=0,right=0,order=0))
        with self.assertRaises(ValueError):solve(dict(mode='balances',terms=[[0,1,1.2]]))

if __name__=='__main__':unittest.main()
