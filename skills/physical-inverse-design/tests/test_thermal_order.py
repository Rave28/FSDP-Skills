import itertools
import json
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from thermal_order import solve, parse, split_order, fixed_orders, moment, inventory


def layer(id, h, k=1, c=1):
    return {'id':str(id),'thickness':h,'conductivity':k,'volumetric_heat_capacity':c}


def fixture():
    return json.loads((ROOT / 'examples' / 'thermal_order_inventory.json').read_text())


def simpson(parts):
    """Independent exact evaluation of each quadratic kernel integral."""
    R=sum((h/k for _,h,k,c in parts),F(0))
    def g(x):return x*(R-x)/R
    r=F(0); z=F(0)
    for _,h,k,c in parts:
        length=h/k; end=r+length
        z+=k*c*length*(g(r)+4*g((r+end)/2)+g(end))/6
        r=end
    return z


def mm(a,b):
    return [[sum((a[i][k]*b[k][j] for k in range(2)),F(0)) for j in range(2)] for i in range(2)]


def add(a,b):return [[a[i][j]+b[i][j] for j in range(2)] for i in range(2)]


def derivative(parts):
    """First Taylor derivative of the full transfer matrix product at s=0."""
    m=[[F(1),F(0)],[F(0),F(1)]];dm=[[F(0),F(0)],[F(0),F(0)]]
    for _,h,k,c in parts:
        l=h/k;w=k*c
        base=[[F(1),l],[F(0),F(1)]]
        dbase=[[w*l*l/2,w*l**3/6],[w*l,w*l*l/2]]
        dm=add(mm(dbase,m),mm(base,dm));m=mm(base,m)
    return dm[0][1]/m[0][1]


class ThermalOrderTests(unittest.TestCase):
    def test_one_layer(self):
        d=solve({'layers':[layer('a',3,2,5)]})
        for scope in ('indivisible','splittable'):
            for kind in ('minimum','maximum'):
                self.assertEqual(F(d[scope][kind]['delay']),F(15,4))
        self.assertEqual(d['computation'],{'subset_states':2,'transitions':1})

    def test_equal_w(self):
        d=solve({'layers':[layer('a',1,2,3),layer('b',2,3,2),layer('c',1,6,1)]})
        a=F(d['inventory']['thermal_resistance'])
        self.assertEqual({F(d[s][k]['delay']) for s in ('indivisible','splittable') for k in ('minimum','maximum')},{a*a})

    def test_two_material_closed_form(self):
        for f in (F(1,7),F(1,2),F(4,5)):
            d=solve({'layers':[layer('H',str(f),1,9),layer('L',str(1-f),1,1)]})
            self.assertEqual(F(d['splittable']['minimum']['delay']),F(1,6)+8*f*f*(3-f)/12)
            self.assertEqual(F(d['splittable']['maximum']['delay']),F(1,6)+8*f*(3-f*f)/12)
            self.assertEqual(d['indivisible']['minimum']['delay'],d['indivisible']['maximum']['delay'])

    def test_fresh_design_threshold(self):
        d=solve(fixture())
        self.assertEqual(d['inventory'],{'thermal_resistance':'1','areal_heat_capacity':'53/10','physical_thickness':'19/10'})
        self.assertEqual(F(d['input_order']['delay']),F(1469,1500))
        self.assertEqual(F(d['indivisible']['minimum']['delay']),F(451,750))
        self.assertEqual(F(d['indivisible']['maximum']['delay']),F(1649,1500))
        self.assertEqual(F(d['splittable']['minimum']['delay']),F(271,480))
        self.assertEqual(F(d['splittable']['maximum']['delay']),F(107,96))
        self.assertLess(F(d['indivisible']['maximum']['delay']),F(11,10))
        self.assertGreaterEqual(F(d['splittable']['maximum']['delay']),F(11,10))
        self.assertFalse(d['full_response_order_established'])
        self.assertFalse(d['physical_realization_verified'])

    def test_exhaustive_permutation_oracle(self):
        rng=random.Random(30119);count=0;cases=0
        for n in range(1,8):
            for _ in range(2):
                parts=parse({'layers':[layer(i,str(F(rng.randint(1,7),rng.randint(1,5))),str(F(rng.randint(1,7),rng.randint(1,5))),str(F(rng.randint(1,9),rng.randint(1,5)))) for i in range(n)]})
                a,b,c=fixed_orders(parts);extrema=[simpson(x) for x in itertools.permutations(parts)];count+=len(extrema);cases+=1
                self.assertEqual(simpson(a),min(extrema));self.assertEqual(simpson(b),max(extrema))
                self.assertEqual(c['transitions'],n*2**(n-1))
        self.assertEqual((cases,count),(14,11826))

    def test_independent_transfer_derivative(self):
        rng=random.Random(30120);count=0
        for _ in range(40):
            n=rng.randrange(1,10)
            parts=parse({'layers':[layer(i,str(F(rng.randint(1,7),rng.randint(1,5))),str(F(rng.randint(1,7),rng.randint(1,5))),str(F(rng.randint(1,9),rng.randint(1,5)))) for i in range(n)]})
            a,b,_=fixed_orders(parts)
            for p in (parts,a,b,split_order(parts,False),split_order(parts,True)):
                self.assertEqual(moment(p),derivative(p));count+=1
        self.assertEqual(count,200)

    def test_split_preserves_each_layer(self):
        parts=parse(fixture());byid={i:h for i,h,k,c in parts}
        for flag in (False,True):
            p=split_order(parts,flag)
            h={i:sum((a[1] for a in p if a[0]==i),F(0)) for i in byid}
            self.assertEqual(h,byid);self.assertEqual(inventory(p),inventory(parts))
            self.assertEqual(p,p[::-1])

    def test_refinement_and_reversal(self):
        parts=parse(fixture())
        a,b,_=fixed_orders(parts);self.assertEqual(moment(a),moment(a[::-1]));self.assertEqual(moment(b),moment(b[::-1]))
        p=split_order(parts,True)
        refined=[layer(f'{i}:{j}',str(h),str(k),str(c)) for j,(i,h,k,c) in enumerate(p)]
        d=solve({'layers':refined});self.assertEqual(F(d['indivisible']['maximum']['delay']),moment(p))
        self.assertEqual(d['splitting_gaps']['maximum_split_minus_fixed'],'0')

    def test_14_layer_limit(self):
        d=solve({'layers':[layer(i,1,1,(i%4)+1) for i in range(14)]})
        self.assertEqual(d['computation'],{'subset_states':16384,'transitions':114688})
        self.assertEqual(sorted(d['indivisible']['maximum']['order']),sorted(map(str,range(14))))

    def test_invalid_models(self):
        for x in (0,-1,'0','1/0','1e-2',0.5,True,' 2','1/10000000001','10000000000000000'):
            with self.subTest(x=x),self.assertRaises(ValueError):solve({'layers':[layer('a',x)]})
        for d in ({'layers':[]},{'layers':[layer(i,1) for i in range(15)]},{'layers':[layer('a',1),layer('a',2)]},{'layers':[layer('a',1)],'boundary':'unsupported'},{'layers':[{'id':'a'}]}):
            with self.subTest(d=d),self.assertRaises(ValueError):solve(d)

    def test_cli_adverse_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'case.json'
            for raw in ('{"layers":[],"layers":[]}','{"layers":NaN}','{"layers":Infinity}','['):
                p.write_text(raw);r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/'thermal_order.py'),str(p)],capture_output=True)
                self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stderr)['status'],'INVALID_INPUT')

if __name__=='__main__':unittest.main()
