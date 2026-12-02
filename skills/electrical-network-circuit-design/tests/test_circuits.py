import sys,json,unittest,random
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from circuits import run

def ex(n):return json.loads((ROOT/'examples'/n).read_text())
class Circuit(unittest.TestCase):
    def test_matching(self):
        p=run(ex('ac-match.json'))['port'];self.assertEqual(p['thevenin_impedance'],['4','3']);self.assertEqual(p['max_average_load_power'],'9');self.assertEqual(p['specified_load']['average_power'],'8');self.assertEqual(p['series_load_at_frequency'][1],{'type':'C','value':'1/3'})
    def test_divider(self):
        o=run(ex('dc-divider.json'));self.assertEqual(o['voltage']['p'],['8','0']);self.assertEqual(o['port']['thevenin_impedance'],['4/3','0']);self.assertEqual(o['complex_power_absorbed'],['24','0'])
    def test_current_source(self):
        o=run(ex('current-source.json'));self.assertEqual(o['voltage']['p'],['6','0']);self.assertEqual(o['complex_power_supplied'],['18','0'])
    def test_zero_impedance_port(self):
        d=ex('dc-divider.json');d['port']=['s','g'];self.assertEqual(run(d)['port']['matching_status'],'NO_POSITIVE_RESISTANCE_MAXIMUM_CERTIFICATE')
    def test_capacitive_match(self):
        d=ex('ac-match.json');d['branches'][1]={'id':'C','a':'m','b':'p','type':'C','value':'1/3'};p=run(d)['port'];self.assertEqual(p['conjugate_load'],['4','3']);self.assertEqual(p['series_load_at_frequency'][1],{'type':'L','value':'3'})
    def test_dc_cap_open(self):
        d=ex('current-source.json');d['branches'].append({'id':'C','a':'p','b':'g','type':'C','value':7});self.assertEqual(run(d)['voltage']['p'],['6','0'])
    def test_floating(self):
        d=ex('current-source.json');d['branches']=[]
        with self.assertRaises(ValueError):run(d)
    def test_resonance_singular(self):
        d=ex('current-source.json');d['omega']=1;d['branches']=[{'id':k,'type':k,'a':'p','b':'g','value':1} for k in ['C','L']]
        with self.assertRaises(ValueError):run(d)
    def test_negative_resistance(self):
        d=ex('current-source.json');d['branches'][0]['value']=-2
        with self.assertRaises(ValueError):run(d)
    def test_dc_inductor(self):
        d=ex('current-source.json');d['branches'][0]['type']='L'
        with self.assertRaises(ValueError):run(d)
    def test_duplicate(self):
        d=ex('current-source.json');d['branches']*=2
        with self.assertRaises(ValueError):run(d)
    def test_generated_dividers(self):
        r=random.Random(17)
        for _ in range(30):
            d=ex('dc-divider.json');v,a,b=[r.randint(1,15) for i in range(3)];d['fixed']['s']=v;d['branches'][0]['value']=a;d['branches'][1]['value']=b
            o=run(d);self.assertEqual(F(o['voltage']['p'][0]),F(v*b,a+b));self.assertEqual(F(o['port']['thevenin_impedance'][0]),F(a*b,a+b));self.assertEqual(F(o['complex_power_absorbed'][0]),F(v*v,a+b))

    def test_complex_dc_rejected(self):
        d=ex('dc-divider.json');d['fixed']['s']=[12,1]
        with self.assertRaises(ValueError):run(d)
