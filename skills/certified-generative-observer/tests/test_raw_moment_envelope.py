"""Original-semantics checks for the exact positive-mixture envelope."""
import sys
import unittest
from fractions import Fraction as F
from math import comb
from pathlib import Path
from random import Random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from raw_moment_envelope import solve


def evaluate(model,n):
    return (sum(F(b)*comb(n,j) for j,b in enumerate(model['polynomial_newton']))
            +sum(F(b)*F(q)**n for q,b in model['components']))


class RawMomentEnvelopeTests(unittest.TestCase):
    def fixture(self,**kwargs):
        return dict(order=1,readings=['1','1/2','5/16','7/32'],
                    support=['0','1'],indices=[4,5,9],**kwargs)

    def test_ex14_open_original_record(self):
        r=solve(self.fixture())
        self.assertEqual(r['moments'],['1/2','3/16','3/32'])
        self.assertEqual(r['bounds'][0],dict(index=4,lower='49/320',upper='11/64',
                                           lower_attained=False,upper_attained=False))
        self.assertIsNone(r['attaining_models'])
        for pair in r['approximating_models']:
            for model in pair.values():
                self.assertEqual([evaluate(model,n) for n in range(4)],list(map(F,self.fixture()['readings'])))
                self.assertTrue(all(0<F(q)<1 and F(b)>0 for q,b in model['components']))
                for bound in r['bounds']:
                    self.assertLess(F(bound['lower']),evaluate(model,bound['index']))
                    self.assertLess(evaluate(model,bound['index']),F(bound['upper']))
        for key,sign in [('lower',-1),('upper',1)]:
            vals=[evaluate(pair[key],4) for pair in r['approximating_models']]
            self.assertTrue(all(sign*(b-a)>0 for a,b in zip(vals,vals[1:])))

    def test_closed_interior_and_even_odd_order(self):
        rng=Random(81)
        for m in range(5):
            for _ in range(12):
                orig=dict(polynomial_newton=[str(F(rng.randint(-8,8),3)) for _ in range(m)],
                          components=[[str(F(rng.randrange(2,9),10)),str(F(rng.randrange(1,8),5))] for _ in range(3)])
                y=[evaluate(orig,n) for n in range(m+3)]
                r=solve(dict(order=m,readings=list(map(str,y)),support=['1/10','9/10'],
                             boundary='closed',indices=list(range(m+3,m+9))))
                for label,model in r['attaining_models'].items():
                    self.assertEqual([evaluate(model,n) for n in range(m+3)],y)
                    for row in r['bounds']:
                        self.assertEqual(evaluate(model,row['index']),F(row[label]))
                for row in r['bounds']:
                    self.assertTrue(row['lower_attained'] and row['upper_attained'])
                    self.assertLessEqual(F(row['lower']),evaluate(orig,row['index']))
                    self.assertLessEqual(evaluate(orig,row['index']),F(row['upper']))

    def test_single_mode_open_attainment(self):
        model=dict(polynomial_newton=['7','-2'],components=[['1/3','9']])
        r=solve(dict(order=2,readings=[str(evaluate(model,n)) for n in range(5)],
                     support=['0','1'],indices=[5,10]))
        self.assertEqual(r['attaining_models']['lower'],model)
        for row in r['bounds']:
            self.assertEqual(row['lower'],row['upper'])
            self.assertTrue(row['lower_attained'])

    def test_incompatible_record_no_prediction(self):
        r=solve(dict(order=0,readings=['1','1/2','1/8'],support=['0','1'],indices=[3]))
        self.assertEqual(r['status'],'INCONSISTENT')
        self.assertNotIn('bounds',r)

    def test_zero_mass_outside_declared_positive_class(self):
        r=solve(dict(order=1,readings=['4','4','4','4'],support=['0','1'],indices=[4]))
        self.assertEqual(r['status'],'INCONSISTENT')
        self.assertNotIn('bounds',r)

    def test_reject_unsupported_inputs(self):
        d=self.fixture()
        for bad in [dict(boundary='closed'),dict(order=True),dict(readings=[1,.5,'5/16','7/32']),
                    dict(indices=[3]),dict(indices=[1002]),dict(support=['-1','1']),
                    dict(readings=d['readings']+['1/8']),dict(order=17),dict(noise='1/10')]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                solve(dict(d,**bad))

if __name__=='__main__':unittest.main()
