import sys,unittest,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from validated_numerics import *
class Test(unittest.TestCase):
    def root(self,box,c=-2,refinements=0):return solve({'mode':'root','box':[box],'polynomials':[[{'c':1,'powers':[2]},{'c':c,'powers':[0]}]],'refinements':refinements})
    def test_sqrt(self):
        r=self.root(['7/5','3/2']);self.assertEqual(r['status'],'UNIQUE_ROOT_CERTIFIED');self.assertEqual(r['contraction_bound'],F(1,29));a,b=r['root_box'][0];self.assertLessEqual(a*a,2);self.assertGreaterEqual(b*b,2)
    def test_narrow(self):
        a,b=self.root(['7/5','3/2'],refinements=2)['root_box'][0];self.assertLess(b-a,F(1,10000));self.assertTrue(a*a<=2<=b*b)
    def test_no_root(self):self.assertEqual(self.root([2,3])['status'],'NO_ROOT')
    def test_singular(self):self.assertEqual(self.root([-2,2])['status'],'INCONCLUSIVE')
    def test_system(self):
        r=solve(json.loads((Path(__file__).resolve().parents[1]/'examples/validated_system.json').read_text()));self.assertEqual(r['status'],'UNIQUE_ROOT_CERTIFIED');self.assertTrue(all(a<=1<=b for a,b in r['root_box']))
    def test_range(self):
        r=solve(json.loads((Path(__file__).resolve().parents[1]/'examples/validated_range.json').read_text()));a,b=r['outer_range'];self.assertTrue(a<=0<=F(1,4)<=b);self.assertEqual(r['attained_inner_range'],(F(0),F(1,4)))
    def test_exact_linear(self):
        r=solve({'mode':'range','box':[[-1,2],[0,3]],'polynomial':[{'c':2,'powers':[1,0]},{'c':-3,'powers':[0,1]}]});self.assertTrue(r['exact_extrema']);self.assertEqual(r['outer_range'],(-11,4))
    def test_even_power(self):self.assertEqual(power((F(-2),F(1)),2),(0,4))
    def test_interval_contains(self):
        p=poly([{'c':2,'powers':[2,1]},{'c':-3,'powers':[1,2]},{'c':1,'powers':[0,0]}],2);B=[(-2,1),(-1,2)];a,b=enclosure(p,B)
        for x in itertools.product([F(-2),F(-1),F(0),F(1)],[F(-1),F(0),F(1),F(2)]):self.assertTrue(a<=point(p,x)<=b)
    def test_bad_C(self):
        with self.assertRaises(ValueError):solve({'mode':'root','box':[[0,2]],'polynomials':[[{'c':1,'powers':[1]},{'c':-1,'powers':[0]}]],'preconditioner':[[0]]})
    def test_reject_float(self):
        with self.assertRaises(ValueError):q(0.5)
    def test_reject_bad_box(self):
        with self.assertRaises(ValueError):parse_box([[1,0]])
    def test_reject_exponent(self):
        with self.assertRaises(ValueError):q('1e999999999')
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):json.loads('{"mode":"x","mode":"y"}',object_pairs_hook=unique)
    def test_root_unsupported_domain(self):
        d={'mode':'root','box':[[0,2]],'polynomials':[[{'c':1,'powers':[1]},{'c':-1,'powers':[0]}]]}
        self.assertEqual(solve(d)['status'],'UNIQUE_ROOT_CERTIFIED')
        with self.assertRaises(ValueError):solve(dict(d,inequalities=[{'c':-1,'powers':[1]}]))
    def test_range_root_only_field(self):
        d={'mode':'range','box':[[0,2]],'polynomial':[{'c':1,'powers':[1]}],'max_boxes':1}
        self.assertEqual(solve(d)['outer_range'],(0,2))
        with self.assertRaises(ValueError):solve(dict(d,polynomials=[[{'c':1,'powers':[1]}]]))
if __name__=='__main__':unittest.main()
