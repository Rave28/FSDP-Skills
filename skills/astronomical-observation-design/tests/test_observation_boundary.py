"""Public synthetic regression cases; independent rational witness checks."""
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from observation import solve


def example():
    return json.loads((ROOT / 'examples/period-alias.json').read_text())


class TestModelBoundary(unittest.TestCase):
    def test_reject_shared_error(self):
        d = example(); d['shared_error'] = True
        with self.assertRaisesRegex(ValueError, 'unsupported.*shared_error'):
            solve(d)

    def test_reject_magnitude_template(self):
        d = example(); d['hypotheses'][0]['flux_unit'] = 'magnitude'
        with self.assertRaisesRegex(ValueError, 'unsupported.*flux_unit'):
            solve(d)

    def test_reject_bounded_offset(self):
        d = example(); d['zero_points'][0]['offset_bounds'] = [0, 0]
        with self.assertRaisesRegex(ValueError, 'unsupported.*offset_bounds'):
            solve(d)

    def test_reject_nonuniform_response(self):
        d = example(); d['windows'][0]['response'] = 'instantaneous'
        with self.assertRaisesRegex(ValueError, 'unsupported.*response'):
            solve(d)


class TestExposureContrasts(unittest.TestCase):
    def test_fractional_phase_and_negative_start(self):
        # Independently partition the exposure at the shifted half-unit breaks.
        d = dict(mode='schedule', exposure_budget='3/2',
                 hypotheses=[dict(id='A', segments=[['1/2', 0], ['1/2', 4]], phase_offset='1/4'),
                             dict(id='B', segments=[[1, 2]])],
                 zero_points=[dict(id='g', calibrated=True)],
                 windows=[dict(id='w', start='-1/2', duration='3/2', error=0, zero_point='g', resource='r')])
        r = solve(d)
        # t+1/4 runs from -1/4 to 5/4: total bright time 3/4.
        self.assertEqual(r['predictions']['A']['w'], F(2))
        self.assertEqual(r['predictions']['B']['w'], F(2))
        self.assertIsNone(r['selected'])
        # A shorter shifted exposure sees only the bright segment.
        d['windows'][0].update(start='1/4', duration='1/2')
        r = solve(d)
        self.assertEqual(r['predictions']['A']['w'], F(4))
        self.assertEqual(r['selected']['windows'], ('w',))

    def test_offset_contrast_and_touching(self):
        d = example(); d['check_schedule'] = ['early', 'late']
        for w in d['windows']:
            w['error'] = '1/2'
        r = solve(d); a = r['checked_schedule'][0]
        self.assertFalse(a['separated'])
        self.assertEqual(a['offsets']['camera']['period_four'], F(1))
        for h in a['pair']:
            for w, y in a['common_observations'].items():
                self.assertEqual(y, r['predictions'][h][w] + a['offsets']['camera'][h] + a['errors'][h][w])
                self.assertLessEqual(abs(a['errors'][h][w]), F(1, 2))
        for w in d['windows']:
            w['error'] = '3/8'
        a = solve(d)['checked_schedule'][0]
        self.assertTrue(a['separated'])
        self.assertEqual(a['separation_margin'], F(1, 2))

    def test_ineligible_and_overhead_vs_exposure_budget(self):
        d = example(); d.pop('check_schedule'); d['exposure_budget'] = 2
        d['windows'][0]['overhead'] = 3
        d['windows'][1]['eligible'] = False
        self.assertIsNone(solve(d)['selected'])
        d['windows'][0]['overhead'] = 2  # [0,3) and [3,4) meet, no overlap.
        r = solve(d)
        self.assertEqual(r['selected']['windows'], ('early', 'late'))
        self.assertEqual(r['selected']['exposure'], F(2))


if __name__ == '__main__':
    unittest.main()
