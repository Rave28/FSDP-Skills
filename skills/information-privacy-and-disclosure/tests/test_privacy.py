import sys,unittest,random,json,itertools
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import privacy as p

def example(name):return json.loads((Path(__file__).resolve().parents[1]/'examples'/name).read_text())
class Tests(unittest.TestCase):
    def test_transcript(self):
        r=p.solve(example('correlated-transcript.json'));self.assertEqual(r['first_marginal']['minimum_delta'],0);self.assertEqual(r['second_marginal']['minimum_delta'],0);self.assertEqual(r['minimum_delta'],1)
    def test_randomized(self):
        r=p.solve(example('randomized-response.json'));self.assertEqual(r['accuracy'],F(3,4));self.assertEqual(r['privacy']['minimum_delta'],0)
    def test_approximate(self):
        r=p.solve(example('approximate-response.json'));self.assertEqual(r['accuracy'],F(7,10));self.assertLessEqual(r['privacy']['minimum_delta'],F(1,10))
    def test_prior_skew(self):self.assertEqual(p.solve(dict(mode='binary_design',factor=3,delta=0,prior_one='9/10'))['accuracy'],F(9,10))
    def test_bad_normalization(self):
        with self.assertRaises(ValueError):p.solve(dict(mode='audit',factor=1,channel=[[1,1],[0,1]],neighbors=[[0,1]]))
    def test_no_adjacency(self):
        with self.assertRaises(ValueError):p.solve(dict(mode='audit',factor=1,channel=[[0,1],[1,0]],neighbors=[]))
    def test_full_event_enumeration(self):
        rng=random.Random(1404)
        for _ in range(80):
            a=[rng.randint(0,5) for i in range(5)];b=[rng.randint(0,5) for i in range(5)];a[0]+=1;b[0]+=1;A=[F(x,sum(a)) for x in a];B=[F(x,sum(b)) for x in b];K=F(rng.randint(1,4));r=p.audit([A,B],[(0,1)],K);ref=max(sum(x[i]-K*y[i] for i in range(5) if mask>>i&1) for x,y in ((A,B),(B,A)) for mask in range(32));self.assertEqual(r['minimum_delta'],ref)
    def test_equal_prior_formula(self):
        for K in range(1,6):
            for delta in [F(0),F(1,5),F(1)]:
                r=p.solve(dict(mode='binary_design',factor=K,delta=str(delta),prior_one='1/2'));self.assertEqual(r['accuracy'],(K+delta)/(K+1));self.assertLessEqual(r['privacy']['minimum_delta'],delta)
    def test_independent_composition(self):
        m=example('correlated-transcript.json');m['factor']=9;A=[['3/4','1/4'],['1/4','3/4']];m['first']=A;m['second_by_first']=[A,A];self.assertEqual(p.solve(m)['minimum_delta'],0);m['factor']=3;self.assertGreater(p.solve(m)['minimum_delta'],0)
    def test_pure_zero_support(self):self.assertEqual(p.solve(dict(mode='audit',factor=100,channel=[[1,0],[0,1]],neighbors=[[0,1]]))['minimum_delta'],1)
if __name__=='__main__':unittest.main()
