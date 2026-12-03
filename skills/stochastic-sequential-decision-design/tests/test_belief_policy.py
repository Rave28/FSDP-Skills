import sys,unittest,random,itertools,json,copy
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import belief_policy as p

def example(name):return json.loads((Path(__file__).resolve().parents[1]/'examples'/name).read_text())
class Tests(unittest.TestCase):
    def test_perfect_probe(self):
        r=p.solve(example('belief-perfect-probe.json'));self.assertEqual(r['deterministic']['value'],7);self.assertEqual(r['policy_nodes'][str(r['deterministic']['policy_root'])]['action'],'probe')
    def test_no_information(self):self.assertEqual(p.solve(example('belief-uninformative-probe.json'))['deterministic']['value'],2)
    def test_noisy_probe(self):
        r=p.solve(example('belief-noisy-probe.json'));self.assertEqual(r['deterministic']['value'],3);self.assertEqual(r['initial_mixture']['value'],F(7,2));self.assertEqual(r['initial_mixture']['risk'],F(1,8))
    def test_initial_failure(self):
        m=example('belief-perfect-probe.json');m['belief']=[0,0,1,0];self.assertEqual(p.solve(m)['status'],'RISK_CAP_INFEASIBLE')
    def test_zero_horizon(self):
        m=example('belief-perfect-probe.json');m['horizon']=0;m['belief']=['1/2',0,'1/2',0];m['risk_limit']='1/2';self.assertEqual(p.solve(m)['deterministic']['risk'],F(1,2))
    def test_support_feasibility(self):
        m=example('belief-perfect-probe.json');m['actions']={'guessA':m['actions']['guessA']};m['actions']['guessA'][1]=None;self.assertEqual(p.solve(m)['status'],'NO_PATHWISE_FEASIBLE_POLICY')
    def test_bad_absorption(self):
        m=example('belief-perfect-probe.json');m['actions']['safe'][2][0]['next']='D'
        with self.assertRaises(ValueError):p.solve(m)
    def test_limit(self):
        m=example('belief-perfect-probe.json');m['search_limit']=1;self.assertEqual(p.solve(m)['status'],'SEARCH_LIMIT')
    def test_belief_posterior(self):
        m=example('belief-noisy-probe.json');r=p.solve(m);root=r['policy_nodes'][str(r['frontier'][-1]['policy_root'])];self.assertEqual(root['action'],'probe');self.assertEqual(r['policy_nodes'][str(root['branches']['A']['node'])]['belief'],(F(3,4),F(1,4),0,0))
    def test_oracle_two_step_history_policies(self):
        # Enumerate all mappings from two possible observations to second actions; replay hidden paths directly.
        rng=random.Random(1406)
        for _ in range(40):
            states=['H','F'];actions=['a','b'];A={}
            for a in actions:
                k=rng.randint(0,4);t=rng.randint(0,4);w=rng.randint(-2,5);row=[]
                for j,m in [('H',4-k),('F',k)]:
                    for o,z in [('u',t),('v',4-t)]:
                        if m*z:row.append(dict(next=j,observation=o,p=str(F(m*z,16)),reward=w))
                A[a]=[row,[dict(next='F',observation='u',p=1,reward=0)]]
            m=dict(states=states,belief=[1,0],horizon=2,failure=['F'],actions=A,risk_limit='1/2');pts=set()
            for a,b,c in itertools.product(actions,repeat=3):
                rr=vv=F(0)
                for t in A[a][0]:
                    for u in A[b if t['observation']=='u' else c][states.index(t['next'])]:
                        mass=F(t['p'])*F(u['p']);rr+=mass*(u['next']=='F');vv+=mass*(t['reward']+u['reward'])
                pts.add((rr,vv))
            expected={x for x in pts if not any(y!=x and y[0]<=x[0] and y[1]>=x[1] for y in pts)}
            self.assertEqual({(x['risk'],x['value']) for x in p.solve(m)['frontier']},expected)
if __name__=='__main__':unittest.main()
