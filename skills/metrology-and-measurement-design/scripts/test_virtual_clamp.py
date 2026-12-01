import unittest
from fractions import Fraction as F
from virtual_clamp import clamp, clamp_bound, stiffness_box, short_delta, epoch_delta

class VirtualClampTests(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(clamp([[F(5),F(2)],[F(2),F(4)]]),4)
    def test_mixed_support_calibration(self):
        self.assertEqual(clamp([[F(30),F(4)],[F(30),F(20)]]),24)
    def test_no_support(self):
        self.assertEqual(clamp([[F(3)]]),3)
    def test_singular(self):
        with self.assertRaises(ValueError):clamp([[1,1],[1,0]])
    def test_radius_zero(self):
        self.assertEqual(clamp_bound([[5,2],[2,4]],0),(F(4),F(0)))
    def test_radius_guard(self):
        with self.assertRaises(ValueError):clamp_bound([[5,2],[2,4]],4)
    def test_radius_containment(self):
        h,r=clamp_bound([[5,2],[2,4]],F(1,10))
        self.assertLessEqual(abs(clamp([[F(51,10),F(19,10)],[F(21,10),F(39,10)]])-h),r)
    def test_exact_epoch(self):
        self.assertEqual(stiffness_box([10,8,7], [0,0,0],2,6),(F(2),F(2)))
    def test_affine(self):
        self.assertEqual(stiffness_box([103,89,82], [0,0,0],2,6),(F(2),F(2)))
    def test_reference_blind(self):
        with self.assertRaises(ValueError):stiffness_box([1,1,1],[0,0,0],1,2)
    def test_reference_unseparated(self):
        with self.assertRaises(ValueError):stiffness_box([10,8,7],[1,1,1],2,6)
    def test_invalid_order(self):
        with self.assertRaises(ValueError):stiffness_box([10,8,7],[0,0,0],6,2)
    def test_short_negative(self):
        # H(q)=8+4/(2+q), H(delta=-1)=12.
        self.assertEqual(short_delta([10,9,F(17,2),12],2,6),-1)
    def test_short_positive(self):
        self.assertEqual(short_delta([10,9,F(17,2),F(44,5)],2,6),3)
    def test_epoch_difference(self):
        self.assertEqual(epoch_delta([10,8,7],[0,0,0],[10,8,6],[0,0,0],2,6),(F(4),F(4)))
    def test_shared_reference_scale(self):
        self.assertEqual(epoch_delta([10,8,7],[0,0,0],[10,8,6],[0,0,0],2,6, (F(9,10),F(11,10))),(F(18,5),F(22,5)))
    def test_interval_contains_nominal(self):
        lo,hi=stiffness_box([10,8,7],[F(1,100)]*3,2,6)
        self.assertLess(lo,2);self.assertGreater(hi,2)

if __name__=='__main__':unittest.main()
