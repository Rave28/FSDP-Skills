from fractions import Fraction as F
import unittest
from path_observability import block_bounds, block_width, path_bounds, design

class TestPath(unittest.TestCase):
    def test_two_mixed_currents(self):
        self.assertEqual(block_bounds([1,2],[(1,3)]*2,6)[:2],(F(7,2),F(9,2)))
    def test_uniform(self):
        self.assertEqual(block_bounds([2,2],[(1,3)]*2,8)[:2],(F(4),F(4)))
    def test_negative(self):
        self.assertEqual(block_bounds([-2,-2],[(1,3)]*2,-8)[:2],(F(4),F(4)))
    def test_zero(self):
        self.assertEqual(block_bounds([0,1],[(1,3)]*2,2)[:2],(F(3),F(5)))
    def test_opposite_currents(self):
        self.assertEqual(block_bounds([1,-1],[(1,3)]*2,0)[:2],(F(2),F(6)))
    def test_infeasible(self):
        with self.assertRaises(ValueError): block_bounds([0,1],[(1,3)]*2,4)
    def test_all_zero(self):
        self.assertEqual(block_bounds([0,0],[(1,3)]*2,0)[:2],(F(2),F(6)))
    def test_width(self):
        self.assertEqual(block_width([1,2],[(1,3)]*2),F(1))
        self.assertEqual(block_width([1,-1],[(1,3)]*2),F(4))
        self.assertEqual(block_width([0,0],[(1,3)]*2),F(4))
    def test_six_edge_case(self):
        J=[F(1,100)]*2+[F(2,100)]*2+[F(1,100)]*2
        bounds=[(10,30)]*6
        self.assertEqual(path_bounds(J,bounds,{0:F(8,5),6:0})[:2],(100,140))
        self.assertEqual(path_bounds(J,bounds,{0:F(8,5),2:F(6,5),6:0})[:2],(110,130))
        self.assertEqual(path_bounds(J,bounds,{0:F(8,5),2:F(6,5),4:F(2,5),6:0})[:2],(120,120))
        self.assertEqual(design(J,bounds,2), (F(0),(2,4)))
    def test_missing_current_not_fixed(self):
        with self.assertRaises(ValueError): block_bounds([None],[(1,3)],0)
    def test_off_center(self):
        self.assertEqual(block_bounds([1,2],[(1,3)]*2,3)[:2],(F(2),F(2)))
    def test_design_restricted(self):
        self.assertEqual(design([1,1,2,2],[(1,3)]*4,1,[1,3])[0],F(1))
    def test_zero_remains_invisible(self):
        self.assertEqual(design([1,0,1],[(1,3)]*3,2), (F(2),(1,2)))
    def test_invalid_bounds(self):
        with self.assertRaises(ValueError): block_bounds([1],[(0,3)],1)
    def test_invalid_probes(self):
        with self.assertRaises(ValueError): path_bounds([1],[(1,3)],{0:1})
    def test_fixed_resistance(self):
        self.assertEqual(block_width([0,1],[(1,1),(1,3)]),0)
    def test_unknown_current_error(self):
        with self.assertRaises(ValueError): block_width([0.1],[(1,3)])

if __name__=='__main__': unittest.main()
