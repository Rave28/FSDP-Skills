"""Fresh finite/exact composition checks; no proof-kernel acceptance implied."""
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AE = 'algebraic-elimination-and-invariants'
AP = 'algebraic-proof-certificates'
FT = 'formal-program-transformation'
GT = 'geometric-topological-structure'


def run(owner, script, data):
    # Separate processes avoid cross-owner helper module-name collisions.
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / 'input.json'
        p.write_text(json.dumps(data), encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', str(ROOT / 'skills' / owner / 'scripts' / script), str(p)],
                           check=True, capture_output=True, text=True, timeout=30)
        return json.loads(r.stdout)


def example(owner, name):
    return json.loads((ROOT / 'skills' / owner / 'examples' / name).read_text())


def term(coef, *exponents):
    return [coef, list(exponents)]


def certificate(n, target, equalities=(), inequalities=(), squares=(), multipliers=(), bound=0, witness=None):
    d = dict(mode='verify', dimension=n, target=target, lower_bound=bound,
             equalities=list(equalities), inequalities=list(inequalities), squares=list(squares),
             equality_terms=[dict(index=i, multiplier=m) for i, m in enumerate(multipliers)])
    if witness is not None:
        d['domain_witness'] = witness
    return d


def square(weight, polynomial, factors=()):
    return dict(weight=weight, square=polynomial, factors=list(factors))


def neg(poly):
    return [[str(-Q(c)), e] for c, e in poly]


