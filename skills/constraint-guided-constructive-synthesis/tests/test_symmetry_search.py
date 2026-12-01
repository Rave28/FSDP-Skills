import sys,unittest,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from symmetry_search import *
class Test(unittest.TestCase):
    def test_pairs(self):
        d=json.loads((Path(__file__).resolve().parents[1]/'examples/cyclic_pairs.json').read_text());r=solve(d);self.assertEqual(r['labelled_feasible_count'],6);self.assertEqual(r['feasible_orbit_count'],2);self.assertEqual(sorted(x['orbit_size'] for x in r['orbits']),[2,4]);self.assertEqual(r['uniform_labelled_expectation'],F(2,3));self.assertEqual((r['min_objective'],r['max_objective']),(0,1))
    def test_orbits_against_brute(self):
        for n in range(2,7):
            gs=[list(range(1,n))+[0],list(reversed(range(n)))];d={'dimension':n,'alphabet':[0,1],'generators':gs};r=solve(d);_,G=group(gs,n);X=list(itertools.product([F(0),F(1)],repeat=n));actual={min(apply(g,x) for g in G) for x in X};self.assertEqual({o['representative'] for o in r['orbits']},actual);self.assertEqual(r['labelled_feasible_count'],len(X))
    def test_constraint_invariance(self):
        r=solve({'dimension':2,'alphabet':[0,1],'generators':[[1,0]],'constraints':[{'poly':[{'c':1,'powers':[1,0]}],'op':'eq','rhs':1}]});self.assertEqual(r['status'],'INVARIANCE_NOT_CERTIFIED')
    def test_objective_invariance(self):self.assertEqual(solve({'dimension':2,'alphabet':[0,1],'generators':[[1,0]],'objective':[{'c':1,'powers':[1,0]}]})['status'],'INVARIANCE_NOT_CERTIFIED')
    def test_permuted_constraints(self):
        r=solve({'dimension':2,'alphabet':[0,1,2],'generators':[[1,0]],'constraints':[{'poly':[{'c':1,'powers':[1,0]}],'op':'le','rhs':1},{'poly':[{'c':1,'powers':[0,1]}],'op':'le','rhs':1}]});self.assertEqual(r['labelled_feasible_count'],4)
    def test_trivial_group(self):
        r=solve({'dimension':3,'alphabet':[0,1],'generators':[]});self.assertEqual(r['feasible_orbit_count'],8);self.assertEqual(r['labelled_feasible_count'],8)
    def test_empty(self):
        r=solve({'dimension':1,'alphabet':[0,1],'generators':[],'constraints':[{'poly':[{'c':1,'powers':[1]}],'op':'eq','rhs':3}]});self.assertEqual(r['status'],'NO_FEASIBLE_CONFIGURATION')
    def test_unknown_prefix(self):self.assertFalse(violates_lex_prefix((F(1),F(0)),[(2,0,1)]))
    def test_prefix_pruning(self):
        r=solve({'dimension':4,'alphabet':[0,1],'generators':[[1,2,3,0]]});self.assertLess(r['complete_representatives_evaluated'],16);self.assertGreater(r['lex_prunes'],0)
    def test_invalid_perm(self):
        with self.assertRaises(ValueError):group([[0,0]],2)
    def test_bad_degree(self):
        with self.assertRaises(ValueError):parse_poly([{'c':1,'powers':[4,4]}],2)
    def test_reject_exponent(self):
        with self.assertRaises(ValueError):q('1e999999999')
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):json.loads('{"mode":"x","mode":"y"}',object_pairs_hook=unique)
if __name__=='__main__':unittest.main()
