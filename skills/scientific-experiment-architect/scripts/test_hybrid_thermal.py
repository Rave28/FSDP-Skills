import unittest
from fractions import Fraction as Q
from hybrid_thermal import (local_admittance, recover_two_node, recover_hybrid,
    visible_modes, coupling_interval, lumped_candidates, network_response,
    load_response, Inconsistent)

class Tests(unittest.TestCase):
    def test_load_ratio(self):
        self.assertEqual(local_admittance(Q(1),Q(3,10),Q(1,5),Q(2)),Q(1))
    def test_recover_single_hidden_mode(self):
        s=[Q(1),Q(2),Q(4)]
        self.assertEqual(recover_two_node([(x,3-Q(2)/(x+2)) for x in s]),(Q(2),Q(3),Q(2)))
    def test_lumped_detection(self):
        self.assertIsNone(recover_two_node([(Q(x),Q(2)) for x in (1,2,4)]))
    def test_nonmonotone_rejected(self):
        with self.assertRaises(Inconsistent): recover_two_node([(Q(1),Q(3)),(Q(2),Q(2)),(Q(3),Q(1))])
    def test_extra_point_rejects_wrong_one_mode_fit(self):
        with self.assertRaises(Inconsistent): recover_two_node([(Q(x),4-Q(1)/(x+1)-Q(2)/(x+3)) for x in (1,2,3,4)])
    def test_rank(self):
        self.assertEqual(visible_modes([(Q(x),4-Q(1)/(x+1)-Q(2)/(x+3)) for x in range(1,7)]), (2,False))
    def test_rank_lower_bound(self):
        self.assertEqual(visible_modes([(Q(x),4-Q(1)/(x+1)-Q(2)/(x+3)) for x in range(1,5)]), (2,True))
    def test_hybrid_recovery(self):
        samples=[]
        for s in map(Q,(1,2,4,5)):
            d=1+Q(4,3)*s+Q(1,3)*s*s
            dl=1+2*s+Q(2,3)*s*s
            p=(1+Q(1,2)*s)*(1+Q(2,3)*s)
            b=1/(d*p); l=1/(dl*p)
            r=b*(1+Q(1,3)*( (1+s/2)*(1+s/2)-1))
            samples.append((s,b,l,r))
        self.assertEqual(recover_hybrid(samples,Q(2)), (Q(2),Q(2),Q(1),Q(1,2),Q(2,3),Q(1,3)))
    def test_lumped_ambiguity(self):
        self.assertEqual(lumped_candidates(Q(3),Q(2),Q(1)),[(Q(1),Q(2),Q(1)),(Q(2),Q(1),Q(1,2))])
    def test_lumped_known_fraction(self):
        self.assertEqual(lumped_candidates(Q(3),Q(2),Q(1),Q(1,2)),[(Q(2),Q(1),Q(1,2))])
    def test_interval(self):
        z=coupling_interval(Q(1),(Q(3,10),Q(3,10)),(Q(1,5),Q(1,5)),Q(2))
        self.assertEqual(z,(Q(1),Q(1)))
    def test_zero_ratio_margin(self):
        self.assertIsNone(coupling_interval(Q(1),(Q(1,5),Q(3,10)),(Q(1,5),Q(1,4)),Q(2)))
    def test_network_load(self):
        G=((Q(2),Q(-1)),(Q(-1),Q(2))); C=(Q(1),Q(1))
        base=network_response(G,C,0,1,Q(1)); loaded=network_response(G,(Q(1),Q(2)),0,1,Q(1))
        self.assertEqual(loaded,load_response(base,G,C,1,Q(1),Q(2)))

if __name__=='__main__': unittest.main()
