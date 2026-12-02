"""Exact synthetic ray-domain contracts; not device measurements."""
import itertools
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import ray_support


def chain(elements, box, **kw):
    return dict(mode='chain', elements=elements, ray_box=box, **kw)


def relay(apertures):
    return dict(mode='relay', length=12, magnification=-2,
                ray_box=['1/10', '1/20'], lens_apertures=apertures)


class TestRaySupport(unittest.TestCase):
    def test_unclipped_relay_preserves_full_rectangle(self):
        r = ray_support.run(relay(['1/5', '3/10']))
        self.assertEqual(r['geometric_area_fraction'], 1)
        self.assertEqual(r['dimension'], 2)
        self.assertEqual(r['output_height']['range'], [F(-1,5), F(1,5)])
        self.assertTrue(r['all_declared_stops_pass'])

    def test_same_matrix_distinct_observable_support(self):
        # Independent solution: s=y+2u, t=-2y+2u; y=(s-t)/3,
        # u=(2s+t)/6, determinant 6, both strip corners inside box.
        r = ray_support.run(relay(['1/20', '1/10']))
        self.assertEqual(r['matrix'], [[-2,0],[0,F(-1,2)]])
        self.assertFalse(r['all_declared_stops_pass'])
        self.assertEqual(r['input_area'], F(1,300))
        self.assertEqual(r['geometric_area_fraction'], F(1,6))
        self.assertEqual(r['output_height']['range'], [F(-1,10),F(1,10)])
        self.assertEqual(r['output_reduced_angle']['range'], [F(-1,60),F(1,60)])
        vertices = {((s-t)/3,(2*s+t)/6) for s,t in itertools.product(
            [F(-1,20),F(1,20)], [F(-1,10),F(1,10)])}
        self.assertEqual(set(map(tuple,r['input_polygon'])), vertices)
        for k, row in [('output_height',[-2,0]),('output_reduced_angle',[0,F(-1,2)])]:
            for value,w in zip(r[k]['range'],r[k]['input_witnesses']):
                self.assertIn(tuple(w), vertices)
                self.assertEqual(sum(a*b for a,b in zip(row,w)),value)

    def test_zero_apertures_preserve_degenerate_sets(self):
        r = ray_support.run(chain([dict(kind='stop',aperture=0)], [1,1]))
        self.assertEqual(r['dimension'],1)
        self.assertEqual(set(map(tuple,r['input_polygon'])),{(0,-1),(0,1)})
        self.assertEqual(r['geometric_area_fraction'],0)
        r = ray_support.run(chain([dict(kind='stop',aperture=0),
                                   dict(kind='drift',length=1,aperture=0)], [1,1]))
        self.assertEqual(r['dimension'],0)
        self.assertEqual(r['input_polygon'],[[0,0]])

    def test_degenerate_input_box_fraction_not_defined(self):
        r = ray_support.run(chain([dict(kind='drift',length=1,aperture='1/2')], [0,1]))
        self.assertIsNone(r['geometric_area_fraction'])
        self.assertEqual(r['dimension'],1)
        self.assertEqual(r['output_height']['range'],[F(-1,2),F(1,2)])

    def test_refraction_and_angle_screen_not_aperture(self):
        r = ray_support.run(chain([dict(kind='interface',out_index=2,curvature=0)],
                                  [1,'1/5'], angle_limit='3/20'))
        self.assertEqual(r['geometric_area_fraction'],1)
        self.assertEqual(r['output_physical_angle']['range'],[F(-1,10),F(1,10)])
        self.assertEqual(r['max_abs_physical_angle_among_admitted'],F(1,5))
        self.assertFalse(r['all_aperture_admitted_rays_within_declared_angle_limit'])

    def test_clipping_can_restore_declared_angle_screen(self):
        r = ray_support.run(chain([dict(kind='stop',aperture='1/20'),
                                   dict(kind='lens',power=1)], [1,'1/20']))
        self.assertEqual(r['max_abs_physical_angle_among_admitted'],F(1,10))
        self.assertTrue(r['all_aperture_admitted_rays_within_declared_angle_limit'])

    def test_unsupported_fields_still_rejected(self):
        for d in [dict(relay([1,1]),wavelength=500),
                  chain([dict(kind='lens',power=1,tilt='1/100')],[1,1]),
                  chain([dict(kind='stop',aperture=1)],[1,1],ray_covariance=[1,0])]:
            with self.assertRaises(ValueError):
                ray_support.run(d)


if __name__ == '__main__':
    unittest.main()
