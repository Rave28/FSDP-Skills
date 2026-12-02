import unittest,sys,random,json,subprocess
from pathlib import Path
from fractions import Fraction as F
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from fields import run,rat,obj
D=lambda v:{'kind':'dirichlet','value':v}
N=lambda h,g:{'kind':'natural','h':h,'g':g}
def field(l,k,f,a,b):return run(dict(mode='field',lengths=l,conductivity=k,source=f,left=a,right=b))
def stack(l,r,layers):return run(dict(mode='stack',left_impedance=l,right_impedance=r,layers=[dict(impedance=z,quarter_turns=m) for z,m in layers]))
class Tests(unittest.TestCase):
    def test_constant_load(self):
        r=field([1],[1],[1],D(0),D(0));self.assertEqual(r['cells'][0]['u_coefficients_local_s'],[0,F(1,2),F(-1,2)]);self.assertEqual(r['exact_functional'],F(-1,24));self.assertEqual(r['p1_energy_gap'],F(1,24))
    def test_series_resistance(self):
        r=field([1,2],[2,1],[0,0],D(1),D(0));self.assertEqual(r['interface_flux_q'],[F(2,5)]*3);self.assertEqual(r['p1_energy_gap'],0)
    def test_robin(self):
        r=field([1],[1],[0],D(1),N(1,0));self.assertEqual(r['nodal_values'],[1,F(1,2)]);self.assertEqual(r['outward_variational_traction'],[F(1,2),F(-1,2)])
    def test_gauge(self):
        r=field([1],[2],[1],N(0,0),N(0,-1));self.assertEqual(r['nodal_values'],[0,F(-1,4)]);self.assertIn('gauge',r['uniqueness'])
    def test_incompatible(self):
        r=field([1],[1],[1],N(0,0),N(0,0));self.assertEqual(r['status'],'INCOMPATIBLE_NEUMANN_DATA');self.assertEqual(r['compatibility_residual'],1)
    def test_robin_robin(self):
        r=field([1],[1],[0],N(2,4),N(3,6));self.assertEqual(r['nodal_values'],[2,2])
    def test_refinement(self):
        a=field([1],[2],[3],D(0),D(1));b=field(['1/2','1/2'],[2,2],[3,3],D(0),D(1));self.assertEqual(a['exact_functional'],b['exact_functional']);self.assertEqual(a['p1_energy_gap'],4*b['p1_energy_gap'])
    def test_random_conservation(self):
        rng=random.Random(319)
        for _ in range(80):
            n=rng.randrange(1,7);ls=[rng.randint(1,4) for _ in range(n)];ks=[rng.randint(1,5) for _ in range(n)];fs=[rng.randint(-3,3) for _ in range(n)]
            r=field(ls,ks,fs,N(rng.randint(0,3),rng.randint(-5,5)),N(rng.randint(1,4),rng.randint(-4,4)))
            self.assertEqual(r['flux_balance_residual'],0);self.assertEqual(r['nodal_values'],r['p1_nodal_values']);self.assertEqual(r['p1_functional']-r['exact_functional'],sum(F(g*g*l**3,24*k) for g,l,k in zip(fs,ls,ks)))
    def test_bare_interface(self):
        r=stack(1,4,[]);self.assertEqual(r['reflected_power_fraction'],F(9,25));self.assertEqual(r['transmitted_power_fraction'],F(16,25))
    def test_quarter_match(self):
        r=stack(1,4,[(2,1)]);self.assertEqual(r['pressure_transmission_re_im'],[0,-2] if isinstance(r['pressure_transmission_re_im'],list) else (0,-2));self.assertEqual(r['transmitted_power_fraction'],1)
    def test_half_wave(self):
        r=stack(1,4,[(7,2)]);self.assertEqual(r['reflected_power_fraction'],F(9,25));self.assertEqual(r['pressure_transmission_re_im'],(F(-8,5),0))
    def test_order(self):
        a=stack(1,4,[(2,1),(4,1)]);b=stack(1,4,[(4,1),(2,1)]);self.assertEqual(a['input_impedance'],1);self.assertEqual(b['input_impedance'],16);self.assertNotEqual(a['reflected_power_fraction'],b['reflected_power_fraction'])
    def test_random_power(self):
        rng=random.Random(28)
        for _ in range(100):
            r=stack(rng.randint(1,6),rng.randint(1,6),[(rng.randint(1,7),rng.randrange(16)) for _ in range(rng.randrange(8))]);self.assertEqual(r['power_balance_residual'],0);self.assertGreaterEqual(r['transmitted_power_fraction'],0)
    def test_invalid(self):
        for fn in [lambda:field([0],[1],[1],D(0),D(0)),lambda:field([1],[0],[0],D(0),D(0)),lambda:field([1],[1],[0],N(-1,0),D(0)),lambda:stack(0,1,[]),lambda:stack(1,1,[(2,0.5)]),lambda:rat(0.5),lambda:rat('1e-9'),lambda:rat(True),lambda:obj([('x',1),('x',2)])]:
            with self.assertRaises(ValueError):fn()
    def test_reject_string_cell_array(self):
        with self.assertRaises(ValueError):field('11',[1,1],[0,0],D(0),D(0))
    def test_cli(self):
        p=subprocess.run([sys.executable,'-B',str(P/'scripts'/'fields.py'),str(P/'examples'/'field.json')],capture_output=True,text=True);self.assertEqual(p.returncode,0);self.assertEqual(json.loads(p.stdout)['status'],'EXACT_FIELD_CERTIFICATE')
if __name__=='__main__':unittest.main()
