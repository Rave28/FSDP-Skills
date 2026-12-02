import sys, unittest, json, random
from fractions import Fraction as F
from pathlib import Path
from math import factorial
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from service import solve,model
from practical_exact import InputError
ROOT=Path(__file__).resolve().parents[1]
def ex(name):return json.loads((ROOT/'examples'/name).read_text())
class ServiceTests(unittest.TestCase):
    def test_mm1_exact(self):
        a=model(F(2),F(3),1,None);self.assertEqual(a['mean_wait_admitted'],F(2,3));self.assertEqual(a['mean_sojourn_admitted'],F(1));self.assertEqual(a['probability_wait_admitted'],F(2,3))
    def test_unstable(self):
        for l in (3,4):self.assertEqual(model(F(l),F(3),1,None)['status'],'NO_STATIONARY_DISTRIBUTION')
    def test_finite_overload(self):
        a=model(F(5),F(2),1,3);self.assertEqual(a['status'],'STATIONARY');self.assertGreater(a['blocking_probability_offered'],0)
    def test_loss_system(self):
        a=model(F(3),F(2),2,2);self.assertEqual(a['mean_wait_admitted'],0);self.assertEqual(a['probability_wait_admitted'],0);self.assertEqual(a['mean_sojourn_admitted'],F(1,2))
    def test_zero_arrivals(self):
        for K in (None,2):
            a=model(F(0),F(2),2,K);self.assertEqual(a['admitted_rate'],0);self.assertIsNone(a['mean_wait_admitted']);self.assertEqual(a['mean_number_system'],0)
    def test_capacity_example(self):
        a=solve(ex('capacity.json'));self.assertEqual(a['minimum_servers'],3);self.assertFalse(a['candidates'][1]['feasible']);self.assertTrue(a['candidates'][2]['feasible'])
    def test_no_offered_design(self):
        d=ex('capacity.json');d['limits']={'min_admitted_rate':5};self.assertEqual(solve(d)['status'],'NO_OFFERED_DESIGN')
    def test_infinite_wait_tail(self):
        a=solve(ex('unbounded.json'));self.assertEqual(a['wait_survival']['coefficient'],F(25,33));self.assertEqual(a['wait_survival']['decay_rate'],1);self.assertEqual(a['mean_wait_admitted'],F(25,33))
    def test_bursty_trace(self):
        d=ex('burst.json');a=solve(d);self.assertEqual(a['mean_wait'],1);d['jobs']=[{'id':str(k),'arrival':k,'service':1} for k in range(6)];self.assertEqual(solve(d)['mean_wait'],0)
    def test_replay_ties(self):
        d={'mode':'replay','servers':2,'jobs':[{'id':'a','arrival':0,'service':2},{'id':'b','arrival':0,'service':1},{'id':'c','arrival':0,'service':1}]};a=solve(d);self.assertEqual([j['server'] for j in a['jobs']],[0,1,1]);self.assertEqual(a['jobs'][2]['start'],1)
    def test_generated_finite_formula(self):
        rng=random.Random(601)
        for _ in range(100):
            c=rng.randint(1,5);K=rng.randint(c,10);l=F(rng.randint(1,10),rng.randint(1,4));m=F(rng.randint(1,10),rng.randint(1,4));a=model(l,m,c,K);p=a['occupancy']['probabilities_0_to_K'];w=[(l/m)**n/(factorial(min(c,n))*c**max(n-c,0)) for n in range(K+1)];self.assertEqual(p,[v/sum(w) for v in w]);self.assertEqual(sum(p),1);self.assertEqual(a['mean_number_waiting'],a['admitted_rate']*a['mean_wait_admitted']);self.assertEqual(sum(p[n]*min(n,c)*m for n in range(K+1)),a['admitted_rate'])
    def test_generated_fcfs(self):
        rng=random.Random(602)
        for _ in range(40):
            c=rng.randint(1,4);jobs=[{'id':str(i),'arrival':rng.randint(0,8),'service':rng.randint(1,5)} for i in range(15)];result=solve({'mode':'replay','servers':c,'jobs':jobs});avail=[0]*c
            for j,out in zip(sorted(jobs,key=lambda j:j['arrival']),result['jobs']):
                k=min(range(c),key=lambda i:(avail[i],i));start=max(j['arrival'],avail[k]);avail[k]=start+j['service'];self.assertEqual((out['id'],out['server'],out['start'],out['finish']),(j['id'],k,start,avail[k]))
    def test_mg1_variability(self):
        d=ex('service-variability.json');a=solve(d);self.assertEqual(a['mean_service'],1);self.assertEqual(a['second_service_moment'],F(5,4));self.assertEqual(a['mean_wait_admitted'],F(5,8));d['service_distribution']=[{'duration':1,'probability':1}];self.assertEqual(solve(d)['mean_wait_admitted'],F(1,2))
    def test_mg1_boundary(self):
        d=ex('service-variability.json');d['arrival_rate']=1;self.assertEqual(solve(d)['status'],'NO_STATIONARY_DISTRIBUTION');d['service_distribution'][0]['probability']='1/3';self.assertRaises(InputError,solve,d)
    def test_invalid(self):
        for patch in ({'arrival_rate':True},{'service_rate':0},{'servers':0},{'capacity':1},{'arrival_rate':0.1},{'extra':1}):
            d=ex('unbounded.json');d.update(patch)
            with self.assertRaises(InputError):solve(d)
if __name__=='__main__':unittest.main()
