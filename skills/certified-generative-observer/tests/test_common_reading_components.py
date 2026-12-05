"""Exact disjoint parameter sets and source-bound algebraic endpoints."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import sympy as s

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import common_reading_envelope as model

READINGS = [(1, 1), (2, 2), (3, '5/2')]


class ComponentEnvelopeTests(unittest.TestCase):
    def test_gap_excludes_interior_stationary_parameter(self):
        out = model.analyze_union(READINGS, [[0, '1/2'], ['3/2', 2]], 4)
        self.assertEqual(out['candidate_parameters'], [0, s.Rational(1, 2), s.Rational(3, 2), 2])
        self.assertLess(out['upper'], model.analyze(READINGS, [0, 2], 4)['upper'])
        pieces = [model.analyze(READINGS, interval, 4) for interval in [[0, '1/2'], ['3/2', 2]]]
        self.assertEqual(out['upper'], max(p['upper'] for p in pieces))
        self.assertEqual(out['lower'], min(p['lower'] for p in pieces))

    def test_attainable_values_need_not_fill_envelope_hull(self):
        out = model.analyze_union(READINGS, [[2, 2], [0, 0]], 4)
        self.assertEqual(out['candidate_parameters'], [0, 2])
        self.assertEqual([(c['lower'], c['upper']) for c in out['components']],
                         [(s.Rational(5, 2), s.Rational(5, 2)), (s.Rational(151, 54), s.Rational(151, 54))])
        self.assertLess(out['components'][0]['upper'], out['components'][1]['lower'])

    def test_overlapping_and_touching_intervals_are_normalized(self):
        out = model.analyze_union(READINGS, [[1, 2], [0, 1], ['1/2', '3/2']], 4)
        self.assertEqual([c['h_interval'] for c in out['components']], [[0, 2]])
        expected = model.analyze(READINGS, [0, 2], 4)
        self.assertEqual({k: out[k] for k in expected}, expected)

    def test_source_ldr_endpoint_is_exact(self):
        endpoint = {'polynomial': [420327, 1038, -1177], 'isolation': ['51/1000', '52/1000']}
        pts = [(1, '1/16'), (2, '9/169'), (3, '4/81')]
        out = model.analyze_union(pts, [[endpoint, '5/3']], 4)
        alpha = (s.sqrt(1979976960)-1038)/840654
        self.assertEqual(s.simplify(out['components'][0]['h_interval'][0]-alpha), 0)
        A = (-1557*alpha**2+7062*alpha+16891)/219024
        B = (4257*alpha**2+13890*alpha-2527)/292032
        C = (17721*alpha**2-1038*alpha+1177)/438048
        self.assertEqual(s.simplify(out['upper']-(A+8*B+16*C)/(1+4*alpha)**2), 0)
        self.assertGreater(out['upper'], s.Rational(4, 81))

    def test_algebraic_interval_root_uniqueness_and_bad_inputs(self):
        good = {'polynomial': [1, 0, -2], 'isolation': [1, 2]}
        out = model.analyze_union([(1, 1), (2, 2)], [[good, good]], 3)
        self.assertEqual(out['candidate_parameters'], [s.sqrt(2)])
        bad = [[], [[0, -1]], [[0, True]], [[{'polynomial': [1, 0, -2], 'isolation': [-2, 2]}, 3]],
               [[{'polynomial': [1, 0, -2], 'isolation': [0, 1]}, 3]],
               [[{'polynomial': [0, 0], 'isolation': [0, 1]}, 3]],
               [[{'polynomial': [1, 'sqrt(2)'], 'isolation': [0, 1]}, 3]],
               [[{'polynomial': [1, 0, -2], 'isolation': [1, 2], 'extra': 0}, 3]]]
        for intervals in bad:
            with self.subTest(intervals=intervals), self.assertRaises(ValueError):
                model.analyze_union(READINGS, intervals, 4)

    def test_cli_union_and_ambiguous_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / 'fixture.json'
            data = {'readings': READINGS, 'h_intervals': [[0, 0], [2, 2]], 'query': 4}
            f.write_text(json.dumps(data))
            cmd = [sys.executable, '-B', str(ROOT/'scripts/common_reading_envelope.py'), str(f)]
            out = json.loads(subprocess.check_output(cmd, text=True))
            self.assertEqual([c['lower'] for c in out['components']], ['5/2', '151/54'])
            f.write_text(json.dumps(dict(data, h_interval=[0, 2])))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_nonradical_root_and_shared_algebraic_endpoint(self):
        root = {'polynomial': [1, 0, 0, 0, -1, -1], 'isolation': [1, 2]}
        repeated = {'polynomial': [1, 0, 0, 0, -2, -2, 0, 0, 1, 2, 1], 'isolation': [1, 2]}
        # Same real root through a squared polynomial: no artificial gap.
        pts = [(1, 1), (2, 2)]
        out = model.analyze_union(pts, [[0, root], [repeated, 2]], 3)
        self.assertEqual([c['h_interval'] for c in out['components']], [[0, 2]])
        exact = model.analyze_union(pts, [[root, root]], 3)
        self.assertIsInstance(exact['candidate_parameters'][0], s.CRootOf)
        self.assertEqual(exact['lower'], exact['upper'])

    def test_constant_family_and_common_reading_preserve_point_images(self):
        out = model.analyze_union([(1, '2/3'), (2, '2/3'), (3, '2/3')], [[0, 0], [2, 3]], 7)
        self.assertEqual(out['A_prime'], 0)
        self.assertEqual([(c['lower'], c['upper']) for c in out['components']], [(s.Rational(2, 3), s.Rational(2, 3))]*2)
        out = model.analyze_union(READINGS, [[0, 0], [2, 3]], 2)
        self.assertEqual(out['lower'], 2)
        self.assertEqual(out['upper'], 2)

if __name__ == '__main__':
    unittest.main()
