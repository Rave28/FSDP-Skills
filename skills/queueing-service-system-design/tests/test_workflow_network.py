import unittest, sys, json, random, copy
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from workflow_network import network
P=Path(__file__).resolve().parents[1]
def example(n): return json.loads((P/'examples'/n).read_text())
class WorkflowTests(unittest.TestCase):
    def test_rollout(self):
        r=network(example('adoption-rework.json')); self.assertEqual(r['feasible_interval'],dict(lower=0,upper=F(1,3),lower_included=True,upper_included=True)); self.assertEqual(r['baseline']['mean_external_sojourn'],F(5,12)); self.assertEqual(r['at_maximum']['mean_external_sojourn'],F(8,7)); self.assertEqual(r['full']['overloaded_stations'],[2]); self.assertIsNone(r['full']['stationary_throughput'])
    def test_strict(self):
        r=network(example('strict-stability.json')); self.assertEqual(r['feasible_interval']['upper'],F(1,2)); self.assertFalse(r['maximum_attained']); self.assertIsNone(r['at_maximum'])
    def test_closed_route(self):
        with self.assertRaises(ValueError): network(dict(mode='network',service=[1],routing=[[1]],external=[0]))
    def test_zero_external(self):
        r=network(dict(mode='network',service=[1],routing=[['1/2']],external=[0]));self.assertTrue(r['stable']);self.assertIsNone(r['mean_external_sojourn']);self.assertEqual(r['mean_occupancy'],[0])
    def test_self_feedback(self):
        r=network(dict(mode='network',service=[3],routing=[['1/2']],external=[1])); self.assertEqual(r['traffic'],[2]); self.assertEqual(r['mean_external_sojourn'],2);self.assertEqual(r['stationary_throughput'],1)
    def test_cyclic(self):
        r=network(dict(mode='network',service=[4,3],routing=[[0,'1/2'],['1/3',0]],external=[1,0])); self.assertEqual(r['traffic'],[F(6,5),F(3,5)]);self.assertEqual(sum(r['traffic_exit_rates']),1)
    def test_infeasible_constant(self):
        r=network(dict(mode='rollout',service=[1],routing=[[0]],external=[1],external_full=[1]));self.assertIsNone(r['feasible_interval'])
    def test_lower_bound(self):
        d=dict(mode='rollout',service=[3,10],routing=[[0,0],[0,0]],external=[4,0],external_full=[0,4]);r=network(d); self.assertEqual(r['feasible_interval']['lower'],F(1,4));self.assertFalse(r['feasible_interval']['lower_included'])
    def test_singleton(self):
        d=dict(mode='rollout',service=[1,1],routing=[[0,0],[0,0]],external=[1,0],external_full=[0,1],utilization_cap=['1/2','1/2']);r=network(d);self.assertEqual(r['feasible_interval']['lower'],F(1,2));self.assertEqual(r['feasible_interval']['upper'],F(1,2));self.assertTrue(r['maximum_attained'])
    def test_invalid(self):
        for key,val in [('service',[True,2,3]),('routing',[[0,0,2],[0,0,1],[0,0,0]]),('external_full',[0,5,0]),('utilization_cap',[0,1,1]),('external','400')]:
            d=example('adoption-rework.json');d[key]=val
            with self.assertRaises(ValueError):network(d)
    def test_generated_triangular(self):
        # Independent forward substitution on triangular routes (including self feedback).
        rng=random.Random(42)
        for _ in range(100):
            n=rng.randint(1,5);P0=[[F(0)]*n for i in range(n)]; e=[rng.randint(0,4) for i in range(n)];mu=[rng.randint(1,10) for i in range(n)]
            for i in range(n):
                for j in range(i,n): P0[i][j]=F(rng.randrange(3),12)
            expected=[]
            for i in range(n):expected.append((e[i]+sum(expected[j]*P0[j][i] for j in range(i)))/(1-P0[i][i]))
            r=network(dict(mode='network',service=mu,routing=[[str(v) for v in row] for row in P0],external=e));self.assertEqual(r['traffic'],expected);self.assertEqual(r['stable'],all(a<b for a,b in zip(expected,mu)))
    def test_generated_rollout_grid(self):
        rng=random.Random(77)
        for _ in range(60):
            d=dict(mode='rollout',service=[rng.randint(1,8),rng.randint(1,8)],routing=[['1/4','1/4'],[0,'1/2']],external=[4,0],external_full=[0,4],utilization_cap=['4/5','4/5']);r=network(d);iv=r['feasible_interval']
            for k in range(11):
                a=F(k,10);e=[4*(1-a),4*a]; traffic=[e[0]/F(3,4),2*(e[1]+(e[0]/F(3,4))/4)]
                direct=all(t<=F(4,5)*mu for t,mu in zip(traffic,d['service'])); predicted=iv is not None and iv['lower']<=a<=iv['upper'];self.assertEqual(direct,predicted)
if __name__=='__main__': unittest.main()
