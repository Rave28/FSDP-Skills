import unittest,json,sys,random
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from observation import solve,prepare,integral

def load():return json.loads((R/'examples/period-alias.json').read_text())
class TestObservation(unittest.TestCase):
    def test_minimum(self):
        r=solve(load());self.assertEqual(r['selected']['windows'],('early','late'));self.assertEqual(r['minimum_schedule_count'],2);self.assertEqual(r['selected']['pair_certificates'][0]['separation_margin'],1)
    def test_alias(self):
        r=solve(load());a=r['checked_schedule'][0];self.assertFalse(a['separated']);self.assertEqual(r['predictions']['period_two']['long_average'],r['predictions']['period_four']['long_average'])
        for h in a['pair']:
            for w,y in a['common_observations'].items():self.assertEqual(r['predictions'][h][w]+a['offsets']['camera'][h]+a['errors'][h][w],y);self.assertLessEqual(abs(a['errors'][h][w]),F(1,4))
    def test_calibrated_single(self):
        d=load();d['zero_points'][0]['calibrated']=True;self.assertEqual(solve(d)['selected']['windows'],('late',))
    def test_separate_unobserved_offsets(self):
        d=load();d['zero_points']=[dict(id=w['id'],calibrated=False) for w in d['windows']]
        for w in d['windows']:w['zero_point']=w['id']
        self.assertEqual(solve(d)['status'],'NO_DISCRIMINATING_OFFERED_SCHEDULE')
    def test_touching_error_sets(self):
        d=load()
        for w in d['windows']:w['error']='1/2'
        self.assertIsNone(solve(d)['selected'])
    def test_resource(self):
        d=load();d['windows'][0]['overhead']=4;d['check_schedule']=['early','late'];self.assertRaises(ValueError,solve,d)
    def test_integral_oracle(self):
        rng=random.Random(18)
        for _ in range(100):
            seg=[(rng.randint(1,4),rng.randrange(8)) for i in range(rng.randint(1,4))];phase=rng.randint(-4,4);h=prepare(dict(segments=[list(x) for x in seg],phase_offset=phase));samples=[v for n,v in seg for _ in range(n)];a=rng.randint(-30,30);b=a+rng.randrange(1,30)
            self.assertEqual(integral(F(b),h)-integral(F(a),h),sum(samples[(t+phase)%len(samples)] for t in range(a,b)))
if __name__=='__main__':unittest.main()
