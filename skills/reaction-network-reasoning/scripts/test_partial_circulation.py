import unittest
from fractions import Fraction as F
from partial_circulation import analyze, access_ceiling, evaluate, gauge_decoder

C8=[(i,i+1) for i in range(7)]+[(0,7)]
E=C8+[(0,8),(8,9),(0,9)]
C=[int(i in (3,4,5)) for i in range(10)]
T=[1]+[0]*(len(E)-1)
class Tests(unittest.TestCase):
    def test_remote_target_two_readouts(self):
        r=analyze(10,E,C,[(1,5),(1,6)],T)
        self.assertTrue(r['identified']); self.assertEqual(r['decoder'],['1','1'])
        self.assertEqual(evaluate(r['decoder'],['-0.07','0.13']),F(3,50))
    def test_other_cycle_unresolved(self):
        r=analyze(10,E,C,[(1,5),(1,6)],[0]*8+[1,0,0]); self.assertFalse(r['identified']); self.assertNotEqual(F(r['target_change']),0)
    def test_one_readout_not_enough(self):
        for j in (5,6): self.assertFalse(analyze(10,E,C,[(1,j)],T)['identified'])
    def test_two_crossings(self):
        r=analyze(10,E,C,[(1,j) for j in (2,3,5,6)],T)
        self.assertTrue(r['identified'])
        self.assertEqual(evaluate(r['decoder'],['0.07','-0.13','-0.07','0.13']),F(3,50))
    def test_all_incoming_ceiling(self):
        # square with opposite observed vertices: even full incoming data cannot recover K
        e=[(0,1),(1,2),(2,3),(0,3)]
        self.assertFalse(access_ceiling(4,e,range(4),[0,2],[1,0,0,0])['identified'])
        self.assertTrue(access_ceiling(4,e,range(4),[0,1],[1,0,0,0])['identified'])
    def test_no_labels(self):
        self.assertFalse(access_ceiling(4,[(0,1),(1,2),(2,3),(0,3)],[],range(4),[1,0,0,0])['identified'])
    def test_bridge_zero(self):
        self.assertTrue(analyze(3,[(0,1),(1,2)],[0]*3,[],[1,0])['identified'])
    def test_triangle_binary(self):
        self.assertFalse(analyze(3,[(0,1),(0,2),(1,2)],[0,1,0],[(1,j) for j in range(3)],[1,0,0])['identified'])
    def test_triangle_ternary(self):
        self.assertTrue(analyze(3,[(0,1),(0,2),(1,2)],[0,1,2],[(0,1),(1,0)],[1,0,0])['identified'])
    def test_unmeasured_color_group_merges(self):
        e=[(0,1),(0,2),(1,2)]
        self.assertFalse(analyze(3,e,[0,1,2],[(0,1)],[1,0,0])['identified'])
    def test_constant_preparation_has_no_information(self):
        self.assertFalse(analyze(3,[(0,1),(0,2),(1,2)],[0]*3,[(0,0)],[1,0,0])['identified'])
    def test_empty_group_at_receiver(self):
        r=analyze(3,[(0,1),(1,2)],[0,0,1],[(1,0)],[1,0]); self.assertTrue(r['identified'])
    def test_bad_edge(self):
        with self.assertRaises(ValueError): analyze(2,[(0,1),(1,0)],[0,1],[],[1,1])
    def test_bad_channel(self):
        with self.assertRaises(ValueError): analyze(2,[(0,1)],[0,1],[(3,0)],[1])
    def test_duplicate_channel(self):
        with self.assertRaises(ValueError): analyze(2,[(0,1)],[0,1],[(1,0),(1,0)],[1])
    def test_invalid_target(self):
        with self.assertRaises(ValueError): analyze(2,[(0,1)],[0,1],[],[float('nan')])
    def test_gauge_keeps_target(self):
        r=analyze(10,E,C,[(1,j) for j in (2,3,5,6)],T)
        w=gauge_decoder(r,[F(i,3) for i in range(r['components'])]); self.assertEqual(evaluate(w,['0.07','-0.13','-0.07','0.13']),F(3,50))
    def test_fraction_target(self):
        r=analyze(10,E,C,[(1,5),(1,6)],['2/3']+[0]*(len(E)-1)); self.assertEqual(r['decoder'],['2/3','2/3'])
    def test_disconnected(self):
        r=analyze(4,[(0,1),(2,3)],[0]*4,[],[1,-1]); self.assertTrue(r['identified'])
if __name__=='__main__': unittest.main()
