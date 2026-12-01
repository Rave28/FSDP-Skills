import copy
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from effort_policy import (solve, validate, load_json, model_digest,
                           InvalidModel, OutsideModel, LimitExceeded)
import effort_policy as ep

ROOT = Path(__file__).resolve().parents[1]

def example(name):
    return json.loads((ROOT / 'examples' / name).read_text())

def bind(m, pairs):
    return dict(schema_version=1, model_id=m['model_id'], model_sha256=model_digest(m),
                steps=[dict(operation=o, observation=x) for o,x in pairs])

def tiny(states, initial, operations, budget=2):
    return dict(schema_version=1, model_id='test', target='declared synthetic target',
                states=states, initial=initial, operations=operations, budget=budget)

def st(t=None, a=None):
    return dict(terminals=t or {}, transitions={k:dict(next=v[0],observation=v[1]) for k,v in (a or {}).items()})

def enumerate_outcomes(m, b, budget):
    """Independent exhaustive policy outcome set, no threshold minimization."""
    # Keep actual sets of (worst terminal rank, worst path effort) from all
    # policies of a finite depth, composing branch choices by Cartesian product.
    answer = set()
    for t in set().union(*(m['states'][s]['terminals'] for s in b)):
        ranks = [m['states'][s]['terminals'].get(t) for s in b]
        if None not in ranks:
            answer.add((min(ranks),0))
    for a,c in m['operations'].items():
        if c > budget: continue
        by_obs = {}
        for s in b:
            tr = m['states'][s]['transitions'].get(a)
            if tr is None: break
            by_obs.setdefault(tr['observation'], []).append(tr['next'])
        else:
            possibilities = [enumerate_outcomes(m, sorted(set(g)), budget-c) for g in by_obs.values()]
            for combination in itertools.product(*possibilities):
                answer.add((min(r for r,_ in combination), c+max(k for _,k in combination)))
    return answer

def exhaustive_fixed(m):
    """All fixed operation sequences; terminal choices may use observations."""
    best = None
    for k in range(m['budget']+1):
        for seq in itertools.product(m['operations'], repeat=k):
            cost=sum(m['operations'][a] for a in seq)
            if cost>m['budget']: continue
            worlds=[]
            for s in m['initial']:
                obs=[]
                for a in seq:
                    e=m['states'][s]['transitions'].get(a)
                    if e is None: break
                    obs.append(e['observation']); s=e['next']
                else:
                    worlds.append((tuple(obs),s))
            if len(worlds)!=len(m['initial']): continue
            groups={}
            for obs,s in worlds: groups.setdefault(obs,[]).append(s)
            ranks=[]
            for g in groups.values():
                choices=[]
                for t in set().union(*(m['states'][s]['terminals'] for s in g)):
                    r=[m['states'][s]['terminals'].get(t) for s in g]
                    if None not in r: choices.append(min(r))
                if not choices: break
                ranks.append(max(choices))
            else:
                val=(min(ranks),cost)
                if best is None or (val[0],-val[1])>(best[0],-best[1]): best=val
    return best

def evaluate_witness(m, result, trace=None):
    # Execute the emitted tree separately for every compatible declared state.
    scores=[]
    for s in result['compatible_states']:
        node=result['policy']; used=0
        while node['kind']=='operation':
            a=node['action']; used+=m['operations'][a]
            e=m['states'][s]['transitions'][a]; s=e['next']
            node=node['on_observation'][e['observation']]
        scores.append((m['states'][s]['terminals'][node['action']],used))
    assert max(c for _,c in scores)<=result['remaining_effort']
    return min(r for r,_ in scores),max(c for _,c in scores)

