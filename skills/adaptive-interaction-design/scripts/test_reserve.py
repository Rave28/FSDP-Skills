"""Frozen expected behavior; all cases synthetic unless marked historical."""
import copy, itertools, json, random, unittest
from pathlib import Path
import reserve
ROOT=Path(__file__).resolve().parent

def example():return json.loads((ROOT.parent/'references/evidence-reserve-example.json').read_text())

def brute(m,mode='observed'):
    # Independent direct enumeration of complete policies (not per-cell minimization).
    p=m['panels']; worlds=m['worlds']; seen=set(m['exposed_groups']); targets=set(m['current_goals'])
    key=lambda w: w['observation'] if mode=='observed' else w['id'] if mode=='revealed' else '*'
    keys=sorted({key(w) for w in worlds}); results={}
    for first in m['current_menu']:
        a=p[first]
        if not targets<=set(a['goals']) or seen.intersection(a['groups']):continue
        best=None
        for choices in itertools.product([None,*p],repeat=len(keys)):
            mapping=dict(zip(keys,choices)); totals=[]
            for w in worlds:
                nxt=mapping[key(w)]
                if nxt is None:
                    if w['goals']:break
                    cost=0
                else:
                    b=p[nxt]
                    if nxt not in w['menu'] or not set(w['goals'])<=set(b['goals']):break
                    if (seen|set(a['groups'])|set(w['development_groups'])).intersection(b['groups']):break
                    cost=b['cost']
                totals.append(a['cost']+w['revision_cost']+cost)
            else:
                val=max(totals)
                best=val if best is None else min(best,val)
        results[first]=best
    return results

class ReserveTests(unittest.TestCase):
    def test_greedy_and_robust(self):
        r=reserve.analyse(example());self.assertEqual(r['current_only']['cost'],2);self.assertEqual(r['observed']['minimum_worst_cost'],5)
        self.assertEqual(r['observed']['optimal_first'],['D']);self.assertEqual(r['observed']['first']['C0']['worst_cost'],9)
        self.assertEqual(r['blind']['minimum_worst_cost'],10);self.assertEqual(r['revealed']['minimum_worst_cost'],5)
    def test_shared_ancestry_not_name(self):
        r=reserve.analyse(example())['observed']['first']['C0'];self.assertEqual(r['cells']['low']['chosen'],'G');self.assertIn('c',r['cells']['low']['rejected']['low:CL']['overlap'])
    def test_no_fallback(self):
        m=example();m['worlds'][0]['menu']=['CL'];m['worlds'][1]['menu']=['CH'];r=reserve.analyse(m)
        self.assertIsNone(r['observed']['first']['C0']['worst_cost']);self.assertEqual(r['observed']['minimum_worst_cost'],5);self.assertIsNone(r['blind']['minimum_worst_cost'])
    def test_hidden_branch(self):
        m=example();m['worlds'][0]['observation']='same';m['worlds'][1]['observation']='same';r=reserve.analyse(m)
        self.assertEqual(r['observed']['minimum_worst_cost'],10);self.assertEqual(r['revealed']['minimum_worst_cost'],5)
    def test_forced_development(self):
        m=example();m['worlds'][0]['development_groups']=['c'];r=reserve.analyse(m)
        self.assertEqual(r['observed']['first']['D']['cells']['low']['chosen'],'G');self.assertEqual(r['observed']['minimum_worst_cost'],9)
    def test_no_fresh_actual(self):
        m=json.loads((ROOT.parent/'references/evidence-reserve-historical.json').read_text());r=reserve.analyse(m);self.assertIsNone(r['current_only']['cost']);self.assertIsNone(r['observed']['minimum_worst_cost']);self.assertEqual(r['admission'],'PLAN_ONLY')
    def test_no_revision_explicit_skip(self):
        m=example();m['worlds'].append({'id':'none','observation':'none','development_groups':[],'revision_cost':0,'goals':[],'menu':[]});r=reserve.analyse(m)
        self.assertIsNone(r['observed']['first']['D']['cells']['none']['chosen']);self.assertEqual(r['observed']['minimum_worst_cost'],5)
    def test_revision_cost_counts(self):
        m=example();m['worlds'][1]['revision_cost']=4;r=reserve.analyse(m);self.assertEqual(r['observed']['minimum_worst_cost'],9)
    def test_insufficient_joint_goal(self):
        m=example();m['panels']['C0']['goals']=['low'];r=reserve.analyse(m);self.assertEqual(r['current_only']['cost'],3)
        self.assertNotIn('C0',r['observed']['first'])
    def test_invalid_inputs(self):
        for mutate in [lambda m:m.update(worlds=[]),lambda m:m.update(lineage_complete_for_claim=False),lambda m:m['panels']['C0'].update(groups=[]),lambda m:m['panels']['C0'].update(cost=-1),lambda m:m['worlds'][0].update(menu=['missing']),lambda m:m.update(current_goals=[]),lambda m:m['worlds'][0].update(development_groups=['missing'])]:
            m=example();mutate(m)
            with self.assertRaises(ValueError):reserve.analyse(m)
    def test_exposure_monotonicity(self):
        m=example();r=reserve.analyse(m);m['exposed_groups'].append('c');s=reserve.analyse(m)
        self.assertGreaterEqual(s['observed']['minimum_worst_cost'],r['observed']['minimum_worst_cost']);self.assertNotIn('C0',s['observed']['first'])
    def test_direct_oracle(self):
        rng=random.Random(20261210)
        for _ in range(192):
            m=example()
            for p in m['panels'].values():p['cost']=rng.randrange(1,10)
            for w in m['worlds']:
                w['menu']=[x for x in w['menu'] if rng.randrange(3)]
                w['development_groups']=rng.sample(['c','d','g','h','k'],rng.randrange(3))
                w['revision_cost']=rng.randrange(4)
                if rng.randrange(4)==0:w['observation']='shared'
            m['exposed_groups']+=rng.sample(['c','d','g','h','k'],rng.randrange(2))
            r=reserve.analyse(m)
            for mode in ['observed','blind','revealed']:
                b=brute(m,mode);self.assertEqual({k:v['worst_cost'] for k,v in r[mode]['first'].items()},b)
                self.assertEqual(r[mode]['minimum_worst_cost'],min((v for v in b.values() if v is not None),default=None))
if __name__=='__main__':unittest.main()
