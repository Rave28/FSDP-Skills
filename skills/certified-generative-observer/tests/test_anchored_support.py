import copy
import itertools
import random
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from anchored_support import compile_support, verify, target


def model(rows, witness):
    return {'domain_id': 'finite-exact', 'states': [str(i) for i in range(len(witness))],
            'zero_moments': rows, 'witness': witness}


class AnchoredSupportTests(unittest.TestCase):
    def test_stalled_singles_pair_composition(self):
        m = model([[1,-1,1],[-1,1,0]], ['1/2','1/2',0])
        self.assertEqual(compile_support(m, pairs=False)['status'], 'OUTER_SUPPORT')
        c = compile_support(m)
        self.assertEqual(c['support'], ['0','1'])
        self.assertEqual(c['status'], 'EXACT_SUPPORT')
        self.assertTrue(verify(m,c))

    def test_chain_and_two_distinct_consumers(self):
        points = list(itertools.product(range(3), repeat=3))
        pts = [tuple(F(x,2) for x in p) for p in points]
        rows = [[str(p[0]*(1-p[0])) for p in pts]]
        rows += [[str((p[i+1]-p[i])**2-p[i]*(1-p[i])) for p in pts] for i in range(2)]
        m = model(rows, ['1/2']+[0]*(len(pts)-2)+['1/2'])
        c = compile_support(m,pairs=False)
        self.assertEqual(c['support'], ['0',str(len(pts)-1)])
        self.assertTrue(verify(m,c))
        self.assertEqual(target(m,c,[str(p[0]-p[2]) for p in pts])['value'], '0')
        self.assertEqual(target(m,c,[str(p[0]) for p in pts])['status'], 'VARIABLE')

    def test_unanchored_cycle_has_original_witness(self):
        m = model([[1,-1,0],[-1,1,0]], ['1/3']*3)
        c = compile_support(m)
        self.assertEqual(c['support'], m['states'])
        self.assertEqual(target(m,c,[0,0,1])['status'], 'VARIABLE')

    def test_constant_nontrivial_row_span(self):
        m = model([[1,-1,0]], ['1/3']*3)
        c = compile_support(m)
        t = target(m,c,[3,1,2])
        self.assertEqual((t['status'],t['value']),('CONSTANT','2'))

    def test_partial_does_not_claim_possible(self):
        m = model([], [1,0,0])
        c = compile_support(m)
        self.assertEqual(c['status'],'OUTER_SUPPORT')
        self.assertEqual(target(m,c,[0,1,0])['status'],'OPEN')
        self.assertEqual(target(m,c,[2,2,2])['value'],'2')

    def test_tampered_certificate_and_domain(self):
        m = model([[0,1]], [1,0]); c = compile_support(m)
        for field,val in [('support',['0','1']),('coefficients',['-1']),('status','OUTER_SUPPORT')]:
            bad = dict(c); bad[field]=val
            self.assertFalse(verify(m,bad))
        bad = copy.deepcopy(m); bad['domain_id']='continuous'
        self.assertFalse(verify(bad,c))
        bad = copy.deepcopy(m); bad['zero_moments']=[[0,-1]]
        self.assertFalse(verify(bad,c))

    def test_invalid_witness_and_float_rejected(self):
        for m in [model([[1,1]],[1,0]), model([[0,1]],[0.9,0.1]), model([],[-1,2])]:
            with self.assertRaises(ValueError): compile_support(m)

    def test_composition_beyond_pairs(self):
        m = model([[1,-1,1],[-1,1,1],[1,-1,-1]], ['1/2','1/2',0])
        c = compile_support(m,pairs=False,combinations=[[1,1,0]])
        self.assertEqual(c['status'],'EXACT_SUPPORT')
        self.assertTrue(verify(m,c))

    def test_negative_coefficients_and_rational_scale(self):
        m = model([[0,-1,0],[0,'1/3',-2]], [1,0,0])
        c=compile_support(m,pairs=False)
        self.assertEqual(c['support'],['0'])
        self.assertTrue(verify(m,c))

    def test_random_soundness_against_full_grid_laws(self):
        rng=random.Random(820)
        for _ in range(120):
            n=4; rows=[[rng.randint(-2,2) for _ in range(n)] for _ in range(3)]
            # Enumerate all denominator-four laws independently, and retain a compatible law.
            laws=[tuple(F(x,4) for x in a) for a in itertools.product(range(5),repeat=n)
                  if sum(a)==4 and all(sum(x*y for x,y in zip(r,a))==0 for r in rows)]
            if not laws: continue
            w=[str(sum(p[i] for p in laws)/len(laws)) for i in range(n)]
            m=model(rows,w);c=compile_support(m)
            self.assertTrue(verify(m,c))
            for p in laws:
                self.assertTrue(all(str(i) in c['support'] for i,x in enumerate(p) if x))

if __name__=='__main__': unittest.main()
