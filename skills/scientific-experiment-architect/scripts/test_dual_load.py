import unittest
from fractions import Fraction as Q
from hybrid_thermal import (dual_load_admittance, dual_admittance_interval,
    visible_modes_unscaled, Inconsistent)

def fixture(s,Y,k,m):
    return 1+1/(Y*(1/k+1/(s*m)))

class DualLoadTests(unittest.TestCase):
    def test_unknown_contact_eliminated(self):
        s,Y,k,m1,m2=map(Q,(2,7,3,1,4))
        self.assertEqual(dual_load_admittance(s,fixture(s,Y,k,m1),fixture(s,Y,k,m2),m1,m2),(Y,k))
    def test_order_independent(self):
        s,Y,k,m1,m2=map(Q,(2,7,3,1,4))
        self.assertEqual(dual_load_admittance(s,fixture(s,Y,k,m2),fixture(s,Y,k,m1),m2,m1),(Y,k))
    def test_ideal_not_finite_contact(self):
        with self.assertRaises(Inconsistent): dual_load_admittance(Q(1),Q(3,2),Q(2),Q(1),Q(2))
    def test_unequal_contact_detectable_across_two_frequencies(self):
        m1,m2,k1,k2=map(Q,(1,2,3,4));out=[]
        for s in map(Q,(1,2)):
            out.append(dual_load_admittance(s,fixture(s,Q(5),k1,m1),fixture(s,Q(5),k2,m2),m1,m2)[1])
        self.assertNotEqual(*out)
    def test_lumped_unknown_capacity(self):
        self.assertEqual(visible_modes_unscaled([(Q(x),Q(2*x+3)) for x in range(1,5)]),(0,False))
    def test_two_hidden_rates_unknown_capacity(self):
        p=[(Q(x),2*Q(x)+4-Q(1,x+1)-Q(2,x+3)) for x in range(1,9)]
        self.assertEqual(visible_modes_unscaled(p),(2,False))
        self.assertEqual(visible_modes_unscaled(p[:6]),(2,True))
    def test_invalid_shared_order(self):
        self.assertIsNone(dual_admittance_interval(1,(Q(1,2),Q(3,5)),(Q(1,3),Q(1,2)),(Q(1,4),Q(2,5)),1,2))
    def test_exact_interval(self):
        B=Q(3,5);s=Q(2);Y=Q(7);k=Q(3);m1=Q(1);m2=Q(4)
        L1=B/fixture(s,Y,k,m1);L2=B/fixture(s,Y,k,m2)
        self.assertEqual(dual_admittance_interval(s,(B,B),(L1,L1),(L2,L2),m1,m2),(Y,Y))

if __name__=='__main__': unittest.main()
