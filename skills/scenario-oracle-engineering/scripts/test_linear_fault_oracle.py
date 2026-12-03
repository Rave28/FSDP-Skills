"""Exact contract tests; no source-project replay or external execution."""
import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from random import Random
from linear_fault_oracle import analyze, InputError

I = [[1,0],[0,1]]
Z = [[0,0],[0,0]]
P = [[1,0],[0,0]]

def model(stages, target=None, pairs=False, basis=I, readout=I):
    return dict(stages=stages,input_basis=basis,readout=readout,
                target=I if target is None else target,check_cross_stage_pairs=pairs)

def stage(name, nominal, faults):
    return dict(id=name,nominal=nominal,faults=faults)

def fault(name, D): return dict(id=name,delta=D)
def rankone(name,u,v): return dict(id=name,left=u,right=v)

def product(a,b):
    return [[sum(F(x)*F(y) for x,y in zip(row,col)) for col in zip(*b)] for row in a]

def plus(a,b): return [[F(x)+F(y) for x,y in zip(r,s)] for r,s in zip(a,b)]
def minus(a,b): return [[F(x)-F(y) for x,y in zip(r,s)] for r,s in zip(a,b)]
def delta(f):
    return f['delta'] if 'delta' in f else [[F(x)*F(y) for y in f['right']] for x in f['left']]
def exact_output(m, faults):
    result=m['input_basis']
    for st in m['stages']:
        a=st['nominal']
        for f in st['faults']:
            if f['id'] in faults: a=plus(a,delta(f))
        result=product(a,result)
    return product(m['readout'],result)

def rational_matrix(a): return [[F(x) for x in row] for row in a]

