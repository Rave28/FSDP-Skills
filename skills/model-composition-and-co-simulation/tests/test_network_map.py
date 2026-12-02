"""Conservative update export and independent exact pairwise calculations."""
import sys, unittest, itertools
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from network_map import solve
except ModuleNotFoundError:
    solve=None

def example(method='implicit',h=1):return {'mode':'network','capacities':[1,1,1],'stocks':[2,1,0],'edges':[{'from':0,'to':1,'g':1},{'from':1,'to':2,'g':1}],'step':h,'method':method}

class TestNetworkMap(unittest.TestCase):
    def go(self,d):
        self.assertIsNotNone(solve,'optional linear network map absent');return solve(d)
    def test_implicit_chain_exact_matrix(self):
        r=self.go(example());self.assertEqual(r['matrix'],[[str(F(v,8)) for v in row] for row in [[5,2,1],[2,4,2],[1,2,5]]]);self.assertTrue(r['column_stochastic'])
    def test_explicit_conservative_not_positive(self):
        r=self.go(example('explicit'));self.assertEqual(r['column_sums'],['1']*3);self.assertFalse(r['column_stochastic']);self.assertEqual(r['matrix'][1][1],'-1')
    def test_edge_order_changes_map(self):
        d=example('edge-split');r=self.go(d);d['edges'].reverse();self.assertNotEqual(r['matrix'],self.go(d)['matrix'])
    def test_state_dependent_scale_not_exported_as_linear(self):
        with self.assertRaises(ValueError):self.go(example('parallel-limited'))
    def test_independent_two_stock_oracle(self):
        for c0,c1,g,h in itertools.product((1,2),(1,3),(1,2),(F(1,2),F(2))):
            d={'mode':'network','capacities':[c0,c1],'stocks':[1,2],'edges':[{'from':0,'to':1,'g':g}],'step':str(h),'method':'implicit'};r=self.go(d);a=h*g/(1+h*g*(F(1,c0)+F(1,c1)))
            self.assertEqual(r['matrix'],[[str(1-a/c0),str(a/c1)],[str(a/c0),str(1-a/c1)]])
    def test_unsupported_extra_fields(self):
        d=example();d['delay']=1
        with self.assertRaises(ValueError):self.go(d)