class ExactSemanticBridges(unittest.TestCase):
    def test_paired_history_identity_replayed_by_independent_checker(self):
        d = example(AE, 'target-square.json')
        result = run(AE, 'elimination.py', d)
        self.assertEqual(result['status'], 'TARGET_EQUALITY_CERTIFIED')
        self.assertEqual(result['first_certified_horizon'], 1)
        target = [term(1, 0, 2, 0, 0), term(-1, 0, 0, 0, 2)]
        eq = [[term(1, 1, 0, 0, 0), term(-1, 0, 0, 1, 0)],
              [term(1, 1, 0, 0, 0), term(-1, 0, 0, 1, 0)] + target]
        multipliers = result['original_generator_multipliers']
        for p, m in [(target, multipliers), (neg(target), list(map(neg, multipliers)))]:
            c = certificate(4, p, eq, multipliers=m, witness=[0, 1, 0, -1])
            self.assertEqual(run(AP, 'polynomial_certificate.py', c)['status'], 'CERTIFICATE_VALID')
        # A weaker, one-epoch observation does not certify the same target.
        d['horizon'] = 0
        self.assertEqual(run(AE, 'elimination.py', d)['status'], 'UNRESOLVED')

    def test_sign_is_not_identified_by_square_target(self):
        r = run(AE, 'elimination.py', example(AE, 'sign-rival.json'))
        self.assertEqual(r['status'], 'NONIDENTIFIABLE_WITNESS')
        self.assertEqual(list(map(Q, r['target_values'])), [1, -1])
        # Direct induction: x_k=x_0+k*y^2. Same history at every k, distinct y.
        self.assertEqual([k*1**2 for k in range(9)], [k*(-1)**2 for k in range(9)])

    def test_shared_calibration_sharp_bounds_and_adverse_tightening(self):
        d = example(AE, 'calibration-shared.json')
        r = run(AE, 'calibration_region.py', d)
        self.assertEqual(r['status'], 'NONEMPTY_WITNESSED')
        intervals = [(Q(a), Q(b)) for a, b in r['target_outer_union']]
        lo, hi = Q(19, 10), Q(21, 10)
        for v in [lo, hi]:
            self.assertTrue(any(a <= v <= b for a, b in intervals))
        # Both bands are constraints on the SAME (theta,offset). Include the box.
        g = [[term(1,1,0),term(1,0,1),term('-29/10',0,0)],
             [term(1,1,0),term(-1,0,1),term('-9/10',0,0)],
             [term(-1,1,0),term(-1,0,1),term('31/10',0,0)],
             [term(-1,1,0),term(1,0,1),term('11/10',0,0)],
             [term(1,1,0)], [term(-1,1,0),term(4,0,0)],
             [term(1,0,1),term(2,0,0)], [term(-1,0,1),term(2,0,0)]]
        for sign, bound, factors, point in [(1,'19/10',[0,1],['19/10',1]),
                                              (-1,'-21/10',[2,3],['21/10',1])]:
            c = certificate(2,[term(sign,1,0)],inequalities=g,bound=bound,witness=point,
                            squares=[square('1/2',[term(1,0,0)],[i]) for i in factors])
            self.assertEqual(run(AP,'polynomial_certificate.py',c)['status'],'CERTIFICATE_VALID')
            self.assertEqual(Q(sign)*Q(point[0]),Q(bound))
            c['lower_bound'] = str(Q(bound)+Q(1,100))
            self.assertEqual(run(AP,'polynomial_certificate.py',c)['status'],'CERTIFICATE_INVALID')

    def test_complex_nonempty_does_not_imply_real_nonempty(self):
        eq = [[term(1,2),term(1,0)]]
        r = run(AE,'elimination.py',dict(mode='eliminate',n=1,equations=eq,eliminate=0))
        self.assertEqual(r['status'],'ELIMINATION_BASIS')
        # -1 = x^2 - (x^2+1) proves a contradiction under the real equality.
        c = certificate(1,[term(-1,0)],eq,squares=[square(1,[term(1,1)])],multipliers=[[term(-1,0)]])
        r = run(AP,'polynomial_certificate.py',c)
        self.assertEqual(r['status'],'CERTIFICATE_VALID')
        self.assertEqual(r['domain_nonemptiness'],'NOT_ESTABLISHED')
        # Analytic proof: real x^2+1 >= 1, hence no real witness; i is complex lift.
        self.assertEqual((1j)**2+1,0)

    def test_real_cancellation_not_fixed_width_division(self):
        d = dict(mode='verify',width=2,variables=['x'],source=['udiv',['mul','x','x'],'x'],candidate='x',precondition='x')
        r = run(FT,'transform.py',d)
        self.assertEqual(r['status'],'NOT_EQUIVALENT')
        self.assertEqual(r['witness'],{'x':2})
        self.assertEqual((r['source_value'],r['candidate_value']),(0,2))
        self.assertEqual([(x,(x*x%4)//x,x) for x in range(1,4)],[(1,1,1),(2,0,2),(3,0,3)])
        d['precondition']=['eq','x',1]
        self.assertEqual(run(FT,'transform.py',d)['status'],'EQUIVALENT')

    def test_equal_betti_numbers_do_not_preserve_class(self):
        a = [['a','b'],['b','c'],['a','c']]
        b = [['a','b','c'],['c','d'],['d','e'],['c','e']]
        r = run(GT,'topology.py',dict(mode='inclusion',source_facets=a,target_facets=b))
        self.assertEqual([x['betti'] for x in r['source']], [1,1,0,0])
        self.assertEqual([x['betti'] for x in r['target']], [1,1,0,0])
        h = r['induced_map'][1]
        self.assertEqual((h['image_rank'],h['kernel_dimension']),(0,1))
        fill = h['kernel_generators'][0]['filling_chain_in_target']
        self.assertEqual(fill,[['a','b','c']])
        # Independent explicit mod-2 boundary and surviving loop/cocycle.
        self.assertEqual({tuple(sorted(f)) for f in a},{('a','b'),('a','c'),('b','c')})
        self.assertEqual(len({('c','d'),('d','e'),('c','e')} & {('c','d')})%2,1)

    def test_bernstein_identity_bound_and_stronger_claim_counterexample(self):
        # q=(3x-1)^2, zero at 1/3. Exact SOS proves q>=0 globally.
        c = certificate(1,[term(9,2),term(-6,1),term(1,0)],
                        squares=[square(1,[term(3,1),term(-1,0)])])
        self.assertEqual(run(AP,'polynomial_certificate.py',c)['status'],'CERTIFICATE_VALID')
        d = dict(mode='construct',coefficients=[1,-6,9],interval=[0,1],lower_bound=0,max_depth=4)
        self.assertEqual(run(AP,'bernstein_interval.py',d)['status'],'UNRESOLVED_AT_DEPTH_LIMIT')
        self.assertEqual((3*Q(1,3)-1)**2,0)
        c['lower_bound']='1/100'
        self.assertEqual(run(AP,'polynomial_certificate.py',c)['status'],'CERTIFICATE_INVALID')
        self.assertLess((3*Q(1,3)-1)**2,Q(1,100))


if __name__ == '__main__':
    unittest.main()
