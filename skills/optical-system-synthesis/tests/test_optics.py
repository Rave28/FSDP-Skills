import sys,unittest,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import optics

def chain(es,box=['1/10','1/20'],**kw):return dict(mode='chain',elements=es,ray_box=box,**kw)
def drift(l,**kw):return dict(kind='drift',length=l,**kw)
def lens(p,**kw):return dict(kind='lens',power=p,**kw)

class Tests(unittest.TestCase):
    def test_thin_lens_imaging(self):
        r=optics.run(chain([drift(3),lens('1/2'),drift(6)]));self.assertEqual(r['magnification'],-2);self.assertTrue(r['is_imaging_plane'])
    def test_future_image(self):
        r=optics.run(chain([drift(3),lens('1/2')]));self.assertEqual(r['additional_signed_image_distance'],6)
    def test_no_finite_plane(self):
        r=optics.run(chain([drift(2),lens('1/2')]));self.assertIsNone(r['additional_signed_image_distance'])
    def test_virtual_image(self):
        r=optics.run(chain([drift(1),lens('1/2')]));self.assertEqual(r['additional_signed_image_distance'],-2);self.assertFalse(r['real_downstream_image'])
    def test_reduced_angle_refraction(self):
        r=optics.run(chain([dict(kind='interface',out_index='3/2',curvature=0),drift(3)],output_ray=[0,'3/40']));self.assertEqual(r['mapped_ray'],[F(3,20),F(3,40)]);self.assertEqual(r['output_index'],F(3,2))
    def test_relay(self):
        r=optics.run({'mode':'relay','length':12,'magnification':-2,'ray_box':['1/10','1/20']});self.assertEqual(r['focal_lengths'],[2,4]);self.assertEqual(r['required_lens_half_apertures'],[F(1,5),F(3,10)]);self.assertTrue(r['chain']['is_afocal'])
    def test_aperture_failure_with_image(self):
        r=optics.run({'mode':'relay','length':12,'magnification':-2,'ray_box':['1/10','1/20'],'lens_apertures':['19/100','3/10']});self.assertTrue(r['chain']['is_imaging_plane']);self.assertFalse(r['chain']['all_declared_stops_pass'])
    def test_fourier_plane(self):
        r=optics.run(chain([lens('1/2'),drift(2)]));self.assertTrue(r['ray_fourier_plane']);self.assertFalse(r['is_imaging_plane'])
    def test_angle_failure(self):
        r=optics.run(chain([lens(10)]));self.assertFalse(r['all_rays_within_declared_angle_limit'])
    def test_invalid(self):
        for es in [[drift(-1)],[dict(kind='interface',out_index=0,curvature=0)],[lens(1,aperture=-1)],[None]]:
            with self.assertRaises(ValueError):optics.run(chain(es))
    def test_invalid_relay(self):
        for m in [0,1]:
            with self.assertRaises(ValueError):optics.run({'mode':'relay','length':12,'magnification':m,'ray_box':[0,0]})
    def test_generated_corner_oracle(self):
        rng=random.Random(44)
        for _ in range(80):
            es=[drift(rng.randint(0,5)),lens(str(F(rng.randint(-3,3),5))),drift(rng.randint(0,5)),lens(str(F(rng.randint(-3,3),5))),drift(rng.randint(0,5))]
            box=[F(1,10),F(1,20)];r=optics.run(chain(es,[str(b) for b in box]));rays=[(a*box[0],b*box[1]) for a,b in itertools.product([-1,1],repeat=2)]
            for e,p in zip(es,r['planes']):
                if e['kind']=='drift':rays=[(y+F(e['length'])*u,u) for y,u in rays]
                else:rays=[(y,u-F(e['power'])*y) for y,u in rays]
                self.assertEqual(p['max_abs_height'],max(abs(y) for y,u in rays));self.assertEqual(p['max_abs_physical_angle'],max(abs(u) for y,u in rays))
    def test_generated_relays(self):
        rng=random.Random(99)
        for _ in range(30):
            m=-F(rng.randint(1,8),rng.randint(1,8));l=rng.randint(1,50);r=optics.run({'mode':'relay','length':l,'magnification':str(m),'ray_box':[0,0]});self.assertEqual(r['chain']['matrix'],[[m,0],[0,1/m]])
if __name__=='__main__':unittest.main()
