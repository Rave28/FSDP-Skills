import copy,itertools,json,random,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from institutional import solve,load

def example(name):return json.loads((ROOT/'examples'/name).read_text())
def rule(i,actions,kind='constraint',when=None,suppresses=None):
    d=dict(id=i,kind=kind,actions=actions,when=when or {})
    if suppresses is not None:d['suppresses']=suppresses
    return d

def basic(rules,auth='open'):
    return dict(actions=['a','b','c'],facts=[],authorization=auth,rules=rules,worlds=[dict(id='w',facts={})])

class InstitutionalTests(unittest.TestCase):
    def test_three_way_conflict(self):
        r=solve(example('records.json'));self.assertEqual(r['status'],'SOME_WORLD_HAS_CONFLICT');self.assertEqual(r['worlds_without_admissible_action'],['unredactable']);self.assertEqual(set(r['worlds'][2]['subset_minimal_conflict_core']),{'access_duty','confidentiality','redaction_unavailable'})
    def test_scoped_exception(self):
        a=solve(example('records.json'));b=solve(example('exception.json'));self.assertEqual([w['admissible_actions'] for w in a['worlds'][:2]],[w['admissible_actions'] for w in b['worlds'][:2]]);self.assertEqual(b['worlds'][2]['admissible_actions'],['review']);self.assertEqual(b['status'],'NO_COMMON_ACTION');self.assertEqual(b['worlds_without_admissible_action'],[])
    def test_permission_not_override(self):
        r=solve(example('closed.json'));self.assertEqual(r['common_actions'],['defer','inspect']); self.assertIn('publish',r['worlds'][1]['explicit_permissions']);self.assertNotIn('publish',r['worlds'][1]['admissible_actions']);self.assertNotIn('publish',r['worlds'][2]['explicit_permissions'])
    def test_open_and_explicit(self):
        self.assertEqual(solve(basic([]))['common_actions'],['a','b','c']);r=solve(basic([],'explicit'));self.assertEqual(r['worlds'][0]['subset_minimal_conflict_core'],['@permission_gate'])
    def test_obligation_does_not_grant(self):self.assertEqual(solve(basic([rule('require_a',['a'])],'explicit'))['common_actions'],[])
    def test_waiver_no_grant(self):
        d=basic([rule('waive',[],kind='waiver',suppresses=['ban']),rule('ban',['b'])],'explicit');r=solve(d);self.assertEqual(r['common_actions'],[]);self.assertEqual(r['worlds'][0]['suppressed_rules'],{'ban':['waive']})
    def test_suppressed_cannot_suppress(self):
        d=basic([rule('a_top',[],kind='waiver',suppresses=['b_mid']),rule('b_mid',[],kind='waiver',suppresses=['c_bottom']),rule('c_bottom',['c'])]);r=solve(d);self.assertEqual(r['common_actions'],['c']);self.assertEqual(r['worlds'][0]['suppressed_rules'],{'b_mid':['a_top']})
    def test_cycle_rejected(self):
        with self.assertRaises(ValueError):solve(basic([rule('r1',['a'],suppresses=['r2']),rule('r2',['b'],suppresses=['r1'])]))
    def test_unknown_not_false(self):
        d=basic([]);d['facts']=['missing'];
        with self.assertRaises(ValueError):solve(d)
    def test_inclusion_minimal_core(self):
        d=basic([rule('r1',['a','b']),rule('r2',['b','c']),rule('r3',['a','c']),rule('redundant',['a','b','c'])]);r=solve(d)['worlds'][0];self.assertEqual(set(r['subset_minimal_conflict_core']),{'r1','r2','r3'})
    def test_empty_constraint(self):self.assertEqual(solve(basic([rule('deny',[])]))['worlds'][0]['subset_minimal_conflict_core'],['deny'])
    def test_permutation_and_brute(self):
        rng=random.Random(150)
        for _ in range(80):
            rr=[rule(f'r{i}',[a for a in 'abc' if rng.choice([False,True])]) for i in range(5)]
            d=basic(rr);r=solve(d);exp=[a for a in 'abc' if all(a in q['actions'] for q in rr)];self.assertEqual(r['common_actions'],exp)
            core=r['worlds'][0]['subset_minimal_conflict_core'];
            if not exp:
                sel=[q for q in rr if q['id'] in core];self.assertFalse(any(all(a in q['actions'] for q in sel) for a in 'abc'))
                for removed in sel:self.assertTrue(any(all(a in q['actions'] for q in sel if q is not removed) for a in 'abc'))
            rng.shuffle(rr);self.assertEqual(solve(d),r)
    def test_malformed(self):
        with self.assertRaises(ValueError):load('{"facts":[],"facts":[]}')
        with self.assertRaises(ValueError):solve(basic([rule('x',['other'])]))
        with self.assertRaises(ValueError):solve(basic([rule('x',['a'],suppresses=['missing'])]))
        with self.assertRaises(ValueError):solve(dict(basic([]),worlds=[]))

if __name__=='__main__':unittest.main()
