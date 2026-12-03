import copy, json, random, sys, unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from finite_recourse import solve

def ex(name):return json.loads((ROOT/'examples'/name).read_text())
class Recourse(unittest.TestCase):
    def test_example(self):
        a=solve(ex('recourse.json'));self.assertEqual([a[k]['value'] for k in ['blind','adaptive','perfect_second_stage']],[3,6,8]);self.assertEqual(a['adaptive']['design'],'instrumented')
    def test_infeasible(self):
        a=solve(ex('recourse-infeasible.json'));self.assertIsNone(a['adaptive']);self.assertEqual(a['perfect_second_stage']['value'],5);self.assertEqual(len(a['designs']['D']['adaptive']['blocked_cells']),1)
    def test_negative_and_tie(self):
        d={'worlds':['a'],'designs':{'d':{'a':{'observation':'x','payoffs':{'u':-2,'v':-3}}}}};self.assertEqual(solve(d)['adaptive']['value'],-2)
    def test_empty_menu(self):
        d=ex('recourse-infeasible.json');d['designs']['D']['a']['payoffs']={};self.assertIsNone(solve(d)['perfect_second_stage'])
    def test_bruteforce(self):
        rng=random.Random(1501)
        for _ in range(100):
            w=['0','1','2'];designs={f'd{i}':{s:{'observation':str(rng.randrange(2)),'payoffs':{a:rng.randrange(-5,9) for a in 'abc' if rng.randrange(4)}} for s in w} for i in range(2)}
            d={'worlds':w,'designs':designs};r=solve(d)
            for mode in ('adaptive','blind','perfect_second_stage'):
                vals=[]
                for name,rows in designs.items():
                    o={s:rows[s]['observation'] if mode=='adaptive' else s if mode=='perfect_second_stage' else 'all' for s in w};obs=sorted(set(o.values()))
                    for choices in product('abc',repeat=len(obs)):
                        p=dict(zip(obs,choices));v=[rows[s]['payoffs'].get(p[o[s]]) for s in w]
                        if None not in v:vals.append(min(v))
                got=None if r[mode] is None else r[mode]['value'];self.assertEqual(got,max(vals) if vals else None)
    def test_invalid(self):
        d=ex('recourse.json');d['worlds'].append('wet');self.assertRaises(ValueError,solve,d)
        d=ex('recourse.json');d['designs']['cheap']['dry']['payoffs']['A']=True;self.assertRaises(ValueError,solve,d)
        d=ex('recourse.json');del d['designs']['cheap']['dry'];self.assertRaises(ValueError,solve,d)
