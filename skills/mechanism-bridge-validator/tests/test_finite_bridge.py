import json,sys,unittest,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from finite_bridge import solve

def ex(name):return json.loads((ROOT/'examples'/name).read_text())
class Bridge(unittest.TestCase):
    def test_missing_action(self):
        r=solve(ex('bridge-missing-lift.json'));self.assertTrue(r['trace_transfer']);self.assertEqual(r['uniform_lift_certificate'],'NOT_CERTIFIED');self.assertEqual(len(r['missing_lifts']),1)
    def test_common(self):
        r=solve(ex('bridge-common-lift.json'));self.assertEqual(r['uniform_lift_certificate'],'CERTIFIED');self.assertEqual(len(r['lift_table']),2)
    def test_initial_violation(self):
        d=ex('bridge-common-lift.json');d['source']['initial']=['done'];self.assertFalse(solve(d)['trace_transfer'])
    def test_transition_violation(self):
        d=ex('bridge-common-lift.json');d['target']['states']['a']['actions']['pumpA']='a';self.assertFalse(solve(d)['trace_transfer'])
    def test_property_violation(self):
        d=ex('bridge-common-lift.json');d['target']['states']['a']['property']='bad';self.assertFalse(solve(d)['trace_transfer'])
    def test_information_collision(self):
        d=ex('bridge-common-lift.json');d['target']['states']['d']['observation']='ready';r=solve(d);self.assertTrue(r['trace_transfer']);self.assertTrue(r['observation_collisions']);self.assertEqual(r['uniform_lift_certificate'],'NOT_CERTIFIED')
    def test_no_source_policy(self):
        d=ex('bridge-common-lift.json');d['source']['states']['done']['observation']='ready';r=solve(d);self.assertEqual(r['uniform_lift_certificate'],'NO_SOURCE_TOTAL_POLICY')
    def test_replay_lift(self):
        rng=random.Random(1505)
        for _ in range(50):
            S={str(i):{'observation':str(i),'property':str(i%2),'actions':{a:str(rng.randrange(3)) for a in 'ab'}} for i in range(3)}
            T={f'{i}-{j}':{'observation':str(i),'property':S[str(i)]['property'],'actions':{a:f'{v}-{rng.randrange(2)}' for a,v in S[str(i)]['actions'].items()}} for i in range(3) for j in range(2)};m={s:s[0] for s in T};d={'source':{'states':S,'initial':['0']},'target':{'states':T,'initial':['0-0']},'state_map':m,'action_map':{'a':'a','b':'b'}};r=solve(d);self.assertEqual(r['uniform_lift_certificate'],'CERTIFIED');table={(x['target_observation'],x['source_action']):x['target_action'] for x in r['lift_table']};s='0';t='0-0';policy={i:rng.choice('ab') for i in S}
            for _ in range(10):
                a=policy[s];b=table[T[t]['observation'],a];s=S[s]['actions'][a];t=T[t]['actions'][b];self.assertEqual(m[t],s)
    def test_invalid(self):
        d=ex('bridge-common-lift.json');d['state_map']['a']='unknown';self.assertRaises(ValueError,solve,d)
        d=ex('bridge-common-lift.json');del d['action_map']['stay'];self.assertRaises(ValueError,solve,d)
