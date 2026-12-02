"""Independent exact permutation oracle for the shared-order contract."""
import itertools
import json
import math
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from joint_thermal_order import solve


def layer(i, h, k, c):
    return dict(id=i, thickness=h, conductivity=k, volumetric_heat_capacity=c)


def example():
    return dict(scenarios=[dict(id=s, layers=[layer(i, '1/5', 1, 6 if i == high else 1)
                 for i in 'ABCDE'], delay_min='9/25', delay_max='29/75')
                 for s, high in [('warm', 'A'), ('cold', 'B')]])


def simpson_delay(scenario, order):
    """Integrate the physical quadratic kernel directly, not the DP cost formula."""
    by_id = {a['id']: a for a in scenario['layers']}
    parts = [(F(by_id[i]['thickness']), F(by_id[i]['conductivity']),
              F(by_id[i]['volumetric_heat_capacity'])) for i in order]
    R = sum((h/k for h,k,c in parts), F(0))
    x = total = F(0)
    for h,k,c in parts:
        length = h/k
        z = x + length
        g = lambda r: r*(R-r)/R
        total += k*c*length*(g(x)+4*g((x+z)/2)+g(z))/6
        x = z
    return total


def margin(scenario, value):
    terms=[]
    if 'delay_min' in scenario:terms.append(value-F(scenario['delay_min']))
    if 'delay_max' in scenario:terms.append(F(scenario['delay_max'])-value)
    return min(terms)


def brute(d):
    ids = sorted(a['id'] for a in d['scenarios'][0]['layers'])
    forbidden = {frozenset(p) for p in d.get('forbidden_neighbors', [])}
    records = []
    for p in itertools.permutations(ids):
        if 'first' in d and p[0] != d['first']: continue
        if 'last' in d and p[-1] != d['last']: continue
        if any(frozenset(x) in forbidden for x in zip(p,p[1:])): continue
        values = tuple(simpson_delay(s,p) for s in d['scenarios'])
        margins = tuple(margin(s,v) for s,v in zip(d['scenarios'],values))
        records.append((p,values,margins))
    return records


