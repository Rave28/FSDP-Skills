import sys,unittest,random,itertools
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from graph_release import solve
from privacy import solve as old

def check(d,r):
    p=r['probability_one'];K=F(d['factor']);delta=F(d['delta']);n=len(p);prior=list(map(F,d['prior']))
    for i,j in d['neighbors']:
        for a,b in [(i,j),(j,i)]:
            assert p[a]-K*p[b]<=delta and (1-p[a])-K*(1-p[b])<=delta
    assert all(0<=x<=1 for x in p)
    assert r['accuracy']==sum(w*(x if t else 1-x) for w,x,t in zip(prior,p,d['targets']))
    c=[w*(1 if t else -1) for w,t in zip(prior,d['targets'])];h=r['dual_certificate'];cs=h['constraints'];ys=h['multipliers']
    # A dual proof must use actual constraints from this declared model, not arbitrary rows.
    allowed=set()
    for i in range(n):
        e=tuple(F(j==i) for j in range(n));allowed.add((e,F(1)));allowed.add((tuple(-x for x in e),F(0)))
    for i,j in d['neighbors']:
        for a,b in [(i,j),(j,i)]:
            e=tuple(F(v==a)-K*(v==b) for v in range(n))
            allowed.add((e,delta));allowed.add((tuple(-x for x in e),delta+K-1))
    assert all((tuple(a),b) in allowed for a,b in cs)
    assert len(cs)==len(ys) and all(y>=0 for y in ys)
    assert [sum(y*a[i] for y,(a,b) in zip(ys,cs)) for i in range(n)]==c
    assert r['accuracy']==sum(w for w,t in zip(prior,d['targets']) if not t)+sum(y*b for y,(a,b) in zip(ys,cs))

class GraphRelease(unittest.TestCase):
    def test_binary_reference(self):
        for K in [1,2,3]:
            for delta in [0,'1/10',1]:
                for p in ['1/4','1/2','3/4']:
                    d={'factor':K,'delta':delta,'neighbors':[[0,1]],'targets':[0,1],'prior':[str(1-F(p)),p]};r=solve(d);check(d,r)
                    self.assertEqual(r['accuracy'],old(dict(mode='binary_design',factor=K,delta=delta,prior_one=p))['accuracy'])
    def test_path_bottleneck(self):
        d={'factor':2,'delta':0,'neighbors':[[0,1],[1,2]],'targets':[0,0,1],'prior':['1/3','1/3','1/3']};r=solve(d);check(d,r);self.assertEqual(r['accuracy'],F(13,18))
    def test_perfect_privacy_components(self):
        d={'factor':1,'delta':0,'neighbors':[[0,1],[2,3]],'targets':[0,1,1,1],'prior':['1/4']*4};r=solve(d);check(d,r);self.assertEqual(r['accuracy'],F(3,4))
    def test_delta_one(self):
        d={'factor':1,'delta':1,'neighbors':[[0,1]],'targets':[0,1],'prior':['1/2']*2};r=solve(d);check(d,r);self.assertEqual(r['accuracy'],1)
    def test_zero_prior(self):
        d={'factor':2,'delta':0,'neighbors':[[0,1],[1,2]],'targets':[0,1,0],'prior':[0,1,0]};r=solve(d);check(d,r);self.assertEqual(r['accuracy'],1)
    def test_generated_certificates(self):
        rng=random.Random(10605)
        for _ in range(60):
            weights=[rng.randrange(0,5) for _ in range(3)];weights[0]+=1
            d={'factor':rng.randrange(1,4),'delta':rng.choice([0,'1/5',1]),'neighbors':rng.choice([[[0,1],[1,2]],[[0,1],[1,2],[0,2]],[[0,1]]]),'targets':[rng.randrange(2) for i in range(3)],'prior':[str(F(w,sum(weights))) for w in weights]};check(d,solve(d))
    def test_invalid(self):
        with self.assertRaises(ValueError):solve({'factor':2,'delta':0,'neighbors':[],'targets':[0,1],'prior':['1/2']*2})
