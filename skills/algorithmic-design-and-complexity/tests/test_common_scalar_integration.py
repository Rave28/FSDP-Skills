"""Public rational-input contract and preservation under narrowing."""
import sys, unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from common_scalar_frontier import compile_frontier, query, direct_at, direct_intervals, verify_cells

class IntegratedFrontierTests(unittest.TestCase):
    def test_direct_accepts_same_exact_rational_rows(self):
        rows=[(0,'1/2','0','repair'),(1,'0','1/3','replace')]
        self.assertEqual(direct_at(rows,'1/3'),0)
        self.assertEqual(direct_at(rows,'1'),1)
    def test_direct_invalid_menu_rejected(self):
        for rows in ([],[(0,0,0,'x'),(0,1,1,'y')],[(0,1.1,0,'x')]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                direct_at(rows,0)
    def test_witnesses_and_nonconvex_target_boundary(self):
        rows=[(0,10,0,'A'),(1,-10,10,'A'),(2,0,4,'B')]
        pin='a'*64; ev='finite-affine-min-id'
        f=compile_frontier(rows,0,1,pin,ev)
        self.assertTrue(verify_cells(f,rows))
        r=query(f,0,1,pin,ev,f['contract_digest'])
        self.assertIsNone(r['identified_property'])
        self.assertEqual(set(r['ids']),{0,1,2})
        for i,x in r['witnesses'].items():
            self.assertEqual(direct_at(rows,x),i)
        # Actual set {0,1} is not the whole containing interval.
        self.assertEqual({direct_at(rows,x) for x in (0,1)},{0,1})
        for lo,hi in [(F(0),F(2,5)),(F(2,5),F(3,5)),(F(3,5),F(1))]:
            self.assertEqual(query(f,lo,hi,pin,ev,f['contract_digest'])['ids'],sorted(direct_intervals(rows,lo,hi)))
