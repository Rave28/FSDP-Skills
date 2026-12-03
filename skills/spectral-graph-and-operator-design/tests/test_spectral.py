import sys,unittest,random,itertools,json
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import spectral as s
import sympy as S

def example(name):return json.loads((Path(__file__).resolve().parents[1]/'examples'/name).read_text())
class Tests(unittest.TestCase):
    def test_cycle_design(self):
        r=s.solve(example('cycle-augmentation.json'));self.assertEqual(r['designs'][0]['selected'],[0]);self.assertEqual(r['designs'][0]['test']['exact_gap'],2)
    def test_disconnected(self):
        r=s.solve(example('disconnected.json'));self.assertEqual(r['status'],'NO_DESIGN_IN_MENU');self.assertLess(r['baseline']['test']['rayleigh'],1);self.assertEqual(s.test_gap(s.lap(3,[(0,1,F(1))]),F(0))['exact_gap'],0)
    def test_weighted_path(self):self.assertEqual(s.solve(example('weighted-path.json'))['baseline']['test']['exact_gap'],2)
    def test_zero_threshold(self):self.assertEqual(s.solve(dict(n=2,edges=[],threshold=0))['baseline']['test']['exact_gap'],0)
    def test_nonphysical(self):
        with self.assertRaises(ValueError):s.solve(dict(n=2,edges=[[0,1,-1]],threshold=0))
    def test_zero_diag(self):
        m=[[F(0),F(1)],[F(1),F(5)]];ok,v=s.psd(m);self.assertFalse(ok);self.assertLess(sum(v[i]*m[i][j]*v[j] for i in range(2) for j in range(2)),0)
    def test_random_psd_against_principal_minors(self):
        rng=random.Random(1401)
        for _ in range(80):
            n=rng.randint(1,4);m=[[F(0)]*n for i in range(n)]
            for i in range(n):
                for j in range(i,n):m[i][j]=m[j][i]=F(rng.randint(-4,5))
            A=S.Matrix(m);ref=all(A.extract(k,k).det()>=0 for z in range(1,n+1) for k in itertools.combinations(range(n),z));ok,v=s.psd(m);self.assertEqual(ok,ref)
            if not ok:self.assertLess(sum(v[i]*m[i][j]*v[j] for i in range(n) for j in range(n)),0)
    def test_monotone_augments(self):
        rng=random.Random(1402)
        for _ in range(40):
            n=4;edges=[(i,i+1,F(rng.randint(1,3))) for i in range(3)];g=F(rng.randint(0,5),2);a=s.test_gap(s.lap(n,edges),g);b=s.test_gap(s.lap(n,edges+[(0,3,F(1))]),g);self.assertFalse(a['at_least'] and not b['at_least'])
    def test_bracket_exact_eigen(self):
        L=s.lap(2,[(0,1,F(3))]);self.assertEqual(s.test_gap(L,F(6))['exact_gap'],6);lo,hi=s.bracket(L,8);self.assertLessEqual(lo,6);self.assertGreaterEqual(hi,6)
    def test_budget(self):
        m=example('cycle-augmentation.json');m['budget']=0;self.assertEqual(s.solve(m)['status'],'NO_DESIGN_IN_MENU')
if __name__=='__main__':unittest.main()
