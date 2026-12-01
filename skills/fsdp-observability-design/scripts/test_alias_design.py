"""Joint-record fixed-design regression tests; no model calls or external actions."""
import copy
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from collections import defaultdict

from alias_design import solve, SearchLimit

ROOT = Path(__file__).resolve().parent.parent

def model(acceptable, records, features=None, actions=('a','b','c')):
    if features is None:
        features = [f'f{i}' for i in range(len(records[0][0])-1)]
    return {'actions':list(actions),'features':features,'worlds':[
        {'id':f'w{i}','acceptable_actions':list(a),'records':[list(r) for r in rr]}
        for i,(a,rr) in enumerate(zip(acceptable,records))]}

def oracle(d):
    """Enumerate all fixed designs by constructing fibers, not by conflict cores."""
    f=d['features']; valid=[]
    for k in range(len(f)+1):
        for s in itertools.combinations(range(len(f)),k):
            fibers=defaultdict(list)
            for w in d['worlds']:
                for r in w['records']:
                    fibers[tuple([r[0]]+[r[j+1] for j in s])].append(set(w['acceptable_actions']))
            if all(set.intersection(*aa) for aa in fibers.values()):
                valid.append(tuple(f[j] for j in s))
        if valid:return k,set(valid)
    return None,set()

class JointRecordTests(unittest.TestCase):
    def check_oracle(self,d):
        out=solve(d); n,opts=oracle(d)
        self.assertEqual(out['minimum_fixed_count'],n)
        self.assertEqual(set(map(tuple,out['optimal_fixed_sets'])),opts)
        self.assertEqual(out['status'],'FIXED_DESIGN_FOUND' if n is not None else 'NO_FIXED_DESIGN_IN_DECLARED_CLASS')
        by_id={w['id']:w for w in d['worlds']}
        for witness in out['constraints']:
            ids=witness['worlds']; rr=witness['full_records']; aa=witness['acceptable_actions']
            self.assertTrue(ids); self.assertEqual(len(ids),len(set(ids)))
            self.assertEqual(len(ids),len(rr));self.assertEqual(len(ids),len(aa))
            self.assertFalse(set.intersection(*map(set,aa)))
            self.assertEqual(len({r[0] for r in rr}),1)
            for i,r,a in zip(ids,rr,aa):
                self.assertIn(r,by_id[i]['records']);self.assertEqual(a,by_id[i]['acceptable_actions'])
            self.assertEqual(witness['distinguishing_features'],[f for j,f in enumerate(d['features'],1) if len({r[j] for r in rr})>1])
        return out
    def test_packaged_example(self):
        d=json.loads((ROOT/'examples/joint-record-parity.json').read_text())
        self.assertEqual(self.check_oracle(d)['minimum_fixed_count'],2)
    def test_three_way_conflict(self):
        d=model([('a','b'),('b','c'),('a','c')],[[('s','0')],[('s','0')],[('s','1')]])
        out=self.check_oracle(d); self.assertEqual(out['minimum_fixed_count'],1)
        self.assertEqual(len(out['constraints'][0]['worlds']),3)
    def test_pairwise_base_overlap_not_triple(self):
        d=model([('a','b'),('b','c'),('a','c')],[[('0',),('1',)],[('1',),('2',)],[('0',),('2',)]])
        self.assertEqual(self.check_oracle(d)['minimum_fixed_count'],0)
    def test_same_full_record_prevents_design(self):
        d=model([('a',),('b',)],[[('s','0')],[('s','0')]])
        self.assertIsNone(self.check_oracle(d)['minimum_fixed_count'])
    def test_empty_action_set_is_not_vacuous_success(self):
        d=model([()],[[('s',)]])
        self.assertIsNone(self.check_oracle(d)['minimum_fixed_count'])
    def test_base_separates_worlds(self):
        d=model([('a',),('b',)],[[('s',)],[('t',)]])
        self.assertEqual(self.check_oracle(d)['minimum_fixed_count'],0)
    def test_ties_all_optima(self):
        d=model([('a',),('b',)],[[('s','0','0')],[('s','1','1')]])
        out=self.check_oracle(d);self.assertEqual(out['optimal_fixed_sets'],[['f0'],['f1']])
    def test_duplicate_record_no_effect(self):
        d=model([('a',),('b',)],[[('s','0')],[('s','1')]])
        out=solve(d);d['worlds'][0]['records']*=5
        self.assertEqual(solve(d),out)
    def test_common_recovery_changes_target_not_evidence(self):
        d=model([('a','c'),('b','c')],[[('s','0')],[('s','1')]])
        self.assertEqual(self.check_oracle(d)['minimum_fixed_count'],0)
    def test_label_and_world_permutation(self):
        d=model([('a','b'),('b','c'),('a','c')],[[('s','0')],[('s','0')],[('s','1')]])
        orig=solve(d); d['worlds'].reverse();d['actions'].reverse()
        self.assertEqual(self.check_oracle(d)['optimal_fixed_sets'],orig['optimal_fixed_sets'])
    def test_seeded_independent_fiber_oracle(self):
        r=random.Random(20261128)
        for _ in range(1000):
            n=r.randrange(1,7);m=r.randrange(0,5);a=r.randrange(1,5)
            actions=tuple(map(str,range(a)))
            universe=list(itertools.product('01',repeat=m+1))
            d=model([tuple(x for x in actions if r.randrange(2)) for i in range(n)],
                    [r.sample(universe,r.randrange(1,min(len(universe),6)+1)) for i in range(n)],actions=actions)
            self.check_oracle(d)
    def test_invalid_inputs(self):
        d=model([('a',),('b',)],[[('s','0')],[('s','1')]])
        for key in ('actions','features','worlds'):
            bad=copy.deepcopy(d);bad.pop(key)
            with self.subTest(key=key),self.assertRaises(ValueError):solve(bad)
        for key,value in [('id','w1'),('acceptable_actions',['missing']),('records',[]),('records',[['s']]),('records',[['s',1]])]:
            bad=copy.deepcopy(d);bad['worlds'][0][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):solve(bad)
    def test_search_limit(self):
        d=model([('a',)],[[('s',)]],features=[str(i) for i in range(13)])
        with self.assertRaises(SearchLimit):solve(d)
    def test_cli_exit_codes(self):
        script=ROOT/'scripts/alias_design.py'
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'input.json'
            for d,code,status in [(model([('a',)],[[('s',)]]),0,'FIXED_DESIGN_FOUND'),(model([()],[[('s',)]]),0,'NO_FIXED_DESIGN_IN_DECLARED_CLASS'),({},2,'INVALID_INPUT'),(model([('a',)],[[('s',)]],features=[str(i) for i in range(13)]),2,'SEARCH_LIMIT')]:
                p.write_text(json.dumps(d))
                run=subprocess.run([sys.executable,'-B',str(script),str(p)],capture_output=True,text=True,timeout=10)
                self.assertEqual(run.returncode,code);self.assertEqual(json.loads(run.stdout)['status'],status)

if __name__=='__main__':unittest.main()
