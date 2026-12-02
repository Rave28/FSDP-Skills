import unittest,sys,json,random
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from hysteresis import solve

def example(n='hysteresis-cycle'):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
def ref_segment(k,Y,p,a,b):
    # Integrate the independently specified monotone stress curve, splitting at first yield.
    s0=k*(a-p);trial=s0+k*(b-a)
    s1=min(Y,max(-Y,trial));yield_strain=p+(Y if b>=a else -Y)/k
    if min(a,b)<yield_strain<max(a,b):
        sY=k*(yield_strain-p);work=(s0+sY)*(yield_strain-a)/2+sY*(b-yield_strain)
    else:work=(s0+s1)*(b-a)/2
    return b-s1/k,s1,work
class TestHysteresis(unittest.TestCase):
    def test_cycle(self):
        o=solve(example());self.assertEqual([r['stress'] for r in o['records']],[0,1,-1,1,-1]);self.assertEqual(o['total_dissipation'],F(1,2));self.assertEqual(o['total_work'],F(3,4))
    def test_elastic(self):
        o=solve(example('elastic-reversal'));self.assertEqual(o['total_dissipation'],0);self.assertEqual(o['total_work'],0)
    def test_yield_tangents(self):
        o=solve(example());self.assertEqual((o['records'][1]['tangent_increasing'],o['records'][1]['tangent_decreasing']),(0,2));self.assertEqual((o['records'][2]['tangent_increasing'],o['records'][2]['tangent_decreasing']),(2,0))
    def test_nontrivial_fixed_interval(self):
        o=solve(example('elastic-reversal'));self.assertEqual(o['closed_strain_cycle']['fixed_plastic_intervals'],[[F(-1,4),F(1,2)]])
    def test_no_cycle(self):
        d=example();d['strain_path']=[0,1];self.assertIsNone(solve(d)['closed_strain_cycle'])
    def test_parallel_balance(self):
        o=solve(example('hysteresis-parallel'));self.assertEqual(o['total_work'],o['stored_energy_change']+o['total_dissipation']);self.assertEqual(o['records'][1]['stress'],4)
    def test_piecewise_integration(self):
        rng=random.Random(1305)
        for _ in range(80):
            els=[{'k':rng.randrange(1,5),'yield':rng.randrange(1,5),'plastic0':0} for _ in range(rng.randrange(1,4))];e=[F(0)]+[F(rng.randrange(-8,9),4) for _ in range(6)]+[F(0)];k0=rng.randrange(3)
            d={'elastic_k':k0,'elements':els,'strain_path':list(map(str,e))};o=solve(d);ps=[F(0)]*len(els)
            for a,b,rec in zip(e,e[1:],o['records'][1:]):
                w=k0*(b*b-a*a)/2;st=k0*b
                for j,z in enumerate(els):
                    p,s,dw=ref_segment(F(z['k']),F(z['yield']),ps[j],a,b);ps[j]=p;w+=dw;st+=s
                self.assertEqual(rec['work'],w);self.assertEqual(rec['stress'],st);self.assertEqual(rec['plastic'],ps);self.assertGreaterEqual(rec['dissipation'],0)
            dd={**d,'elements':[{**z,'plastic0':str(p)} for z,p in zip(els,ps)]};self.assertEqual(solve(dd)['records'][-1]['plastic'],ps)
    def test_cycle_projection_every_start(self):
        d=example('elastic-reversal')
        for p in [F(i,16) for i in range(-8,9)]:
            d['elements'][0]['plastic0']=str(p);o=solve(d);self.assertEqual(o['records'][-1]['plastic'][0],max(F(-1,4),min(F(1,2),p)))
    def test_validation(self):
        for c in ['negative','zero_yield','initial','float','empty','extra']:
            d=example()
            if c=='negative':d['elastic_k']=-1
            if c=='zero_yield':d['elements'][0]['yield']=0
            if c=='initial':d['elements'][0]['plastic0']=3
            if c=='float':d['strain_path']=[0,.5]
            if c=='empty':d['elements']=[]
            if c=='extra':d['foo']=0
            with self.assertRaises(ValueError,msg=c):solve(d)
if __name__=='__main__':unittest.main()