class FaultOracleTests(unittest.TestCase):
    def test_joint_only_fault(self):
        m=model([stage('one',P,[rankone('a',[0,1],[0,1])]),
                 stage('two',P,[rankone('b',[0,1],[0,1])])],P,True)
        r=analyze(m)
        self.assertEqual(r['status'],'SINGLE_STAGE_ROBUST')
        self.assertEqual([s['rank_one_reason'] for s in r['singles']],['SUFFIX_ANNIHILATED','PREFIX_ANNIHILATED'])
        p=r['cross_stage_pairs'][0]
        self.assertTrue(p['joint_only_visible']);self.assertEqual(p['effect'],[['0','0'],['0','1']])
        self.assertEqual(p['witness']['parameters'],['0','1'])
    def test_whole_group_cancellation_and_common_probe(self):
        m=model([stage('s',I,[fault('a',[[0,1],[0,0]]),fault('b',[[1,-1],[0,0]]),fault('c',[[-1,0],[0,0]])])])
        r=analyze(m)
        self.assertEqual(r['status'],'SINGLE_STAGE_COUNTEREXAMPLE')
        self.assertTrue(r['groups'][0]['whole_group_invariant'])
        self.assertFalse(r['groups'][0]['all_subsets_invariant'])
        z=list(map(F,r['common_single_probe']['parameters']))
        self.assertEqual(len(r['common_single_probe']['effects']),3)
        self.assertTrue(all(0<=x<=1 for x in z))
        for f in r['singles']:
            self.assertTrue(any(sum(F(x)*v for x,v in zip(row,z)) for row in f['effect']))
    def test_restricted_target_masks_real_change(self):
        m=model([stage('s',I,[rankone('a',[0,1],[1,0])])],[[1]],basis=[[1],[0]],readout=[[1,0]])
        r=analyze(m);self.assertEqual(r['status'],'SINGLE_STAGE_ROBUST')
        self.assertEqual(r['singles'][0]['rank_one_reason'],'SUFFIX_ANNIHILATED')
    def test_nominal_mismatch_not_robust(self):
        r=analyze(model([stage('s',P,[fault('f',Z)])]))
        self.assertEqual(r['status'],'NOMINAL_MISMATCH');self.assertFalse(r['nominal_matches_target'])
    def test_no_faults_not_vacuous_success(self):
        self.assertEqual(analyze(model([stage('s',I,[])]))['status'],'NO_DECLARED_FAULTS')
    def test_higher_rank_cancellation_is_not_rank_one(self):
        m=model([stage('s',I,[fault('f',I)])],[[0]],basis=[[1],[0]],readout=[[0,1]])
        r=analyze(m); self.assertTrue(r['singles'][0]['invariant'])
        self.assertIsNone(r['singles'][0]['rank_one_reason'])
    def test_rational_witness(self):
        m=model([stage('s',I,[rankone('f',['1/3',0],[0,'2/5'])])])
        r=analyze(m); self.assertEqual(r['singles'][0]['witness']['difference'],['2/15','0'])
    def test_exact_random_maps_and_subsets(self):
        rng=Random(721)
        for trial in range(100):
            mat=lambda: [[F(rng.randint(-2,2),rng.randint(1,3)) for _ in range(2)] for _ in range(2)]
            stages=[stage(str(i),mat(),[fault(f'{i}-{j}',mat()) for j in range(2)]) for i in range(3)]
            m=model(stages,pairs=True,basis=mat(),readout=mat());m['target']=exact_output(m,set())
            r=analyze(m); nom=exact_output(m,set())
            for f in r['singles']:
                self.assertEqual(rational_matrix(f['effect']),minus(exact_output(m,{f['id']}),nom))
            for g,st in zip(r['groups'],stages):
                fs=[f['id'] for f in st['faults']]; outcomes=[exact_output(m,set(s))==nom for k in range(1,3) for s in combinations(fs,k)]
                self.assertEqual(g['all_subsets_invariant'],all(outcomes))
                self.assertEqual(g['whole_group_invariant'],outcomes[-1])
            for p in r['cross_stage_pairs']:
                self.assertEqual(rational_matrix(p['effect']),minus(exact_output(m,set(p['ids'])),nom))
            if r['common_single_probe'] is not None:
                z=list(map(F,r['common_single_probe']['parameters']))
                for f in r['singles']:
                    if not f['invariant']: self.assertTrue(any(sum(F(x)*v for x,v in zip(row,z)) for row in f['effect']))
    def test_reject_malformed(self):
        bad=[model([stage('s',I,[fault('a',[[1,0]])])]),
             model([stage('s',I,[fault('a',I),fault('a',I)])]),
             model([stage('s',I,[rankone('a',[True,0],[1,0])])]),
             model([stage('s',I,[fault('a',[[1.0,0],[0,0]])])]),
             model([stage('s',I,[])],pairs='yes')]
        for m in bad:
            with self.assertRaises(InputError): analyze(m)
    def test_visible_pair_can_cancel(self):
        m=model([stage('s',I,[fault('a',I)]),stage('t',I,[fault('b',[[F(-1,2),0],[0,F(-1,2)]])])],pairs=True)
        r=analyze(m)
        self.assertTrue(all(not f['invariant'] for f in r['singles']))
        self.assertTrue(r['cross_stage_pairs'][0]['invariant'])
        self.assertFalse(r['cross_stage_pairs'][0]['joint_only_visible'])
    def test_cli_input_contract(self):
        tool=Path(__file__).with_name('linear_fault_oracle.py')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'input.json'
            for bad in ('{"target":0,"target":1}', '{"a":NaN}', '[]', '{'):
                p.write_text(bad)
                r=subprocess.run([sys.executable,'-B',str(tool),str(p)],capture_output=True,text=True)
                self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)['status'],'INVALID_INPUT')
            p.write_text(json.dumps(model([stage('s',I,[rankone('f',[1,0],[0,1])])])))
            r=subprocess.run([sys.executable,'-B',str(tool),str(p)],capture_output=True,text=True,check=True)
            self.assertEqual(json.loads(r.stdout)['status'],'SINGLE_STAGE_COUNTEREXAMPLE')
    def test_common_probe_in_degenerate_dimension(self):
        m=model([stage('s',I,[rankone('a',[1,0],[1,0])])],[[1],[0]],basis=[[1],[0]])
        r=analyze(m)
        self.assertEqual(r['common_single_probe']['parameters'],['1'])
        self.assertEqual(r['common_single_probe']['candidate_count_bound'],1)
    def test_pair_limit_keeps_single_result(self):
        m=model([stage('s',I,[fault(f'a{i}',Z) for i in range(33)]),stage('t',I,[])],pairs=True)
        r=analyze(m);self.assertEqual(r['status'],'SINGLE_STAGE_ROBUST');self.assertEqual(r['pair_status'],'PAIR_LIMIT');self.assertIsNone(r['cross_stage_pairs'])

if __name__=='__main__': unittest.main()
