import copy, json, sys, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from fiducial_instrument import solve

class BoundedReference(unittest.TestCase):
    def setUp(self):
        self.d=json.loads((ROOT/'examples/fiducial-wide-band.json').read_text())
        self.d['expected_calibration_id']='cal-r2'
        self.d['reference_calibration']={'id':'cal-r2','configuration':self.d['configuration'],'unit':self.d['unit'],'length_bounds':[39,41]}
    def test_independent_length_bound(self):
        self.d['target_band']=['19','21']
        r=solve(self.d)
        self.assertEqual(r['ratio_interval'],[F(99,200),F(101,200)])
        self.assertEqual(r['interval'],[F(3861,200),F(4141,200)])
        self.assertEqual(r['status'],'WITHIN_CONDITIONAL_BAND')
        self.assertEqual(r['calibration_id'],'cal-r2')
    def test_nominal_pass_not_interval_pass(self):
        self.assertEqual(solve(self.d)['status'],'UNRESOLVED_BAND')
    def test_stale_calibration(self):
        self.d['reference_calibration']['id']='cal-r1'
        r=solve(self.d);self.assertEqual(r['status'],'RECALIBRATE_REQUIRED');self.assertNotIn('interval',r)
    def test_wrong_reference_configuration(self):
        self.d['reference_calibration']['configuration']='old'
        self.assertEqual(solve(self.d)['status'],'RECALIBRATE_REQUIRED')
    def test_unit_mismatch(self):
        self.d['reference_calibration']['unit']='cm'
        r=solve(self.d);self.assertEqual(r['status'],'RECALIBRATE_REQUIRED');self.assertNotIn('interval',r)
    def test_no_invented_calibration(self):
        del self.d['reference_calibration']
        with self.assertRaises(ValueError):solve(self.d)
    def test_nominal_outside_length_bound(self):
        self.d['reference_calibration']['length_bounds']=[41,42]
        with self.assertRaises(ValueError):solve(self.d)
    def test_clip_ratio_before_scaling(self):
        # All corrected target/reference ratios exceed 1. A length-space clip
        # against the largest possible reference length would give a false interval.
        self.d['reference_calibration']['length_bounds']=[30,50]
        for row in self.d['readings']:
            row['error_radius']=0
            if row['id']=='target':row['value']=540
        r=solve(self.d);self.assertEqual(r['status'],'INCOMPATIBLE_BRACKET_MODEL');self.assertNotIn('interval',r)
    def test_affine_invariance(self):
        r=solve(self.d)
        for row in self.d['readings']:
            row['value']=3*row['value']+7;row['error_radius']*=3
        self.assertEqual(solve(self.d)['interval'],r['interval'])
    def test_exact_length_reduction(self):
        self.d['reference_calibration']['length_bounds']=[40,40]
        r=solve(self.d);d=copy.deepcopy(self.d);del d['reference_calibration'];del d['expected_calibration_id'];old=solve(d)
        self.assertEqual((r['interval'],r['status']),(old['interval'],old['status']))
    def test_denominator_unresolved_preserved(self):
        self.d['readings'][1]['value']=101
        self.assertEqual(solve(self.d)['status'],'UNRESOLVED_DENOMINATOR')
if __name__=='__main__':unittest.main()
