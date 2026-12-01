import unittest
from fractions import Fraction as F
from coefficient_contrast import compile_weights, estimate, run

# Seven readings, with four distinct symmetric settings.
T=list(map(F,range(-3,4)))
V=list(map(F,['.8','1.2','.8','1.2','.8','1.2','.8']))
Z=list(map(F,[0,1,1,0,1,1,0]))

class Tests(unittest.TestCase):
    def test_moments(self):
        w,u=compile_weights(T,V,Z)
        cols=[[F(1)]*7,T,[t*t for t in T],V,[t*v for t,v in zip(T,V)],[z*v for z,v in zip(Z,V)],[t*z*v for t,z,v in zip(T,Z,V)]]
        self.assertEqual([sum(a*b for a,b in zip(w,c)) for c in cols],[0,0,0,1,0,0,0])
        self.assertEqual([sum(a*b for a,b in zip(u,c)) for c in cols],[0,0,0,0,0,1,0])
    def test_exact_unknown_drift(self):
        w,u=compile_weights(T,V,Z)
        y=[(F(11,10)+t/100)*((F(10)+F(5)*z)*v-3-t/5)+1+t/8+t*t/11 for t,v,z in zip(T,V,Z)]
        r=estimate(w,u,y,[F(0)]*7,(F(5),F(5)))
        self.assertEqual(r['interval'],['10','10'])
    def test_fixed_voltage_blind(self):
        self.assertIsNone(compile_weights(T,[F(1)]*7,Z))
    def test_no_reference_blind(self):
        self.assertIsNone(compile_weights(T,V,[F(0)]*7))
    def test_rank_deficient_but_estimable(self):
        t=list(map(F,[-1,0,1,2,3,4]));v=list(map(F,['1.2','.8','1.2','.8','1.2','.8']));z=list(map(F,[0,1,0,0,0,0]))
        w,u=compile_weights(t,v,z)
        self.assertEqual(len(w),6)
        self.assertEqual(sum(a*b for a,b in zip(u,[zz*vv for zz,vv in zip(z,v)])),1)
    def test_zero_denominator(self):
        w,u=compile_weights(T,V,Z)
        self.assertEqual(estimate(w,u,[F(0)]*7,[F(0)]*7,(F(5),F(5)))['status'],'DENOMINATOR_NOT_POSITIVE')
    def test_shared_error_bounds(self):
        r=estimate([F(1),F(-1)],[F(1),F(0)],[F(10),F(5)],[F(1),F(0)],(F(2),F(2)))
        self.assertEqual(r['interval'],['8/9','12/11'])
    def test_negative_reference(self):
        with self.assertRaises(ValueError): estimate([F(1)],[F(1)],[F(1)],[F(0)],(F(-1),F(1)))
    def test_bad_time(self):
        with self.assertRaises(ValueError): compile_weights([F(0)]*7,V,Z)
    def test_invalid_indicator(self):
        with self.assertRaises(ValueError): compile_weights(T,V,[F(2)]*7)
    def test_malformed_input(self):
        with self.assertRaises(ValueError): run({'times':[0,1]})
    def test_uncertain_reference(self):
        self.assertEqual(estimate([F(1)],[F(1)],[F(10)],[F(0)],(F(4),F(6)))['interval'],['4','6'])
    def test_inconsistent_negative_target(self):
        r=estimate([F(1),F(0)],[F(0),F(1)],[F(-2),F(1)],[F(0),F(0)],(F(5),F(5)))
        self.assertEqual(r['status'],'NO_POSITIVE_TARGET_IN_OUTER_BOX')
    def test_noncentral_origin(self):
        t=list(map(F,[0,1,2,3,4,5]));v=list(map(F,['1.2','.8','1.2','.8','1.2','.8']));z=list(map(F,[0,1,0,0,0,0]))
        self.assertIsNone(compile_weights(t,v,z))
    def test_common_voltage_scale(self):
        w,u=compile_weights(T,V,Z)
        y=[(1+t/100)*((10+5*z)*v*F(9,10)-3-t/5)+1 for t,v,z in zip(T,V,Z)]
        self.assertEqual(estimate(w,u,y,[F(0)]*7,(F(5),F(5)))['interval'],['10','10'])
    def test_unknown_offset_design(self):
        t=list(map(F,range(-4,5)))
        # From center outward: low/off, high/off, low/on, high/on, low/off.
        v=list(map(F,['.8','1.2','.8','1.2','.8','1.2','.8','1.2','.8']))
        z=list(map(F,[0,1,1,0,0,0,1,1,0]))
        w,u=compile_weights(t,v,z,unknown_voltage_offset=True)
        y=[(1+ti/100)*((10+5*zi)*(vi*F(9,10)+F(1,7))-3-ti/5)+1+ti*ti/10 for ti,vi,zi in zip(t,v,z)]
        self.assertEqual(estimate(w,u,y,[F(0)]*9,(F(5),F(5)))['interval'],['10','10'])
    def test_seven_offset_obstruction(self):
        self.assertIsNone(compile_weights(T,V,Z,unknown_voltage_offset=True))
    def test_invalid_offset_flag(self):
        with self.assertRaises(ValueError): compile_weights(T,V,Z,unknown_voltage_offset='yes')

if __name__=='__main__': unittest.main()
