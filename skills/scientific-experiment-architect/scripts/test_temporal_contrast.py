import unittest
from fractions import Fraction as F
import math
from temporal_contrast import (window_bound, balance_bound, finite_certificate, ramp_gain, ideal_radius)

class TemporalTests(unittest.TestCase):
    def test_ideal_slew_barrier_with_noise(self):
        self.assertEqual(ideal_radius(F(2,5),F(20),F(12),F(1,50)),F(7,10))
    def test_prior_clips_radius(self):
        self.assertEqual(ideal_radius(1,1,2,1,F(1,3)),F(1,3))
    def test_slew_barrier_zero_slew_rejected(self):
        with self.assertRaises(ValueError):ideal_radius(1,0,2,1)
    def test_window_before_delay(self):
        v=window_bound(.03,.005,.01,.4,20,.03,.4,12,.02)
        self.assertEqual(v['delayed_error'],0)
        self.assertAlmostEqual(v['radius'],.14886467348909052,places=11)
    def test_window_no_delay_ramp(self):
        v=window_bound(.015,.005,.01,.4,20,0,0,12,0)
        self.assertAlmostEqual(v['radius'],.6)
    def test_window_initial_state_cost(self):
        a=window_bound(.03,.005,.01,.4,20,.03,.4,12,.02)
        b=window_bound(.03,.005,.01,.4,20,.03,.4,12,.02,.1)
        self.assertGreater(b['radius'],a['radius'])
        self.assertLess(b['initial_error'],.1)
    def test_finite_aperture_at_end_not_instantaneous(self):
        self.assertLess(ramp_gain(.02,.005,.01,.4,20),ramp_gain(.02,.001,.01,.4,20))
    def test_tiny_signal_stable(self):
        self.assertGreater(ramp_gain(1e-8,5e-9,.1,.4,20),0)
    def test_invalid_window(self):
        with self.assertRaises(ValueError):window_bound(.01,.02,.01,.4,20,.03,.4,12,.02)
    def test_balance_ramp(self):
        x=balance_bound(.005,.01,.4,20,12,.02,.02)
        self.assertAlmostEqual(x['contrast'],.1)
        self.assertAlmostEqual(x['radius'],(.06+.04+.16)/.1)
    def test_balance_plateau(self):
        x=balance_bound(.02,.01,.4,20,12,.02,.02)
        self.assertAlmostEqual(x['contrast'],.3)
    def test_exact_four_sample_certificate(self):
        c=finite_certificate([0,0,0,1,1,0],'1/2',['1/10']*5,['1/50']*6,['0','1/3','-1','0','2','-4/3'],{'offset':'-1/50','increments':['0','2/25','1/10','0','-1/10'],'errors':['1/50','1/50','-1/50','1/150','1/50','-1/50']})
        self.assertEqual(c['radius'],'29/150');self.assertEqual(c['best_pair_radius'],'51/200');self.assertTrue(c['optimality_certified'])
    def test_contrast_without_lower_witness(self):
        c=finite_certificate([0,1],0,['1/10'],['1/50']*2,[-1,1])
        self.assertEqual(c['radius'],'7/50');self.assertFalse(c['optimality_certified'])
    def test_wrong_contrast_rejected(self):
        with self.assertRaises(ValueError):finite_certificate([0,1],0,['1/10'],['1/50']*2,[1,1])
    def test_wrong_witness_rejected(self):
        with self.assertRaises(ValueError):finite_certificate([0,1],0,['1/10'],['1/50']*2,[-1,1],{'offset':0,'increments':[1],'errors':[0,0]})
    def test_malformed_numeric_rejected(self):
        with self.assertRaises(ValueError):finite_certificate([0,1],True,[0],[0,0],[-1,1])
    def test_nonfinite_window_rejected(self):
        with self.assertRaises(ValueError):window_bound(.03,.005,.01,.4,20,.03,.4,12,math.nan)

if __name__=='__main__':unittest.main()
