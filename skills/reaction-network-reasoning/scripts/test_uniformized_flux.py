import unittest
from fractions import Fraction as F
from uniformized_flux import exp_bounds, certify, display, unique

def case(mode, values, error='0', step='1/10'):
    return dict(mode=mode,rate_cap='1',mass_cap='1',step=step,readings=[dict(value=str(v),error=error) for v in values])

class Tests(unittest.TestCase):
    def test_exp(self):
        lo,hi=exp_bounds(F(1)); self.assertTrue(lo < F('2.718281828459045235360287471') < hi)
        self.assertEqual(exp_bounds(F(0)),(F(1),F(1)))
    def test_zero_cut(self):
        self.assertEqual(certify(case('cut',[0]))['interval'],(F(0),F(0)))
    def test_zero_directed(self):
        self.assertEqual(certify(case('directed',[0,0]))['interval'],(F(0),F(0)))
    def test_zero_current_not_zero_inferred(self):
        lo,hi=certify(case('current',[0]))['interval']; self.assertLess(lo,0); self.assertGreater(hi,0)
    def test_inconsistent(self):
        self.assertEqual(certify(case('cut',[2]))['status'],'INCONSISTENT_WITH_BOUNDS')
    def test_cut_saturation(self):
        # Exact symmetric 2-state at rate 1, rounded observation with a hard bound.
        lo,hi=certify(case('cut',['0.090634623461'],error='1/1000000000000'))['interval']; self.assertLessEqual(lo,1); self.assertEqual(hi,1)
    def test_prefix(self):
        data=case('directed',['0.0560149','0.1040000'],error='0.01'); r=certify(data); self.assertEqual(len(r['prefixes']),2); self.assertTrue(r['interval'][0]>=r['prefixes'][0][0])
    def test_direction(self):
        data=case('current',['0.045','0.08'],error='0.001'); lo,hi=certify(data)['interval']; self.assertGreater(lo,0); self.assertLessEqual(lo,hi)
    def test_negative_direction(self):
        lo,hi=certify(case('current',['-0.045','-0.08'],error='0.001'))['interval']; self.assertLess(hi,0)
    def test_invalid(self):
        for k,v in [('step','0'),('rate_cap','-1'),('mass_cap','0'),('mode','unknown'),('step','9'),('readings',[])]:
            d=case('cut',[0]);d[k]=v
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):certify(d)
    def test_bad_error(self):
        with self.assertRaises(ValueError):certify(case('cut',[0],error='-1'))
    def test_invalid_numeric(self):
        for value in ['1e1000000','NaN','1/0', True, 0.1]:
            d=case('cut',[0]);d['rate_cap']=value
            with self.subTest(value=value),self.assertRaises(ValueError):certify(d)
    def test_outward_decimal(self):
        r=display(dict(interval=(F(-1,3),F(1,3)),prefixes=[])); self.assertEqual(r['outward_decimal'],['-0.3333333334','0.3333333334'])
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):unique([('x',1),('x',2)])
    def test_no_even_division_when_alpha_large(self):
        r=certify(case('cut',['0.25','0.25'],error='0.02',step='1')); self.assertIn('status',r)
