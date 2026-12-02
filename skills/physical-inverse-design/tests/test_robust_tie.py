import unittest, sys, json, copy
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from robust_tie import run, evaluate, parallel_survival

def edge(id,u,v,lo,hi,cap): return dict(id=id,u=u,v=v,lo=lo,hi=hi,cap=cap)
def fixture():
    edges=[edge('sa','s','a',1,1,1),edge('sb','s','b',1,1,1),edge('at','a','t',1,1,'3/4'),edge('bt','b','t',1,1,'3/4')]
    def c(name,es):return dict(id=name,edges=es,injections=[1,0,0,-1],drops=[dict(id='terminal',u='s',v='t',lo=0,hi='7/4')])
    cases=[c('nominal',edges)]
    for id in ['sa','sb']:
        es=[copy.deepcopy(e) for e in edges if e['id']!=id]
        for e in es:
            if e['id'] in ('at','bt'):e['hi']='6/5'
        cases.append(c('declared_'+id+'_unavailable',es))
    return dict(mode='tie',nodes=['s','a','b','t'],tie=dict(id='ab',u='a',v='b',lo=0,hi=4,cap='2/5'),scenarios=cases)
class TestTie(unittest.TestCase):
    def test_sharp_interval(self):
        r=run(fixture());self.assertEqual(r['status'],'FEASIBLE_IN_MODEL');self.assertEqual(r['interval'],['2/3','3/2']);self.assertEqual(r['corner_count'],9)
    def test_nominal_neutral(self): self.assertEqual(run(fixture())['neutral_scenarios'],['nominal'])
    def test_endpoint_witnesses(self):
        d=fixture()
        for g in [F(2,3),F(1),F(3,2)]:self.assertTrue(evaluate(d,g)['safe_all_corners'])
    def test_outside(self):
        for g in [F(1,2),F(2)]:self.assertFalse(evaluate(fixture(),g)['safe_all_corners'])
    def test_empty_interval(self):
        d=fixture();d['tie']['cap']='1/5';self.assertEqual(run(d)['status'],'INFEASIBLE_IN_MODEL')
    def test_zero_flux_neutral(self):
        d=fixture();d['scenarios']=d['scenarios'][:1];d['tie']['cap']=0;self.assertEqual(run(d)['interval'],['0','4'])
    def test_disconnected_rejected(self):
        d=fixture();d['scenarios'][0]['edges']=d['scenarios'][0]['edges'][:1];self.assertRaises(ValueError,run,d)
    def test_bad_balance(self):
        d=fixture();d['scenarios'][0]['injections']=[1,0,0,0];self.assertRaises(ValueError,run,d)
    def test_float_rejected(self):
        d=fixture();d['tie']['cap']=.4;self.assertRaises(ValueError,run,d)
    def test_duplicate_identity(self):
        d=fixture();d['scenarios'][0]['edges'][0]['id']='ab';self.assertRaises(ValueError,run,d)
    def test_negative_bounds(self):
        d=fixture();d['tie']['lo']=-1;self.assertRaises(ValueError,run,d)
    def test_drop_bounds(self):
        d=fixture();d['scenarios'][0]['drops'][0]['lo']=2;self.assertRaises(ValueError,run,d)
    def test_scenario_reversal(self):
        d=fixture();d['scenarios'].reverse();self.assertEqual(run(d)['interval'],['2/3','3/2'])
    def test_parallel_core(self):
        r=parallel_survival([F(1),F(2),F(1)],[F(1,5),F(1),F(1)],F(1));self.assertEqual(r['survivors'],[1,2]);self.assertEqual(r['critical_load'],F(3,2))
    def test_parallel_exact_boundary(self):
        self.assertEqual(parallel_survival([F(1),F(1)],[F(1),F(1)],F(2))['survivors'],[0,1])
    def test_parallel_invalid(self): self.assertRaises(ValueError,parallel_survival,[F(0)],[F(1)],F(1))
if __name__=='__main__':unittest.main()
