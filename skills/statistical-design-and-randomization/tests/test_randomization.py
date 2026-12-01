import sys,json,unittest,random,itertools
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from randomization import run,build,pvalue

def ex(n):return json.loads((ROOT/'examples'/n).read_text())
def brute(d,t):
    z=d['treated'];y=[F(v)-t*u for v,u in zip(d['outcomes'],z)];B=d['blocks'];n=len(z)
    def stat(a):
        return sum(F(len(b),n)*(sum(y[i] for i in b if i in a)/sum(i in a for i in b)-sum(y[i] for i in b if i not in a)/sum(i not in a for i in b)) for b in B)
    obs=abs(stat({i for i,v in enumerate(z) if v}));valid=[set(itertools.chain.from_iterable(c)) for c in itertools.product(*(list(itertools.combinations(b,sum(z[i] for i in b))) for b in B))]
    return F(sum(abs(stat(a))>=obs for a in valid),len(valid))
def contains(cells,t):return any((c['lo'] is None or t>c['lo'] or t==c['lo'] and c['lo_closed']) and (c['hi'] is None or t<c['hi'] or t==c['hi'] and c['hi_closed']) for c in cells)
class Randomization(unittest.TestCase):
    def test_blocked(self):self.assertEqual(run(ex('blocked.json'))['p_value'],F(1,18))
    def test_invert(self):self.assertEqual(run(ex('invert.json'))['accepted_effect_set'],[{'lo':F(3),'hi':F(5),'lo_closed':True,'hi_closed':True}])
    def test_low_resolution(self):self.assertEqual(run(ex('low-resolution.json'))['accepted_effect_set'][0]['lo'],None)
    def test_equal_outcomes_ties(self):
        d=ex('blocked.json');d['outcomes']=[3]*8;self.assertEqual(run(d)['p_value'],1)
    def test_incorrect_blocks(self):
        d=ex('blocked.json');d['blocks']=[[0,1,2,3],[3,4,5,6,7]]
        with self.assertRaises(ValueError):run(d)
    def test_no_control(self):
        d=ex('blocked.json');d['treated']=[1]*8
        with self.assertRaises(ValueError):run(d)
    def test_alpha(self):
        d=ex('invert.json');d['alpha']=0
        with self.assertRaises(ValueError):run(d)
    def test_limit(self):
        d={'mode':'invert','outcomes':[0]*14,'treated':[1]*7+[0]*7,'blocks':[list(range(14))]}
        with self.assertRaises(ValueError):run(d)
    def test_generated_against_brute(self):
        r=random.Random(19)
        for _ in range(36):
            d=ex('blocked.json');d['outcomes']=[r.randint(-8,8) for i in range(8)];t=F(r.randint(-5,5),3);d['effect']=str(t)
            self.assertEqual(run(d)['p_value'],brute(d,t))
    def test_inversion_membership(self):
        r=random.Random(25)
        for _ in range(8):
            d=ex('invert.json');d['outcomes']=[r.randint(-6,6) for i in range(8)];cells=run(d)['accepted_effect_set'];obs,coeff=build(d)
            cuts={(a-k*obs)/(b-k) for a,b in coeff for k in [-1,1] if b!=k}
            for t in cuts|{F(i,2) for i in range(-10,11)}:self.assertEqual(contains(cells,t),brute(d,t)>F(1,10))
    def test_exact_coverage(self):
        base=[F(i*i%7) for i in range(8)];tau=F(2);bad=0
        for a,b in itertools.product(itertools.combinations(range(4),2),itertools.combinations(range(4,8),2)):
            z=[int(i in a or i in b) for i in range(8)];d=ex('blocked.json');d['treated']=z;d['outcomes']=[str(v+tau*t) for v,t in zip(base,z)];d['effect']=str(tau);bad+=run(d)['p_value']<=F(1,10)
        self.assertLessEqual(F(bad,36),F(1,10))
    def test_malformed_treatment(self):
        d=ex('blocked.json');d['treated'][0]=True
        with self.assertRaises(ValueError):run(d)
