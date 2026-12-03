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
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from stock_envelope import solve, InputError


def case(initial=0, stock=(0,6), terminal=(0,1), peak=4, periods=None):
    return dict(mode='corridor',initial=initial,stock=list(stock),terminal=list(terminal),peak=peak,periods=periods if periods is not None else [dict(duration=2,up=2,down=1),dict(duration=3,up=1,down='1/2'),dict(duration=2,up=0,down=1)])


def cost_piece(a,b,t,q,w=1):
    # Integral of expanded polynomial, independent of endpoint formula.
    e=a-q; m=(b-a)/t
    return w*(e*e*t+e*m*t*t+m*m*t**3/3)


def flow(b,c,u,t,lam):
    a=1+lam-u
    if a==0: return b+u*t,c+(1-u)*(b*t+u*t*t/2)
    eq=u/a; decay=math.exp(-a*t)
    return eq+(b-eq)*decay,c+(1-u)*(eq*t+(b-eq)*(-math.expm1(-a*t))/a)


class CorridorTests(unittest.TestCase):
    def test_fresh_buffer(self):
        r=solve(case());self.assertEqual(r['minimum_loss'],20)
        self.assertEqual(r['final_stock'],1)
        self.assertEqual([(s['start_time'],s['end_time'],s['rate']) for s in r['segments']],[(0,2,2),(2,3,0),(3,5,F(-1,2)),(5,7,-1)])
        self.assertTrue(r['unique_stock_path_certified'])

    def test_lower_envelope_and_high_terminal(self):
        r=solve(case(initial=5,terminal=(4,5),peak=3,periods=[dict(duration=2,up=1,down=1),dict(duration=2,up=1,down=2),dict(duration=2,up='1/2',down=1)]))
        self.assertEqual(r['minimum_loss'],F(10,3));self.assertEqual(r['final_stock'],4)
        self.assertEqual([s['rate'] for s in r['segments']],[-1,0,F(1,2)])

    def test_infeasible_and_touching_terminal(self):
        p=[dict(duration=2,up=1,down=0)]
        self.assertEqual(solve(case(terminal=(3,4),periods=p))['status'],'INFEASIBLE_DECLARED_ENDPOINT')
        r=solve(case(terminal=(2,2),periods=p));self.assertEqual(r['final_stock'],2)
        self.assertEqual(r['segments'][0]['rate'],1)

    def test_zero_rates_and_degenerate_stock(self):
        r=solve(case(initial=2,stock=(2,2),terminal=(2,2),peak=5,periods=[dict(duration=3,up=0,down=0)]))
        self.assertEqual(r['minimum_loss'],27);self.assertEqual(r['segments'][0]['rate'],0)

    def test_zero_weight_not_certified_unique(self):
        r=solve(case(periods=[dict(duration=1,up=1,down=1,weight=0)]))
        self.assertEqual(r['minimum_loss'],0);self.assertFalse(r['unique_stock_path_certified'])

    def test_peak_outside_stock_and_unrestricted_terminal(self):
        r=solve(case(stock=(0,2),terminal=(0,2),peak=5,periods=[dict(duration=3,up=1,down=1)]))
        self.assertEqual(r['final_stock'],2);self.assertEqual(r['minimum_loss'],F(125,3))

    def test_fractional_switch_time(self):
        r=solve(case(stock=(0,3),terminal=(0,0),peak=3,periods=[dict(duration=1,up=2,down=1)]))
        self.assertEqual(r['segments'][0]['end_time'],F(1,3));self.assertEqual(r['segments'][0]['end_stock'],F(2,3))

    def test_exhaustive_admissible_piecewise_constant_competitors(self):
        count=0; cases=0
        for initial in (0,1,2):
            for peak in (0,1,2,3):
                for z in (0,1,2):
                    periods=[dict(duration=1,up=1,down=1) for _ in range(4)]
                    r=solve(case(initial,(0,3),(z,z),peak,periods));cases+=1
                    for seq in itertools.product((-1,0,1),repeat=4):
                        b=F(initial);loss=F(0);valid=True
                        for v in seq:
                            c=b+v
                            if not 0<=c<=3: valid=False;break
                            loss+=cost_piece(b,c,F(1),F(peak));b=c
                        if valid and b==z:
                            count+=1;self.assertLessEqual(r['minimum_loss'],loss)
        self.assertEqual(cases,36);self.assertEqual(count, 476)

    def test_random_feasible_corridors_and_independent_integral(self):
        rng=random.Random(20261129)
        for _ in range(200):
            initial=rng.randrange(7);q=F(rng.randrange(-4,17),2);x=F(initial);p=[];comp=F(0)
            for k in range(4):
                dt=F(rng.randrange(1,4),2);up=F(rng.randrange(5),2);down=F(rng.randrange(5),2);w=F(rng.randrange(1,4),2)
                l=max(-down,(0-x)/dt);h=min(up,(6-x)/dt);v=(l+h)/2;y=x+v*dt
                comp+=cost_piece(x,y,dt,q,w);x=y;p.append(dict(duration=dt,up=up,down=down,weight=w))
            r=solve(case(initial,(0,6),(x,x),q,p));self.assertEqual(r['status'],'EXACT_DECLARED_OPTIMUM')
            self.assertLessEqual(r['minimum_loss'],comp)
            self.assertEqual(sum(cost_piece(s['start_stock'],s['end_stock'],s['end_time']-s['start_time'],q,p[s['period']]['weight']) for s in r['segments']),r['minimum_loss'])
            self.assertEqual(r['final_stock'],x)
            for s in r['segments']:
                row=p[s['period']]; self.assertLessEqual(-row['down'],s['rate']);self.assertLessEqual(s['rate'],row['up'])

    def test_bad_inputs(self):
        for d in [case(initial=True),case(initial=0.5),case(terminal=(2,1)),case(initial=7),case(periods=[]),case(periods=[dict(duration=1,up=-1,down=1)]),case(periods=[dict(duration=0,up=1,down=1)]),case(periods=[dict(duration=1,up=1,down=1,weight=-1)]),dict(mode='unknown')]:
            with self.assertRaises(InputError):solve(d)

    def test_cli_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json';p.write_text('{"mode":"corridor","mode":"catalytic"}')
            r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/stock_envelope.py'),str(p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)['status'],'INVALID_OR_NUMERIC_FAILURE')


