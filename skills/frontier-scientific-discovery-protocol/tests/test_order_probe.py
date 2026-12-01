"""Public worked-example checks; not model evaluations."""
import itertools
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from order_probe import order_difference, shortest_suffix


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def mv(m, x):
    return tuple(dot(r,x) for r in m)


def step(f, x):
    m,b=f
    return tuple(a+c for a,c in zip(mv(m,x),b))


def oracle(d,c,library):
    for k in range(len(d)):
        for word in itertools.product(range(len(library)), repeat=k):
            x=d
            for i in word:
                x=mv(library[i][1],x)
            if dot(c,x):
                return k
    return None


class OrderProbe(unittest.TestCase):
    def test_hidden_order_effect(self):
        f=(((1,0),(0,1)),(0,1)); g=(((1,2),(0,1)),(0,0))
        self.assertEqual(order_difference(f,g,(7,9)),(2,0))

    def test_affine_offsets_matter_even_when_linear_parts_commute(self):
        f=(((1,),),(1,)); g=(((2,),),(0,))
        self.assertEqual(order_difference(f,g,(Q(3,2),)),(1,))

    def test_signed_order(self):
        f=(((1,0),(0,1)),(0,1)); g=(((1,2),(0,1)),(0,0))
        self.assertEqual(order_difference(g,f,(7,9)),(-2,0))

    def test_immediate_effect_needs_no_suffix(self):
        self.assertEqual(shortest_suffix((2,0),(1,0),[] )['word'],())

    def test_two_step_minimum_and_word_orientation(self):
        # column e3 -> e2 -> e1; opposite word cannot expose e3.
        h=((1,0,0),(0,1,1),(0,0,1)); k=((1,1,0),(0,1,0),(0,0,1))
        r=shortest_suffix((0,0,1),(1,0,0), [('H',h),('K',k)])
        self.assertEqual(r['word'],('H','K'))
        self.assertEqual(r['contrast'],1)

    def test_invariant_blind_subspace(self):
        r=shortest_suffix((0,1),(1,0),[('scale',((2,0),(0,3)))])
        self.assertEqual(r['status'],'BLIND_FOR_ALL_WORDS')
        self.assertEqual(len(r['basis']),1)

    def test_zero_readout(self):
        self.assertEqual(shortest_suffix((1,1),(0,0),[])['status'],'BLIND_FOR_ALL_WORDS')

    def test_zero_difference(self):
        self.assertEqual(shortest_suffix((0,0),(1,0),[('rotate',((0,1),(1,0)))])['status'],'BLIND_FOR_ALL_WORDS')

    def test_exact_rational_contrast(self):
        r=shortest_suffix((0,Q(1,3)),(1,0),[('probe',((1,Q(1,2)),(0,1)))])
        self.assertEqual(r['contrast'],Q(1,6))

    def test_invalid_dimension(self):
        with self.assertRaises(ValueError):
            shortest_suffix((1,2),(1,),[])
        with self.assertRaises(ValueError):
            shortest_suffix((1,2),(1,0),[('bad',((1,),))])
        with self.assertRaises(ValueError):
            order_difference((((1,),),(0,)),(((1,),),(0,)),(1,2))

    def test_invalid_labels_and_float(self):
        with self.assertRaises(ValueError):
            shortest_suffix((1,),(1,),[('a',((1,),)),('a',((2,),))])
        with self.assertRaises(ValueError):
            shortest_suffix((0.1,),(1,),[])

    def test_6561_affine_pairs_against_direct_composition(self):
        matrices=[(r[:2],r[2:]) for r in itertools.product((-1,0,1),repeat=4)]
        for m,n in itertools.product(matrices,repeat=2):
            f=(m,(1,-1)); g=(n,(-1,2)); x=(Q(1,2),Q(-3,2))
            a,b=step(g,step(f,x)),step(f,step(g,x))
            self.assertEqual(order_difference(f,g,x),tuple(u-v for u,v in zip(a,b)))

    def test_6561_suffix_cases_against_direct_words(self):
        matrices=[(r[:2],r[2:]) for r in itertools.product((-1,0,1),repeat=4)]
        vec=list(itertools.product((-1,0,1),repeat=2))
        for m,c,d in itertools.product(matrices,vec,vec):
            lib=[('H',m),('K',((1,1),(0,1)))]; r=shortest_suffix(d,c,lib)
            k=oracle(d,c,lib)
            self.assertEqual(None if r['word'] is None else len(r['word']),k)
            if k is not None:
                x=d
                for name in r['word']: x=mv(dict(lib)[name],x)
                self.assertEqual(r['contrast'],dot(c,x)); self.assertNotEqual(r['contrast'],0)
            else:
                self.assertTrue(all(dot(row,d)==0 for row in r['basis']))

    def test_3584_three_dimensional_cases_and_blind_certificate(self):
        d=(0,0,1); vec=[r for r in itertools.product((0,1),repeat=3) if any(r)]
        k=((1,1,0),(0,1,0),(0,0,1))
        for flat,c in itertools.product(itertools.product((0,1),repeat=9),vec):
            m=tuple(flat[i:i+3] for i in (0,3,6)); lib=[('H',m),('K',k)]
            r=shortest_suffix(d,c,lib); expected=oracle(d,c,lib)
            self.assertEqual(None if r['word'] is None else len(r['word']),expected)
            if expected is None:
                # Check closure by rank without using the search implementation.
                # An invariant basis annihilates d; the row-span rank cannot grow.
                basis=r['basis']
                def rank3(rows):
                    from itertools import combinations
                    if not any(any(row) for row in rows): return 0
                    for a,b,c0 in combinations(rows,3):
                        if dot(a,(b[1]*c0[2]-b[2]*c0[1], b[2]*c0[0]-b[0]*c0[2], b[0]*c0[1]-b[1]*c0[0])): return 3
                    for a,b in combinations(rows,2):
                        if any(a[i]*b[j]-a[j]*b[i] for i,j in combinations(range(3),2)): return 2
                    return 1
                self.assertTrue(all(dot(row,d)==0 for row in basis))
                augmented=list(basis)+[mv(tuple(zip(*a)),row) for row in basis for _,a in lib]
                self.assertEqual(rank3(basis),rank3(augmented))
            else:
                x=d
                for name in r['word']: x=mv(dict(lib)[name],x)
                self.assertEqual(dot(c,x),r['contrast']); self.assertNotEqual(r['contrast'],0)


if __name__=='__main__': unittest.main()
