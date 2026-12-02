import sys,unittest,json,random,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import elimination as e
import sympy as S

def example(name):return json.loads((Path(__file__).resolve().parents[1]/'examples'/name).read_text())
class Tests(unittest.TestCase):
    def test_eliminate_cusp(self):
        m=example('cusp.json');r=e.run(m);self.assertTrue(r['query_in_ideal']);self.assertEqual(r['relations'],[[['1',[0,3,0]],['-1',[0,0,2]]]]);self.assertTrue(r['real_rational_domain_witness_valid']);self.assertIsNotNone(r['original_generator_multipliers'])
        v=S.symbols('x0:3');self.assertEqual(S.expand(e.polynomial(m['query'],v)-sum(e.polynomial(a,v)*e.polynomial(b,v) for a,b in zip(r['original_generator_multipliers'],m['equations']))),0)
    def test_invariant(self):self.assertEqual(e.run(example('invariant.json'))['status'],'INVARIANT_CERTIFIED')
    def test_square(self):
        r=e.run(example('target-square.json'));self.assertEqual(r['status'],'TARGET_EQUALITY_CERTIFIED');self.assertEqual(r['first_certified_horizon'],1);self.assertIsNotNone(r['original_generator_multipliers'])
    def test_sign(self):self.assertEqual(e.run(example('sign-rival.json'))['status'],'NONIDENTIFIABLE_WITNESS')
    def test_zero_horizon(self):
        m=example('target-square.json');m['horizon']=0;self.assertEqual(e.run(m)['status'],'UNRESOLVED')
    def test_invalid_rival(self):
        m=example('sign-rival.json');m['rival']=[[0,1],[0,2]];r=e.run(m);self.assertFalse(r['rival_valid']);self.assertEqual(r['status'],'UNRESOLVED')
    def test_empty_domain(self):
        r=e.run({'mode':'eliminate','n':1,'equations':[[[1,[0]]]],'eliminate':1});self.assertEqual(r['status'],'EMPTY_COMPLEX_VARIETY')
    def test_nonradical_ideal(self):
        r=e.run({'mode':'eliminate','n':1,'equations':[[[1,[2]]]],'eliminate':0,'query':[[1,[1]]]});self.assertFalse(r['query_in_ideal']) # x is zero on the real variety nevertheless
    def test_domain_not_closed(self):
        r=e.run({'mode':'invariant','n':1,'map':[[[1,[0]],[1,[1]]]],'target':[[[0,[0]]][0]],'equations':[[[1,[1]]]]});self.assertEqual(r['status'],'NOT_CERTIFIED')
    def test_safe_grammar(self):
        with self.assertRaises(ValueError):e.run({'mode':'eliminate','n':1,'equations':[[['x+1',[1]]]],'eliminate':0})
    def test_generated_polynomial_identity(self):
        rng=random.Random(1403);x=S.symbols('x0:2')
        for _ in range(24):
            a,b,c=[rng.randint(-3,3) for i in range(3)];g=x[0]-a*x[1]-b;p=(x[1]+c)*g;eq=[e.export(g,x)];r=e.run({'mode':'eliminate','n':2,'equations':eq,'eliminate':1,'query':e.export(p,x)});self.assertTrue(r['query_in_ideal']);self.assertIsNotNone(r['original_generator_multipliers'])
if __name__=='__main__':unittest.main()