class CatalyticTests(unittest.TestCase):
    def test_source_anchor(self):
        r=solve({'mode':'catalytic','lambda':1,'horizon':3})
        self.assertAlmostEqual(r['value'],0.4686718959458825,places=13)
        self.assertAlmostEqual(r['critical_time'],0.975486790249342,places=13)
        self.assertEqual(len(r['phases']),3)

    def test_direct_flow_and_finite_competitors(self):
        rng=random.Random(5026)
        for lam in (0,F(1,100),F(1,10),F(1,2),1,2,5,20):
            for T in (F(1,20),F(1,4),F(3,4),1,2,3,6,10):
                r=solve({'mode':'catalytic','lambda':lam,'horizon':T})
                b=c=0.
                self.assertAlmostEqual(sum(s['duration'] for s in r['phases']),float(T),places=12)
                for s in r['phases']:
                    self.assertGreaterEqual(s['duration'],0);self.assertTrue(0<=s['allocation']<=1)
                    b,c=flow(b,c,s['allocation'],s['duration'],float(lam))
                self.assertAlmostEqual(b,r['terminal_stock'],places=11);self.assertAlmostEqual(c,r['value'],places=11)
                # New five-stage schedules; not a replay of the closed source experiment.
                for _ in range(12):
                    b=c=0.
                    for k in range(5):b,c=flow(b,c,rng.random(),float(T)/5,float(lam))
                    self.assertLessEqual(c,r['value']+1e-10)

    def test_lossless_zero_and_numeric_boundaries(self):
        self.assertEqual(solve({'mode':'catalytic','lambda':1,'horizon':0})['value'],0)
        r=solve({'mode':'catalytic','lambda':0,'horizon':3});self.assertIsNone(r['critical_time']);self.assertEqual(len(r['phases']),2)
        for lam,T in [(F(1,10**8),F(1,10**6)),(10000,10000),(0,10000)]:
            r=solve({'mode':'catalytic','lambda':lam,'horizon':T});self.assertTrue(math.isfinite(r['value']))
        with self.assertRaises(InputError):solve({'mode':'catalytic','lambda':-1,'horizon':3})
        with self.assertRaises(InputError):solve({'mode':'catalytic','lambda':F(1,10**9),'horizon':3})

if __name__=='__main__':unittest.main()
