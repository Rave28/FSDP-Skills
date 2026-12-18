from fractions import Fraction
from itertools import product
import unittest
from decision_math import minimax_by_observation, paired_difference


class DecisionMathTests(unittest.TestCase):
    def test_timing_value(self):
        losses=[[0,8],[8,0],[3,3]]
        self.assertEqual(minimax_by_observation(losses,[[0,1]]),(Fraction(3),(2,)))
        self.assertEqual(minimax_by_observation(losses,[[0],[1]]),(Fraction(0),(0,1)))
    def test_same_marginals_different_dominance(self):
        self.assertEqual(paired_difference([(0,1),(2,3)]),(-1,-1))
        self.assertEqual(paired_difference([(0,3),(2,1)]),(-3,1))
    def test_fractional_losses(self):
        self.assertEqual(minimax_by_observation([['1/2','2/3'],['3/4','1/3']],[[0,1]])[0],Fraction(2,3))
    def test_unavailable_action(self):
        self.assertEqual(minimax_by_observation([[0,None],[None,0]],[[0,1]]),(None,None))
        self.assertEqual(minimax_by_observation([[0,None],[None,0]],[[0],[1]]),(0,(0,1)))
    def test_invalid_partition(self):
        for p in ([],[[0],[0]],[[0]],[[True,0]],[[0,1],[]],[[0,2]]):
            with self.assertRaises(ValueError):
                minimax_by_observation([[0,1]],p)
    def test_invalid_numeric(self):
        for n in (True,1.2,[], 'nan','1/0'):
            with self.assertRaises(ValueError):
                paired_difference([(n,0)])
    def test_malformed_matrix(self):
        for m in ([],[[]],[[0,1],[0]],{'A':[0,1]}):
            with self.assertRaises(ValueError):
                minimax_by_observation(m,[[0,1]])
    def test_empty_pairs(self):
        for r in ([],[1,2],[(1,2,3)],[(None,1)]):
            with self.assertRaises(ValueError):
                paired_difference(r)
    def test_exact_enumeration(self):
        # Independent exhaustive policy enumeration on all 2-action, 3-world
        # matrices with small integer losses. Not a behavioral experiment.
        partitions=[[[0,1,2]],[[0],[1,2]],[[0,1],[2]],[[0,2],[1]],[[0],[1],[2]]]
        for values in product(range(3),repeat=6):
            loss=[values[:3],values[3:]]
            for p in partitions:
                optimum=min(max(loss[a][w] for a,c in zip(policy,p) for w in c)
                            for policy in product(range(2),repeat=len(p)))
                actual,policy=minimax_by_observation(loss,p)
                self.assertEqual(actual,optimum)
                self.assertEqual(max(loss[a][w] for a,c in zip(policy,p) for w in c),optimum)


if __name__ == '__main__':
    unittest.main()
