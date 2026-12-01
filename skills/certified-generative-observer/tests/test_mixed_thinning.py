import unittest,sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from mixed_thinning import analyze, example

class Tests(unittest.TestCase):
    def test_two_groups(self):
        r=analyze(example(1,2,3));self.assertEqual(r['mass'],'1');self.assertEqual(r['cross_identity']['initial'],'6');self.assertEqual(r['cross_identity']['terminal'],'6');self.assertEqual(F(r['mean_K']), F(r['cross_identity']['upper_mean'])-F(r['cross_identity']['imbalance_correction']))
    def test_all_seed(self):
        r=analyze(example(3,0,0));self.assertEqual(r['mean_K'],'3');self.assertEqual(r['full_probability'],'1')
    def test_full_cascade_and_boundary(self):
        r=analyze(example(1,1,1));self.assertGreater(F(r['full_probability']),0);self.assertLess(F(r['full_probability']),1)
    def test_higher_moment(self):
        r=analyze(example(1,3,3));self.assertTrue(all(x['initial']==x['terminal'] for x in r['factorial_checks']))
    def test_product_mismatch(self):
        d=example(1,1,1);d['survival_A']=[1,1,1,0];r=analyze(d);self.assertIsNone(r['cross_identity'])
    def test_bad_law(self):
        for seq in [[1,0,'1/2',0],[1,1,0,0],[1,1,1,1],[1,1,0],[1,1.0,1,0]]:
            d=example(1,1,1);d['survival_A']=seq
            with self.subTest(seq=seq),self.assertRaises(ValueError):analyze(d)
