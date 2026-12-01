"""Exact bounded regressions; general proofs are in the selected owner references."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, gcd, isqrt
from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills'


def load(owner, script):
    spec = importlib.util.spec_from_file_location(script, ROOT / owner / 'scripts' / (script + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


algebra = load('algebraic-structure-and-exactness', 'exactness_witnesses')
arithmetic = load('arithmetic-structure-and-obstructions', 'arithmetic_witnesses')
extremal = load('extremal-combinatorial-reasoning', 'extremal_witnesses')
operator = load('functional-analytic-operator-reasoning', 'diagonal_target')
reference = load('functional-analytic-operator-reasoning', 'two_target_reference')
logic = load('model-theoretic-logic-reasoning', 'finite_ef')


class MathematicalFoundations(unittest.TestCase):
    def test_equivariant_section_not_just_linear_split(self):
        for n, p in product(range(1, 7), (2, 3, 5, 7)):
            possible = [c for c in range(p) if n*c % p == 1]
            self.assertEqual(algebra.cyclic_section(n, p), possible[0] if possible else None)
        self.assertEqual(algebra.cyclic_section(6, 0), Q(1, 6))
        # A coordinate section splits the vector-space sequence but not the cyclic action.
        self.assertIsNone(algebra.cyclic_section(3, 3))
        self.assertEqual(algebra.cyclic_section(3, 2), 1)
        with self.assertRaises(ValueError):
            algebra.cyclic_section(3, 4)

    def test_base_change_actual_kernel_image(self):
        for n, m in product(range(1, 13), range(2, 13)):
            r = algebra.tensor_cyclic(n, m)
            kernel = {x for x in range(m) if n*x % m == 0}
            image = {n*x % m for x in range(m)}
            self.assertEqual(kernel, {j*r['H1_generator'] % m for j in range(m)})
            self.assertEqual(image, {j*r['image_generator'] % m for j in range(m)})
            self.assertEqual(r['H1_order'], len(kernel))
            self.assertEqual(r['H0_order'], m//len(image))
        self.assertEqual(algebra.tensor_cyclic(6, 9)['H1_order'], 3)
        self.assertEqual(algebra.tensor_cyclic(6, 5)['H1_order'], 1)

    def test_arithmetic_exact_and_truncated_against_integer_oracle(self):
        for N in (1, 2, 9, 25, 63, 100, 256):
            sf = [n for n in range(1, N+1) if all(n % (d*d) for d in range(2, isqrt(n)+1))]
            for q in range(1, 9):
                for a in range(q):
                    if gcd(a, q) != 1:
                        continue
                    count = sum(n % q == a for n in sf)
                    for D in range(1, isqrt(N)+1):
                        r = arithmetic.squarefree_ap(N, q, a, D)
                        self.assertLessEqual(abs(count-r['partial']), r['error_bound'])
                        if D == isqrt(N):
                            self.assertTrue(r['exact'])
                            self.assertEqual(r['partial'], count)
        with self.assertRaises(ValueError):
            arithmetic.squarefree_ap(100, 4, 0)

    def test_ideal_vs_element_witnesses(self):
        P2, Pp, Pm = [(2,0),(1,1)], [(3,0),(1,1)], [(3,0),(1,-1)]
        for I, J, v in ((P2,P2,(2,0)), (Pp,Pm,(3,0)), (P2,Pp,(1,1)), (P2,Pm,(1,-1))):
            self.assertTrue(arithmetic.same_lattice(arithmetic.ideal_product(I,J), arithmetic.principal(v)))
        self.assertFalse(arithmetic.same_lattice(Pp, Pm))
        self.assertEqual(arithmetic.norm_solutions(2), [])
        self.assertEqual(arithmetic.norm_solutions(3), [])
        self.assertEqual(arithmetic.norm_solutions(6), [(-1,-1),(-1,1),(1,-1),(1,1)])

    def test_antichain_profile_relaxation_not_realizability(self):
        for n in range(2, 9):
            for a, k in product(range(n+1), range(2, n+1)):
                r = extremal.profile(n, a, k)
                legal = {s for s in combinations(range(n), k) if not set(s).intersection(range(a))}
                self.assertEqual(set(r['k_sets']), legal)
                self.assertEqual(r['bound'], len(legal))
        self.assertLessEqual(Q(3,5)+Q(1,comb(5,3)), 1)
        self.assertEqual(extremal.profile(5,3,3)['bound'], 0)
        self.assertEqual(extremal.profile(6,2,3)['bound'], 4)

    def test_intersecting_edges_exact_classification(self):
        for n in range(2,6):
            edges = list(combinations(range(n),2))
            maximum = 0
            for flags in product((0,1), repeat=len(edges)):
                family = [e for e,b in zip(edges,flags) if b]
                r = extremal.intersecting_edges(n, family)
                valid = all(set(a)&set(b) for a,b in combinations(family,2))
                if not valid:
                    self.assertEqual(r['status'], 'DISJOINT_WITNESS')
                    a,b = r['witness']
                    self.assertFalse(set(a)&set(b))
                    continue
                maximum = max(maximum, len(family))
                common = set(range(n)).intersection(*map(set,family))
                self.assertEqual(r['status'], 'STAR_SUBFAMILY' if common else 'TRIANGLE')
                if common:
                    self.assertIn(r['center'], common)
                else:
                    self.assertEqual(len(family),3)
            self.assertEqual(maximum, 1 if n==2 else max(n-1,3))

    def test_stable_target_not_global_inverse(self):
        for N in (2,5,16,64):
            s = [Q(1,n) for n in range(1,N+1)]
            for g, expected in ((s,Q(N)), ([v*v for v in s],sum(v*v for v in s))):
                r = operator.finite_certificate(s,g)
                self.assertEqual(r['norm_squared'],expected)
                x = r['witness']
                self.assertEqual(sum(a*b for a,b in zip(g,x))**2,
                                 expected*sum((a*b)**2 for a,b in zip(s,x)))
        r = operator.finite_certificate([1,0],[0,1])
        self.assertEqual(r['status'],'NONIDENTIFIABLE')
        self.assertEqual(r['witness'],[0,1])

    def test_conditional_two_target_reference_and_accessible_menu(self):
        d = dict(regime=reference.REGIME,r_squared='25',s_squared='9',g1=['1','0'],g2=['3/5','4/5'])
        r = reference.solve(d)
        self.assertEqual(r['optimum_worst_squared'],'5')
        self.assertEqual(r['selected_marginal_squared'],['16/5','16/5'])
        offered = [reference.solve(dict(d,direction=a)) for a in (['1','0'],['0','1'])]
        self.assertEqual(min(Q(x['selected_worst_squared']) for x in offered),Q(256,25))
        # An outcome consumes a common residual budget; not two independent boxes.
        self.assertEqual(reference.solve(dict(d,s_squared='25'))['selected_worst_squared'],'0')
        with self.assertRaises(ValueError):
            reference.solve(dict(d,s_squared='26'))
        with self.assertRaises(ValueError):
            reference.solve(dict(d,regime='noisy'))

    def test_restricted_reference_has_irreducible_unobserved_component(self):
        d = dict(regime=reference.REGIME, r_squared='25', s_squared='9',
                 g1=['3/5','0','4/5'], g2=['0','3/5','4/5'], direction=['1','1','0'])
        r = reference.solve(d)
        self.assertEqual(r['optimum_worst_squared'], '9/2')  # Unrestricted, worst outcome.
        self.assertEqual(r['selected_marginal_squared'], ['328/25','328/25'])
        # On the offered plane, sum of projection squares is exactly 9/25.
        # Hence min <= 9/50, attained by the in-plane bisector.
        for u,v in product(range(-3,4), repeat=2):
            if not (u or v):
                continue
            rr = reference.solve(dict(d,direction=[u,v,0]))
            self.assertGreaterEqual(Q(rr['selected_worst_squared']),Q(328,25))

    def test_free_mode_conditional_endpoints(self):
        # y=(b+x1+e1,x2+e2), x,e in unit disks, b unrestricted, target b.
        # At y=(7,0), both endpoints are attained by opposite unit vectors.
        for sign in (-1,1):
            x=e=(sign,0)
            b=7-2*sign
            self.assertEqual((b+x[0]+e[0],x[1]+e[1]),(7,0))
            self.assertEqual(abs(b-7),2)
        # At y=(7,2), equality in x2+e2<=2 forces both first coordinates zero.
        x=e=(0,1)
        self.assertEqual((7+x[0]+e[0],x[1]+e[1]),(7,2))
        # Adding a second unrestricted datum offset makes b unidentifiable.
        for b in (-100,0,100):
            c=7-b
            self.assertEqual((b+c+x[0]+e[0],x[1]+e[1]),(7,2))

    def test_ef_independent_recursive_types(self):
        def typ(G, xs, r):
            atomic = tuple((a==b,G[a][b]) for a in xs for b in xs)
            if r==0:
                return atomic
            return atomic, frozenset(typ(G,xs+(v,),r-1) for v in range(len(G)))
        pairs = [([4],[5]),([6],[3,3]),([8],[4,4]),([12],[6,6])]
        for p,q in pairs:
            A,B = logic.cycles(p),logic.cycles(q)
            for r in range(4):
                self.assertEqual(logic.ef_equivalent(A,B,r),typ(A,(),r)==typ(B,(),r))
        self.assertTrue(logic.ef_equivalent(logic.cycles([12]),logic.cycles([6,6]),3))
        self.assertFalse(logic.ef_equivalent(logic.cycles([6]),logic.cycles([3,3]),3))
        with self.assertRaises(ValueError):
            logic.ef_equivalent(logic.cycles([6]),logic.cycles([3,3]),4)


if __name__=='__main__':
    unittest.main()
