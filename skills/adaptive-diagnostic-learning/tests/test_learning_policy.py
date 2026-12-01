import sys,unittest,json,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from learning_policy import solve
from practical_exact import InputError
ROOT=Path(__file__).resolve().parents[1]
def ex(n):return json.loads((ROOT/'examples'/n).read_text())

def a(id,kind,outs,**kw):return dict(id=id,kind=kind,outcomes={s:[dict(response=r,next=t) for r,t in vs] for s,vs in outs.items()},**kw)

def brute(d):
    # Explicit tree-feasibility search by depth; no dynamic-programming memoization.
    def possible(states,exposed,left):
        if left==0:return False
        for act in d['actions']:
            f=act.get('family');T=act['outcomes'];obs={v['response'] for s in states for v in T.get(s,[])}
            if not all(s in T for s in states) or (f and f in exposed):continue
            newused=exposed|set(act.get('exposes',[]))|({f} if f else set())
            def child(o):
                z={v['next'] for s in states for v in T[s] if v['response']==o}
                return (act['kind']=='probe' and o in act.get('qualifying_responses',[]) and z<=set(d['target_states'])) or possible(z,newused,left-1)
            if all(child(o) for o in obs):return True
        return False
    return next((h for h in range(1,d['horizon']+1) if possible(set(d['initial']),set(d.get('initial_exposed',[])),h)),None)

def check_tree(test,d,r):
    nodes={x['id']:x for x in r['policy_nodes']};A={a['id']:a for a in d['actions']}
    def visit(i,B,U,h):
        n=nodes[i];test.assertEqual(set(n['compatible_states']),B);test.assertEqual(set(n['unavailable_families']),U);test.assertEqual(n['remaining_budget'],h)
        t=A[n['action']];f=t.get('family');test.assertTrue(not f or f not in U);test.assertTrue(B<=set(t['outcomes']));V=U|set(t.get('exposes',[]))|({f} if f else set());O={}
        for s in B:
            for b in t['outcomes'][s]:O.setdefault(b['response'],set()).add(b['next'])
        test.assertEqual(set(O),{b['response'] for b in n['branches']});dists=[]
        for b in n['branches']:
            z=O[b['response']];test.assertEqual(set(b['compatible_next_states']),z);test.assertEqual(set(b['unavailable_families_after']),V)
            if 'terminal' in b:
                test.assertEqual(t['kind'],'probe');test.assertIn(b['response'],t['qualifying_responses']);test.assertTrue(z<=set(d['target_states']));dists.append(1)
            else:dists.append(1+visit(b['next_node'],z,V,h-1))
        test.assertEqual(max(dists),n['worst_remaining_actions']);return max(dists)
    test.assertEqual(visit(r['root'],set(d['initial']),set(d.get('initial_exposed',[])),d['horizon']),r['worst_case_actions'])

class LearningPolicyTests(unittest.TestCase):
    def test_branching_repair(self):
        d=ex('state-changing-teaching.json');r=solve(d);self.assertEqual(r['worst_case_actions'],3);self.assertEqual(r['policy_nodes'][0]['action'],'diagnose');check_tree(self,d,r)
    def test_delayed(self):
        d=ex('delayed-transfer-plan.json');r=solve(d);self.assertEqual(r['worst_case_actions'],3);self.assertEqual({n['action'] for n in r['policy_nodes']},{'lesson','delay','delayed-transfer'});check_tree(self,d,r)
    def test_unreliable(self):self.assertEqual(solve(ex('unreliable-teaching.json'))['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_horizon(self):
        d=ex('state-changing-teaching.json');d['horizon']=2;self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_preexposed(self):
        d=ex('state-changing-teaching.json');d['initial_exposed']=['new-context'];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_common_lesson(self):
        d=ex('state-changing-teaching.json');d['actions'].append(a('common','lesson',{'A':[('ok','M')],'B':[('ok','M')]}));r=solve(d);self.assertEqual(r['worst_case_actions'],2);self.assertEqual(r['policy_nodes'][0]['action'],'common');check_tree(self,d,r)
    def test_learning_alone_not_transfer(self):
        d=ex('delayed-transfer-plan.json');d['actions']=[x for x in d['actions'] if x['kind']!='probe'];d['actions'][0]['exposes']=[];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_current_target_requires_probe(self):
        d=ex('state-changing-teaching.json');d['initial']=['M'];self.assertEqual(solve(d)['worst_case_actions'],1)
    def test_assessment_changes_state_rejected(self):
        d=ex('state-changing-teaching.json');d['actions'][0]['outcomes']['A'][0]['next']='M';self.assertRaises(InputError,solve,d)
    def test_inapplicable_actions_not_allowed(self):
        d=ex('state-changing-teaching.json');d['actions']=[x for x in d['actions'] if x['id']!='diagnose'];d['actions'][0]['exposes']=[];d['actions'][1]['exposes']=[];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_ambiguous_pass_not_certificate(self):
        d=ex('state-changing-teaching.json');d['actions'][-1]['outcomes']['A']=[{'response':'pass','next':'A'}];d['actions'][-1]['outcomes']['B']=[{'response':'pass','next':'B'}];r=solve(d);self.assertEqual(r['worst_case_actions'],3);check_tree(self,d,r)
    def test_search_limit(self):
        d=ex('state-changing-teaching.json');d['max_states']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_generated_policies(self):
        rng=random.Random(605);S=['0','1','2']
        for _ in range(70):
            acts=[]
            for j in range(2):
                outs={s:[(rng.choice(['x','y']),rng.choice(S))] for s in S if rng.random()<.85}
                if not outs:outs={'0':[('x','0')]}
                acts.append(a(f't{j}','lesson',outs,exposes=['f0'] if rng.random()<.3 else []))
            for j in range(2):
                outs={s:[(rng.choice(['yes','no']),s)] for s in S};acts.append(a(f'p{j}','probe',outs,family=f'f{j}',qualifying_responses=['yes'] if any(v[0][0]=='yes' for v in outs.values()) else []))
            d=dict(states=S,initial=['0','1'],target_states=['2'],actions=acts,horizon=3);r=solve(d);opt=brute(d);self.assertEqual(r.get('worst_case_actions'),opt)
            if opt is not None:check_tree(self,d,r)
if __name__=='__main__':unittest.main()
