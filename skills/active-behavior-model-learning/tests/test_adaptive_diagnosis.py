"""Synthetic bounded-model checks; no observed device traces."""
import json, sys, unittest, random
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import behavior as base
try:
    from adaptive_diagnosis import solve
except ModuleNotFoundError:
    solve=None


def branch_model():
    return dict(model=dict(alphabet=['p','a','b'],initial=0,transitions=[
        [[0,'L'],[0,'0'],[0,'x']],[[1,'L'],[1,'1'],[1,'x']],
        [[2,'R'],[2,'x'],[2,'2']],[[3,'R'],[3,'x'],[3,'3']]]),
        initial_states=[0,1,2,3],allowed_actions=[['p','a'],['p','a'],['p','b'],['p','b']],target='initial_state')


class TestBaseline(unittest.TestCase):
    def load(self,n):return base.run(json.loads((ROOT/'examples'/n).read_text()))
    def test_demo(self):self.assertEqual(self.load('hidden_memory_demo.json')['status'],'EXACT_REFERENCE_EQUIVALENCE')
    def test_history_contrast(self):self.assertEqual(self.load('history_contrast.json')['status'],'DISTINGUISHING_SUFFIX')
    def test_plan_requests_observation(self):self.assertEqual(self.load('trace_plan.json')['status'],'NEED_QUERY')
    def test_conflicting_prefixes(self):
        r=base.plan(dict(mode='plan',alphabet=['a'],traces=[dict(word=['a'],outputs=['x']),dict(word=['a','a'],outputs=['y','x'])]))
        self.assertEqual(r['status'],'TRACE_CONFLICT')


class TestAdaptiveDiagnosis(unittest.TestCase):
    def go(self,d):
        self.assertIsNotNone(solve,'optional adaptive operation absent from baseline')
        return solve(d)
    def test_observation_dependent_actions(self):
        r=self.go(branch_model());self.assertEqual(r['status'],'EXACT_MINIMUM_ADAPTIVE_DEPTH');self.assertEqual(r['minimum_worst_case_steps'],2)
        nodes=r['nodes'];root=nodes[0];self.assertEqual(root['action'],'p')
        self.assertEqual(nodes[root['successors']['L']]['action'],'a');self.assertEqual(nodes[root['successors']['R']]['action'],'b')
        # The intersection of the two branch-specific second-action menus is only p, which repeats the ambiguity.
        self.assertEqual(set(nodes[root['successors']['L']]['actions'])&set(nodes[root['successors']['R']]['actions']),{'p'})
    def test_homing_not_initial_identification(self):
        d=dict(model=dict(alphabet=['erase'],initial=0,transitions=[[[2,'same']],[[2,'same']],[[2,'same']]]),initial_states=[0,1],allowed_actions=[['erase']]*3,target='initial_state')
        self.assertEqual(self.go(d)['status'],'NO_FINITE_ADAPTIVE_POLICY')
        d['target']='current_state';self.assertEqual(self.go(d)['minimum_worst_case_steps'],1)
    def test_distinguishing_suffix_but_no_common_action(self):
        d=branch_model();d['allowed_actions']=[['a'],['a'],['b'],['b']]
        self.assertEqual(self.go(d)['status'],'NO_FINITE_ADAPTIVE_POLICY')
        self.assertTrue(base.distinguish(base.machine(d['model']),0,base.machine(d['model']),2))
    def test_singleton_and_limit(self):
        d=branch_model();d['max_beliefs']=1;self.assertEqual(self.go(d)['status'],'UNKNOWN_LIMIT')
        d['initial_states']=[1];self.assertEqual(self.go(d)['minimum_worst_case_steps'],0)
    def test_invalid_model_fields(self):
        d=branch_model();d['reset_available']=True
        with self.assertRaises(ValueError):self.go(d)
    def test_independent_bounded_strategy_oracle(self):
        rng=random.Random(618)
        for _ in range(48):
            T=[[[rng.randrange(3),str(rng.randrange(2))] for a in range(2)] for i in range(3)]
            menus=[[a for a in ['a','b'] if rng.randrange(2)] for i in range(3)]
            target=rng.choice(['initial_state','current_state']);d=dict(model=dict(alphabet=['a','b'],initial=0,transitions=T),initial_states=[0,1,2],allowed_actions=menus,target=target)
            # Direct recursive strategy search. Each origin is absent or at one of three states: <=63 nonempty beliefs.
            @lru_cache(None)
            def can(worlds,k):
                if len({w[0 if target=='initial_state' else 1] for w in worlds})==1:return True
                if not k:return False
                for ai,a in enumerate(['a','b']):
                    if not all(a in menus[s] for _,s in worlds):continue
                    groups={}
                    for i,s in worlds:
                        t,y=T[s][ai];groups.setdefault(y,[]).append((i,t))
                    if all(can(tuple(sorted(g)),k-1) for g in groups.values()):return True
                return False
            initial=((0,0),(1,1),(2,2));want=next((k for k in range(64) if can(initial,k)),None)
            r=self.go(d);self.assertEqual(r['minimum_worst_case_steps'],want)
            self.assertEqual(r['status'],'NO_FINITE_ADAPTIVE_POLICY' if want is None else 'EXACT_MINIMUM_ADAPTIVE_DEPTH')


if __name__=='__main__':unittest.main()
