import unittest,sys,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from measurement import solve,prevalence,witness
C={'sensitivity':['4/5',1],'false_positive':[0,'1/5']}
class Test(unittest.TestCase):
    def test_shared(self):self.assertEqual(solve(dict(C,mode='shared_calibration',observed=['1/2','3/5']))['latent_prevalence_b_minus_a'],[F(1,10),F(1,6)])
    def test_separate_reversal(self):
        r=solve({'mode':'separate_calibration','observed':['1/2','3/5'],'group_a':C,'group_b':C});self.assertEqual(r['latent_prevalence_b_minus_a'],[F(-1,8),F(3,8)]);self.assertEqual(r['direction'],'NOT_STRICTLY_DETERMINED')
    def test_perfect(self):self.assertEqual(solve({'mode':'shared_calibration','observed':['1/2','3/5'],'sensitivity':[1,1],'false_positive':[0,0]})['latent_prevalence_b_minus_a'],[F(1,10)]*2)
    def test_inconsistent(self):self.assertEqual(solve({'mode':'shared_calibration','observed':[1,'1/2'],'sensitivity':['4/5','9/10'],'false_positive':[0,'1/5']})['status'],'INCONSISTENT')
    def test_endpoint_clip(self):self.assertEqual(solve(dict(C,mode='shared_calibration',observed=[0,1]))['latent_prevalence_b_minus_a'],[1,1])
    def test_invalid_discrimination(self):
        with self.assertRaises(ValueError):solve({'mode':'shared_calibration','observed':['1/2','3/5'],'sensitivity':['1/2',1],'false_positive':[0,'1/2']})
    def test_disconnected_anchors(self):
        items=[{'a':'1/2','b':b,'dif_multiplier':[1,1]} for b in ['1/3','1/3','2/3','2/3']];r=solve({'mode':'anchor_ambiguity','items':items,'at_least_valid':2});self.assertEqual(r['common_odds_factor_set'],[(F(1,2),F(1,2)),(2,2)])
    def test_anchors_intersection(self):
        items=[{'a':'1/2','b':'1/2','dif_multiplier':['1/2',2]},{'a':'1/2','b':'2/3','dif_multiplier':[1,2]}];self.assertEqual(solve({'mode':'anchor_ambiguity','items':items,'at_least_valid':2})['common_odds_factor_set'],[(1,2)])
    def test_anchor_inconsistent(self):
        items=[{'a':'1/2','b':b,'dif_multiplier':[1,1]} for b in ['1/3','2/3']];self.assertEqual(solve({'mode':'anchor_ambiguity','items':items,'at_least_valid':2})['status'],'INCONSISTENT')
    def test_anchor_union_oracle_80(self):
        rng=random.Random(17)
        for _ in range(80):
            n=rng.randrange(2,6);k=rng.randrange(1,n+1);raw=[sorted(rng.sample(range(1,9),2)) for _ in range(n)];items=[{'a':'1/2','b':'1/2','dif_multiplier':[str(F(1,b)),str(F(1,a))]} for a,b in raw];r=solve({'mode':'anchor_ambiguity','items':items,'at_least_valid':k})
            for t in [F(i,2) for i in range(1,19)]:
                expected=any(max(raw[i][0] for i in z)<=t<=min(raw[i][1] for i in z) for z in itertools.combinations(range(n),k));self.assertEqual(any(a<=t<=b for a,b in r['common_odds_factor_set']),expected)
    def test_bounds_generated_80(self):
        rng=random.Random(31);s=(F(3,5),F(9,10));f=(F(1,10),F(3,10))
        for _ in range(80):
            se=s[0]+F(rng.randrange(11),10)*(s[1]-s[0]);fp=f[0]+F(rng.randrange(11),10)*(f[1]-f[0]);p=F(rng.randrange(11),10);y=fp+(se-fp)*p;lo,hi=prevalence(y,s,f);self.assertTrue(lo<=p<=hi);witness(y,lo,s,f);witness(y,hi,s,f)
    def test_unsupported_shared_calibration_constraint(self):
        d=dict(C,mode='shared_calibration',observed=['1/2','3/5'])
        self.assertEqual(solve(d)['latent_prevalence_b_minus_a'],[F(1,10),F(1,6)])
        with self.assertRaises(ValueError):solve(dict(d,sample_sizes=[100,100]))
    def test_unsupported_nested_calibration_constraint(self):
        d={'mode':'separate_calibration','observed':['1/2','3/5'],'group_a':C,'group_b':C}
        self.assertEqual(solve(d)['latent_prevalence_b_minus_a'],[F(-1,8),F(3,8)])
        with self.assertRaises(ValueError):solve(dict(d,group_a=dict(C,calibration_relation='same_as_group_b')))
    def test_unsupported_anchor_constraint(self):
        d={'mode':'anchor_ambiguity','at_least_valid':1,'items':[{'a':'1/2','b':'2/3','dif_multiplier':[1,1]}]}
        self.assertEqual(solve(d)['common_odds_factor_set'],[(2,2)])
        with self.assertRaises(ValueError):solve(dict(d,items=[dict(d['items'][0],valid=False)]))
if __name__=='__main__':unittest.main()