class PolicyTests(unittest.TestCase):
    def test_adaptive_repair(self):
        m=example('adaptive-repair.json'); r=solve(m)
        self.assertEqual((r['guaranteed_rank'],r['worst_additional_effort']),(2,2))
        self.assertEqual(r['policy']['action'],'diagnose')
        self.assertEqual(r['policy']['on_observation']['L']['action'],'repair-L')
        self.assertEqual(r['policy']['on_observation']['R']['action'],'repair-R')
        self.assertEqual(evaluate_witness(m,r),(2,2))
    def test_fixed_comparator(self):
        self.assertEqual(exhaustive_fixed(example('adaptive-repair.json')),(2,3))
    def test_adaptive_budget_two(self):
        m=example('adaptive-repair.json');m['budget']=2
        self.assertEqual(solve(m)['guaranteed_rank'],2)
        self.assertEqual(exhaustive_fixed(m),(0,0))
    def test_complementary_preparation(self):
        m=example('complementary-operations.json');r=solve(m)
        self.assertEqual(r['policy']['action'],'prepare-invariant')
        self.assertEqual(evaluate_witness(m,r),(2,2))
        self.assertEqual(solve(m,bind(m,[('enumerate','finite-witness')]))['guaranteed_rank'],1)
    def test_one_step_greedy(self):
        m=example('complementary-operations.json');m['budget']=1;r=solve(m)
        self.assertEqual((r['guaranteed_rank'],r['policy']['action']),(1,'enumerate'))
    def test_trace_replay(self):
        m=example('adaptive-repair.json');r=solve(m,example('observed-L.json'))
        self.assertEqual((r['compatible_states'],r['remaining_effort'],r['policy']['action']),(['L1'],2,'repair-L'))
        self.assertEqual(evaluate_witness(m,r),(2,1))
    def test_trace_revision_mismatch(self):
        m=example('adaptive-repair.json');t=example('observed-L.json');m['budget']=2
        with self.assertRaises(OutsideModel):solve(m,t)
    def test_unmodeled_observation(self):
        m=example('adaptive-repair.json')
        with self.assertRaises(OutsideModel):solve(m,bind(m,[('diagnose','UNKNOWN')]))
    def test_illegal_common_action(self):
        m=example('adaptive-repair.json')
        with self.assertRaises(OutsideModel):solve(m,bind(m,[('repair-L','attempt-recorded')]))
    def test_exhausted_trace(self):
        m=example('adaptive-repair.json');m['budget']=1
        with self.assertRaises(OutsideModel):solve(m,bind(m,[('diagnose','L'),('repair-L','attempt-recorded')]))
    def test_rank_and_effort_global_threshold(self):
        # At L, an expensive higher rank is attainable but not needed because
        # R caps the common guarantee. The optimal root stops at L immediately.
        m=tiny({'a':st({'partial':0},{'probe':('l','L')}), 'b':st({'partial':0},{'probe':('r','R')}),
                'l':st({'sufficient':1},{'extra':('l2','ok')}),'l2':st({'superior':2}),'r':st({'sufficient':1})},
               ['a','b'],{'probe':1,'extra':2},3)
        r=solve(m);self.assertEqual(evaluate_witness(m,r),(1,1))
    def test_no_common_terminal(self):
        m=tiny({'a':st({'A':1}),'b':st({'B':1})},['a','b'],{},0)
        self.assertEqual(solve(m)['status'],'NO_COMMON_TERMINAL_POLICY_IN_DECLARED_BOUND')
    def test_do_not_assume_hidden_world(self):
        m=tiny({'a':st({'partial':0},{'A':('good','ok')}),'b':st({'partial':0},{'B':('good','ok')}),'good':st({'done':2})},['a','b'],{'A':1,'B':1},2)
        self.assertEqual(solve(m)['guaranteed_rank'],0)
    def test_noisy_equivalent_observations_retained(self):
        m=tiny({'a':st({'partial':0},{'probe':('a1','same')}),'b':st({'partial':0},{'probe':('b1','same')}),'a1':st({'A':2,'partial':0}),'b1':st({'B':2,'partial':0})},['a','b'],{'probe':1},2)
        self.assertEqual(solve(m)['guaranteed_rank'],0)
    def test_terminal_with_world_dependent_rank(self):
        m=tiny({'a':st({'deliver':2}),'b':st({'deliver':1})},['a','b'],{},0)
        self.assertEqual(evaluate_witness(m,solve(m)),(1,0))
    def test_already_complete(self):
        m=tiny({'a':st({'done':2},{'repeat':('a','same')})},['a'],{'repeat':1})
        self.assertEqual(solve(m)['worst_additional_effort'],0)
    def test_unproductive_cycle(self):
        m=tiny({'a':st({'partial':0},{'repeat':('a','same')}),'b':st({'done':2})},['a'],{'repeat':1},12)
        self.assertEqual(solve(m)['policy']['kind'],'terminal')
    def test_no_budget(self):
        m=example('adaptive-repair.json');m['budget']=0
        self.assertEqual(evaluate_witness(m,solve(m)),(0,0))
    def test_tied_actions(self):
        m=tiny({'a':st({}, {'x':('b','yes'),'y':('b','yes')}),'b':st({'done':2})},['a'],{'x':1,'y':1})
        self.assertEqual([x['action'] for x in solve(m)['policy']['optimal_first_choices']],['x','y'])
    def test_empty_belief_rejected(self):
        m=example('adaptive-repair.json');m['initial']=[]
        with self.assertRaises(InvalidModel):solve(m)
    def test_unknown_successor(self):
        m=example('adaptive-repair.json');m['states']['L0']['transitions']['diagnose']['next']='missing'
        with self.assertRaises(InvalidModel):solve(m)
    def test_bool_rejected(self):
        m=example('adaptive-repair.json');m['operations']['diagnose']=True
        with self.assertRaises(InvalidModel):solve(m)
    def test_zero_cost_rejected(self):
        m=example('adaptive-repair.json');m['operations']['diagnose']=0
        with self.assertRaises(InvalidModel):solve(m)
    def test_rank_float_rejected(self):
        m=example('adaptive-repair.json');m['states']['L0']['terminals']['partial']=0.0
        with self.assertRaises(InvalidModel):solve(m)
    def test_unknown_operation_rejected(self):
        m=example('adaptive-repair.json');m['states']['L0']['transitions']['unknown']={'next':'L0','observation':'same'}
        with self.assertRaises(InvalidModel):solve(m)
    def test_duplicate_initial_rejected(self):
        m=example('adaptive-repair.json');m['initial'].append('L0')
        with self.assertRaises(InvalidModel):solve(m)
    def test_unexpected_fields_rejected(self):
        m=example('adaptive-repair.json');m['confidence']=1
        with self.assertRaises(InvalidModel):solve(m)
    def test_unbound_trace_rejected(self):
        with self.assertRaises(InvalidModel):solve(example('adaptive-repair.json'),[])
    def test_duplicate_json_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(InvalidModel):load_json(p)
    def test_nonfinite_json_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';p.write_text('{"a":NaN}')
            with self.assertRaises(InvalidModel):load_json(p)
    def test_subproblem_cap(self):
        old=ep.MAX_SUBPROBLEMS
        try:
            ep.MAX_SUBPROBLEMS=1
            with self.assertRaises(LimitExceeded):solve(example('adaptive-repair.json'))
        finally:ep.MAX_SUBPROBLEMS=old
    def test_cli_valid(self):
        r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/effort_policy.py'),str(ROOT/'examples/adaptive-repair.json')],capture_output=True,text=True)
        self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['guaranteed_rank'],2)
    def test_cli_null_trace(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';p.write_text('null')
            r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/effort_policy.py'),str(ROOT/'examples/adaptive-repair.json'),'--trace',str(p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)['status'],'INVALID_INPUT')
    def test_random_against_exhaustive_oracle(self):
        rng=random.Random(20261128)
        for i in range(1000):
            ids=['s'+str(k) for k in range(rng.randint(1,4))];ops={a:rng.randint(1,2) for a in ['x','y','z'][:rng.randint(1,3)]}
            states={s:st({t:rng.randint(0,3) for t in ['partial','done','alt'] if rng.random()<0.65},
                         {a:(rng.choice(ids),rng.choice(['a','b'])) for a in ops if rng.random()<0.7}) for s in ids}
            if not any(x['terminals'] for x in states.values()):states[ids[0]]['terminals']['partial']=0
            m=tiny(states,rng.sample(ids,rng.randint(1,len(ids))),ops,rng.randint(0,3))
            ref=enumerate_outcomes(m,m['initial'],m['budget']);r=solve(m)
            with self.subTest(i=i):
                if ref:
                    expected=max(ref,key=lambda x:(x[0],-x[1]))
                    self.assertEqual((r['guaranteed_rank'],r['worst_additional_effort']),expected)
                    self.assertEqual(evaluate_witness(m,r),expected)
                else:self.assertEqual(r['status'],'NO_COMMON_TERMINAL_POLICY_IN_DECLARED_BOUND')

if __name__=='__main__':unittest.main()
