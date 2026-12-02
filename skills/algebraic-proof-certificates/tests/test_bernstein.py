import unittest,sys,random,json
from pathlib import Path
from fractions import Fraction as F
from math import comb
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from bernstein_interval import solve,bernstein,value

def example(n='bernstein-square'):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
def verify_request(d,leaves):return {'mode':'verify','coefficients':d['coefficients'],'interval':d['interval'],'lower_bound':d['lower_bound'],'leaves':[[str(x),str(y)] for x,y in leaves]}
class TestBernstein(unittest.TestCase):
    def test_split(self):
        o=solve(example());self.assertEqual(o['leaves'],[[0,F(1,2)],[F(1,2),1]]);self.assertEqual(solve(verify_request(example(),o['leaves']))['status'],'CERTIFICATE_VALID')
    def test_negative_witness(self):
        o=solve(example('bernstein-negative'));self.assertEqual((o['status'],o['x'],o['p_minus_bound']),('NEGATIVE_WITNESS',F(1,2),F(-1,100)))
    def test_unresolved(self):self.assertEqual(solve(example('bernstein-unresolved'))['status'],'UNRESOLVED_AT_DEPTH_LIMIT')
    def test_gap(self):self.assertEqual(solve(verify_request(example(),[[0,F(1,4)],[F(1,2),1]]))['status'],'CERTIFICATE_REJECTED')
    def test_overlap(self):self.assertEqual(solve(verify_request(example(),[[0,F(1,2)],[F(1,4),1]]))['status'],'CERTIFICATE_REJECTED')
    def test_not_nonnegative_basis(self):self.assertEqual(solve(verify_request(example(),[[0,1]]))['status'],'CERTIFICATE_REJECTED')
    def test_constant(self):
        d=example();d['coefficients']=[1];d['lower_bound']=1;self.assertEqual(solve(d)['leaves'],[[0,1]])
    def test_reconstruct_basis(self):
        rng=random.Random(1306)
        for _ in range(100):
            n=rng.randrange(9);p=[F(rng.randrange(-9,10),rng.randrange(1,5)) for _ in range(n+1)];a=F(rng.randrange(-8,4),3);b=a+F(rng.randrange(1,9),5);c=bernstein(p,a,b)
            for t in [F(0),F(1,7),F(3,5),F(1)]:self.assertEqual(sum(c[i]*comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)),sum(p[i]*(a+(b-a)*t)**i for i in range(n+1)))
    def test_lower_shift(self):
        d={'mode':'construct','coefficients':[1,0,1],'interval':[-1,1],'lower_bound':1,'max_depth':2};o=solve(d);self.assertEqual(solve(verify_request(d,o['leaves']))['status'],'CERTIFICATE_VALID')
    def test_validation(self):
        for c in ['degree','empty','interval','float','bool','mode']:
            d=example()
            if c=='degree':d['coefficients']=[0]*18
            if c=='empty':d['coefficients']=[]
            if c=='interval':d['interval']=[1,0]
            if c=='float':d['coefficients']=[.5]
            if c=='bool':d['max_depth']=True
            if c=='mode':d['mode']='other'
            with self.assertRaises(ValueError,msg=c):solve(d)
if __name__=='__main__':unittest.main()
