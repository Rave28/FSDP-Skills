import sys,unittest,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from sequential_inference import *
class Test(unittest.TestCase):
    def test_bet_exact(self):
        r=solve({'mode':'test','null_mean':'1/2','observations':[1,1,0],'bet_fractions':['1/2'],'adaptive':False});self.assertEqual(r['final_e'],F(9,8));self.assertEqual(r['max_e'],F(9,4))
    def test_crossing(self):
        r=solve({'mode':'test','null_mean':'1/2','observations':[1]*6,'bet_fractions':[1],'adaptive':False,'alpha':'1/20'});self.assertEqual(r['first_crossing'],5);self.assertEqual(r['anytime_p_upper'],F(1,64))
    def test_predictable(self):
        a=solve({'mode':'test','null_mean':'1/2','observations':[1,0,1],'bet_fractions':[]});b=solve({'mode':'test','null_mean':'1/2','observations':[1,0,0],'bet_fractions':[]});self.assertEqual(a['trace'][-1]['bets'],b['trace'][-1]['bets']);self.assertEqual(a['trace'][:2],b['trace'][:2])
    def test_fair_coin_exact(self):
        paths=list(itertools.product([0,1],repeat=8));rejected=0;final=F(0)
        for xs in paths:
            r=solve({'mode':'test','null_mean':'1/2','observations':list(xs),'alpha':'1/5'});rejected+=r['first_crossing'] is not None;final+=r['final_e']
        self.assertLessEqual(F(rejected,len(paths)),F(1,5));self.assertEqual(final/len(paths),1)
    def test_bounded_nonbinary(self):self.assertEqual(solve({'mode':'test','null_mean':'1/2','observations':['1/2']*5})['final_e'],1)
    def test_endpoints(self):self.assertEqual(interval(0,8,F(1,20),16)[0],0);self.assertEqual(interval(8,8,F(1,20),16)[1],1)
    def test_cs_outer(self):
        for n in range(1,11):
            for s in range(n+1):
                a,b=interval(s,n,F(1,5),12);c=F(1,5)/((n+1)*math.comb(n,s))
                for p in [F(k,20) for k in range(21)]:
                    if likelihood(p,s,n)>=c:self.assertTrue(a<=p<=b)
    def test_cs_path_coverage(self):
        p=F(1,2);N=7;alpha=F(1,5);miss=0
        for xs in itertools.product([0,1],repeat=N):
            r=solve({'mode':'confidence','observations':list(xs),'alpha':str(alpha),'bisection_bits':12});I=r['outer_interval'];miss+=I is None or not I[0]<=p<=I[1]
        self.assertLessEqual(F(miss,2**N),alpha)
    def test_running_intersection(self):
        r=solve({'mode':'confidence','observations':[1,0,1,1,0]});prev=(F(0),F(1))
        for x in r['trace']:
            a,b=x['outer_running_intersection'];self.assertTrue(prev[0]<=a<=b<=prev[1]);prev=a,b
    def test_invalid(self):
        with self.assertRaises(ValueError):solve({'mode':'confidence','observations':['1/2']})
        with self.assertRaises(ValueError):solve({'mode':'test','null_mean':'1/2','observations':[1],'bet_fractions':[2]})
    def test_invalid_float(self):
        with self.assertRaises(ValueError):q(.5)
    def test_reject_exponent(self):
        with self.assertRaises(ValueError):q('1e999999999')
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):json.loads('{"mode":"x","mode":"y"}',object_pairs_hook=unique)
    def test_unrepresented_mixture_weights(self):
        d={'mode':'test','null_mean':'1/2','observations':[1,0,1],'bet_fractions':['1/4','3/4'],'adaptive':False}
        self.assertEqual(solve(d)['final_e'],F(31,32))
        with self.assertRaises(ValueError):solve(dict(d,mixture_weights=[1,0]))
    def test_mode_incompatible_confidence_bets(self):
        d={'mode':'confidence','observations':[1,0,1]}
        self.assertEqual(solve(d)['status'],'CONFIDENCE_SEQUENCE_OUTER')
        with self.assertRaises(ValueError):solve(dict(d,adaptive=True))
if __name__=='__main__':unittest.main()
