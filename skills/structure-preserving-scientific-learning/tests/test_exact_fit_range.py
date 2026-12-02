"""Exact calibration-polytope identification, not noisy-fit certification."""
import sys, unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from exact_fit_range import solve
except ModuleNotFoundError:
    solve=None

def example(y):return {'inputs':[[1,1]],'outputs':[y],'target_weights':[[1,0],[0,0]]}

class TestExactFitRange(unittest.TestCase):
    def go(self,d):
        self.assertIsNotNone(solve,'optional exact-fit range absent');return solve(d)
    def test_rank_deficient_ambiguous(self):
        r=self.go(example([1,1]));self.assertEqual(r['rank'],1);self.assertEqual(r['range'],[0,1]);self.assertFalse(r['unique_map']);self.assertEqual(r['vertices'],2)
    def test_rank_deficient_boundary_unique(self):
        r=self.go(example([2,0]));self.assertTrue(r['unique_map']);self.assertEqual(r['range'],[1,1]);self.assertEqual(r['minimizer'],[[1,1],[0,0]])
    def test_exact_inconsistency_not_noisy_fit(self):
        r=self.go(example([3,-1]));self.assertEqual(r['status'],'INCONSISTENT_EXACT_MODEL')
        r=self.go(example([2,1]));self.assertEqual(r['status'],'INCONSISTENT_EXACT_MODEL')
    def test_independent_two_state_interval_oracle(self):
        for x in range(1,5):
            for y in range(1,5):
                for z in range(x+y+1):
                    d={'inputs':[[x,y]],'outputs':[[z,x+y-z]],'target_weights':[[1,0],[0,0]]};r=self.go(d)
                    self.assertEqual(r['range'],[max(F(0),F(z-y,x)),min(F(1),F(z,x))])
                    for k,v in zip(('minimizer','maximizer'),r['range']):
                        A=r[k];self.assertEqual(A[0][0],v);self.assertEqual(A[0][0]*x+A[0][1]*y,z);self.assertEqual([sum(row[j] for row in A) for j in range(2)],[1,1])
    def test_three_state_known_columns_and_unknown_column(self):
        d={'inputs':[[1,0,0],[0,1,0]],'outputs':[[1,0,0],[0,1,0]],'target_weights':[[0,0,1],[0,0,0],[0,0,0]]};r=self.go(d)
        self.assertEqual(r['range'],[0,1]);self.assertEqual(r['vertices'],3)
    def test_unsupported_noise_assumption(self):
        d=example([1,1]);d['noise_bound']=0
        with self.assertRaises(ValueError):self.go(d)