class JointThermalTests(unittest.TestCase):
    def compare(self, d):
        actual = solve(d)
        expected = brute(d)
        self.assertEqual(actual['admissible_orders'], len(expected))
        self.assertEqual(actual['distinct_delay_vectors'],len({a[1] for a in expected}))
        if not expected:
            self.assertEqual(actual['status'], 'NO_ADMISSIBLE_LAYER_ORDER')
            self.assertIsNone(actual['best'])
            return 0
        best = max(min(m) for _,_,m in expected)
        self.assertEqual(F(actual['best']['worst_margin']), best)
        self.assertEqual(actual['status'], 'FEASIBLE_COMMON_ORDER' if best>=0 else 'NO_COMMON_ORDER_IN_MODEL')
        self.assertEqual(actual['feasible_orders'],sum(min(m)>=0 for _,_,m in expected))
        self.assertIn(tuple(actual['best']['order']), [p for p,_,m in expected if min(m)==best])
        values = [simpson_delay(s,actual['best']['order']) for s in d['scenarios']]
        self.assertEqual(tuple(map(F,actual['best']['delays'].values())),tuple(values))
        for i,s in enumerate(d['scenarios']):
            a=actual['scenario_diagnostics'][i]
            self.assertEqual(a['id'],s['id'])
            self.assertEqual(F(a['delay_minimum']),min(v[i] for _,v,_ in expected))
            self.assertEqual(F(a['delay_maximum']),max(v[i] for _,v,_ in expected))
            self.assertEqual(F(a['best_margin']),max(m[i] for _,_,m in expected))
            self.assertEqual(a['feasible_orders'],sum(m[i]>=0 for _,_,m in expected))
            self.assertEqual(margin(s,simpson_delay(s,a['witness'])),F(a['best_margin']))
        return len(expected)

    def test_two_sided_common_interior_order(self):
        d=example(); r=solve(d)
        self.assertEqual(r['best']['worst_margin'],'1/75')
        self.assertEqual(r['best']['delays'],{'warm':'28/75','cold':'28/75'})
        self.assertEqual(r['feasible_orders'],12)
        self.assertEqual(r['admissible_orders'],120)
        self.compare(d)

    def test_individually_feasible_but_jointly_impossible(self):
        d=example()
        for s in d['scenarios']:
            s.pop('delay_max'); s['delay_min']='31/75'
        r=solve(d)
        self.assertEqual(r['status'],'NO_COMMON_ORDER_IN_MODEL')
        self.assertEqual(r['best']['worst_margin'],'-1/25')
        self.assertTrue(all(s['feasible_orders']==24 for s in r['scenario_diagnostics']))
        self.compare(d)

    def test_extrema_bracket_but_single_band_not_attainable(self):
        d=example();d['scenarios']=d['scenarios'][:1]
        d['scenarios'][0].update(delay_min='2/5',delay_max='2/5')
        r=solve(d)
        self.assertEqual(r['feasible_orders'],0)
        self.assertLess(F(r['scenario_diagnostics'][0]['delay_minimum']),F(2,5))
        self.assertGreater(F(r['scenario_diagnostics'][0]['delay_maximum']),F(2,5))
        self.compare(d)

    def test_faces_and_forbidden_neighbors(self):
        d=example();d.update(first='C',last='E',forbidden_neighbors=[['A','D']])
        self.compare(d)
        d['forbidden_neighbors']=[['C',i] for i in 'ABDE']
        self.compare(d)
        self.assertEqual(solve(d)['status'],'NO_ADMISSIBLE_LAYER_ORDER')

    def test_fixed_faces_same_layer(self):
        d=example();d.update(first='A',last='A');self.compare(d)
        s=dict(id='only',layers=[layer('A',3,2,5)],delay_min='15/4',delay_max='15/4')
        self.compare(dict(scenarios=[s],first='A',last='A'))

    def test_multiplicity_not_distinct_vectors(self):
        d=dict(scenarios=[dict(id='x',layers=[layer(str(i),1,1,1) for i in range(8)],delay_max=11)])
        r=solve(d)
        self.assertEqual(r['admissible_orders'],math.factorial(8))
        self.assertEqual(r['feasible_orders'],math.factorial(8))
        self.assertEqual(r['distinct_delay_vectors'],1)

    def test_generated_permutation_oracle(self):
        rng=random.Random(61202);cases=orders=0
        for n in range(1,7):
            ids=[str(i) for i in range(n)]
            for j in range(6):
                thickness={i:str(F(rng.randint(1,4),rng.randint(1,3))) for i in ids}
                sc=[]
                for k in range(1+j%3):
                    layers=[layer(i,thickness[i],str(F(rng.randint(1,5),rng.randint(1,3))),rng.randint(1,8)) for i in ids]
                    rng.shuffle(layers)
                    s=dict(id=str(k),layers=layers)
                    values=[simpson_delay(s,ids),simpson_delay(s,ids[1:]+ids[:1])]
                    lo,hi=sorted(values)
                    if (j+k)%3!=1:s['delay_min']=str(lo)
                    if (j+k)%3!=0:s['delay_max']=str(hi)
                    sc.append(s)
                d={'scenarios':sc}
                if j==1:d['first']=ids[-1]
                if j==2:d['last']=ids[0]
                if j==3 and n>1:d['forbidden_neighbors']=[ids[:2]]
                if j==4:d.update(first=ids[0],last=ids[0])
                orders+=self.compare(d);cases+=1
        self.assertEqual(cases,36)
        self.assertEqual(orders,2622)

    def test_invalid_models(self):
        changes=[lambda d:d.update(extra=True),lambda d:d.update(first='F'),lambda d:d.update(forbidden_neighbors=[['A','A']]),lambda d:d.update(forbidden_neighbors=[['A','B'],['B','A']]),lambda d:d['scenarios'][0].update(delay_min=0.1),lambda d:d['scenarios'][0].update(delay_min='1'),lambda d:d['scenarios'][1]['layers'][0].update(thickness='1/4'),lambda d:d['scenarios'][1]['layers'].pop(),lambda d:d['scenarios'][1].update(id='warm'),lambda d:d['scenarios'][0]['layers'][0].update(conductivity=0),lambda d:d['scenarios'][0].update(delay_min=True)]
        for change in changes:
            d=example();change(d)
            with self.assertRaises(ValueError):solve(d)
        d=example();d['scenarios'][0].pop('delay_min');d['scenarios'][0].pop('delay_max')
        with self.assertRaises(ValueError):solve(d)

    def test_cli_contract(self):
        script=ROOT/'scripts'/'joint_thermal_order.py'
        p=subprocess.run([sys.executable,'-B',str(script),str(ROOT/'examples'/'joint_thermal_order.json')],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['best']['worst_margin'],'1/75')
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'case.json'
            for raw in ('{"scenarios":[],"scenarios":[]}','{"scenarios":NaN}','{"scenarios":[]}'):
                file.write_text(raw);p=subprocess.run([sys.executable,'-B',str(script),str(file)],capture_output=True,text=True)
                self.assertEqual(p.returncode,2);self.assertEqual(json.loads(p.stderr)['status'],'INVALID_INPUT')


if __name__ == '__main__':unittest.main()
