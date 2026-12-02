import unittest
from fractions import Fraction as F
from grouped_circulation import analyze, minimum_partition, matrices, graph_input

TRI=[[0,1],[0,2],[1,2]]
SQUARE=[[0,1],[0,2],[1,3],[2,3]]
def case(edges,colors,known=False,target=None):
    d={'n':len(colors),'edges':edges,'colors':colors,'known_symmetric_totals':known}
    if target is not None:d['target']=target
    return d

def grid(r,c):
    return [[i*c+j,i*c+j+1] for i in range(r) for j in range(c-1)]+[[i*c+j,(i+1)*c+j] for i in range(r-1) for j in range(c)]

class GroupTests(unittest.TestCase):
    def test_tree_zero_preps(self):
        self.assertEqual(analyze(case([[0,1],[1,2]],[0,0,0]))['hidden_dimension'],0)
    def test_triangle_known_totals(self):
        self.assertEqual(analyze(case(TRI,[0,0,1],True))['hidden_dimension'],0)
    def test_triangle_unknown_totals(self):
        r=analyze(case(TRI,[0,0,1]));self.assertEqual(r['hidden_dimension'],1)
        self.assertTrue(any(F(x) for x in r['witness_current']))
    def test_triangle_singletons(self):
        self.assertEqual(analyze(case(TRI,[0,1,2]))['hidden_dimension'],0)
    def test_square_alternating_hidden(self):
        self.assertEqual(analyze(case(SQUARE,[0,1,1,0],True))['hidden_dimension'],1)
    def test_square_stripes_unknown(self):
        self.assertEqual(analyze(case(SQUARE,[0,0,1,1]))['hidden_dimension'],0)
    def test_complete_four_minima(self):
        e=[[i,j] for i in range(4) for j in range(i+1,4)]
        self.assertEqual(minimum_partition({'n':4,'edges':e,'known_symmetric_totals':True})['preparations'],2)
        self.assertEqual(minimum_partition({'n':4,'edges':e,'known_symmetric_totals':False})['preparations'],3)
    def test_grid_three_stripes(self):
        self.assertEqual(analyze(case(grid(3,3),[j%3 for i in range(3) for j in range(3)]))['hidden_dimension'],0)
    def test_grid_two_stripes_known(self):
        self.assertEqual(analyze(case(grid(4,4),[j%2 for i in range(4) for j in range(4)],True))['hidden_dimension'],0)
    def test_target_bridge(self):
        r=analyze(case(TRI+[[2,3]],[0,0,0,0],False,[0,0,0,1]));self.assertTrue(r['target_identified']);self.assertEqual(r['hidden_dimension'],1)
    def test_target_hidden(self):
        self.assertFalse(analyze(case(TRI,[0,0,1],False,[1,0,0]))['target_identified'])
    def test_target_decoder(self):
        r=analyze(case(TRI,[0,1,2],False,[1,0,0]));self.assertTrue(r['target_identified']);self.assertIn('decoder',r)
    def test_invalid_duplicate_edge(self):
        with self.assertRaises(ValueError):analyze(case([[0,1],[1,0]],[0,1]))
    def test_invalid_color_gap(self):
        with self.assertRaises(ValueError):analyze(case(TRI,[0,2,2]))
    def test_disconnected_graph(self):
        with self.assertRaises(ValueError):analyze(case([[0,1]],[0,1,1]))
    def test_search_limit(self):
        with self.assertRaises(ValueError):minimum_partition({'n':8,'edges':[[i,i+1] for i in range(7)],'known_symmetric_totals':False})
    def test_one_vertex(self):
        self.assertEqual(analyze(case([],[0]))['hidden_dimension'],0)

if __name__=='__main__':unittest.main()
