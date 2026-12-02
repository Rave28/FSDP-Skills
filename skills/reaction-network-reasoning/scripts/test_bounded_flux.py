"""Bounded exact flux certificates for abstract benign pools."""
import unittest
from fractions import Fraction as F
try:
    from bounded_flux import solve
except ModuleNotFoundError:
    solve=None

def case(d=0,u=5,v=3):return dict(S=[[-1,1],[1,-1]],balance=[-d,d],upper=[u,v],target=[1,1])

class Tests(unittest.TestCase):
    def go(self,d):self.assertIsNotNone(solve,'bounded flux operation absent');return solve(d)
    def test_zero_net_not_zero_turnover(self):
        r=self.go(case());self.assertEqual(r['range'],['0','6']);self.assertEqual(r['maximizer'],['3','3'])
    def test_net_measurement_and_cap_identify_boundary(self):
        r=self.go(case(5));self.assertEqual(r['range'],['5','5']);self.assertTrue(r['target_identified'])
    def test_incompatible_physical_bounds(self):self.assertEqual(self.go(case(6))['status'],'NO_ADMISSIBLE_FLUX')
    def test_inconsistent_balances(self):
        d=case();d['balance']=[0,1];self.assertEqual(self.go(d)['status'],'INCONSISTENT_EQUALITIES')
    def test_additional_readout(self):
        d=case();d.update(measurements=[[1,0]],values=[2]);self.assertEqual(self.go(d)['range'],['4','4'])
    def test_independent_interval_oracle(self):
        for u in range(1,5):
            for v in range(1,5):
                for d in range(-v,u+1):
                    r=self.go(case(d,u,v));lo=max(0,d);hi=min(u,v+d)
                    self.assertEqual(list(map(F,r['range'])),[2*lo-d,2*hi-d])
                    for k in ('minimizer','maximizer'):
                        x,y=map(F,r[k]);self.assertEqual(x-y,d);self.assertTrue(0<=x<=u and 0<=y<=v)
    def test_undeclared_dynamic_constraint_rejected(self):
        d=case();d['kinetics']='unknown'
        with self.assertRaises(ValueError):self.go(d)
