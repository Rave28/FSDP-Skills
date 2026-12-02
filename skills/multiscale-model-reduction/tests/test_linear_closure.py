"""Exact row-space closure; independent finite word oracle on small maps."""
import sys, unittest, random, itertools
from pathlib import Path
import sympy as s
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from linear_closure import solve
except ModuleNotFoundError:
    solve=None

def example():
    return {'targets':[[1,1,0],[1,1,1]],'maps':{'inside':[['2/3','1/3',0],['1/3','2/3',0],[0,0,1]],'cross':[[1,0,0],[0,'2/3','1/3'],[0,'1/3','2/3']]}}

def M(a):return s.Matrix(a).applyfunc(s.Rational)

class TestLinearClosure(unittest.TestCase):
    def go(self,d):
        self.assertIsNotNone(solve,'optional closure operation absent');return solve(d)
    def test_changed_input_requires_new_coordinate(self):
        d=example();inside=d['maps'].pop('cross');r=self.go(d);self.assertEqual(r['dimension'],2);self.assertIsNone(r['obstruction'])
        d['maps']['cross']=inside;r=self.go(d);self.assertEqual(r['dimension'],3);w=r['obstruction'];v=M(w['difference']);T=M(d['targets']);self.assertEqual(T*v,s.zeros(2,1));self.assertNotEqual(T*M(d['maps'][w['mode']])*v,s.zeros(2,1))
    def test_factorization_and_word_replay(self):
        d=example();r=self.go(d);C=M(r['basis']);Q=M(r['target_map']);self.assertEqual(Q*C,M(d['targets']))
        for name,A in d['maps'].items():self.assertEqual(M(r['reduced_maps'][name])*C,C*M(A))
        for row,proof in zip(C.tolist(),r['basis_provenance']):
            a=M([d['targets'][proof['target_row']]])
            for name in proof['matrix_word']:a=a*M(d['maps'][name])
            self.assertEqual(a,M([row]))
    def test_independent_word_span_oracle(self):
        rng=random.Random(7303)
        for _ in range(40):
            d={'targets':[[1,0,0]],'maps':{k:[[rng.randrange(-1,2) for _ in range(3)] for _ in range(3)] for k in ('a','b')}}
            T=M(d['targets']);rows=[]
            for length in range(3):
                for word in itertools.product(d['maps'],repeat=length):
                    q=T
                    for mode in word:q=q*M(d['maps'][mode])
                    rows.extend(q.tolist())
            self.assertEqual(self.go(d)['dimension'],M(rows).rank())
    def test_rejects_undeclared_state_dependent_menu(self):
        d=example();d['allowed_actions']={'hidden':[]}
        with self.assertRaises(ValueError):self.go(d)
    def test_zero_target_rejected(self):
        d=example();d['targets']=[[0,0,0]]
        with self.assertRaises(ValueError):self.go(d)
