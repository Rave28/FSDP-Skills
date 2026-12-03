import unittest, sys, json, random, copy, itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from maintenance import solve
P=Path(__file__).resolve().parents[1]
def example():return json.loads((P/'examples/inspection-crew.json').read_text())
def reference(d):
    # Enumerate entire observation-contingent policies, with separate direct set accounting.
    a=d['assets']; ids=[x['id'] for x in a]; allsets=[set(i for i,b in zip(ids,bits) if b) for bits in itertools.product([0,1],repeat=len(a))]; out={}
    for ins in [dict(id='none',cost=0,resources=[0]*len(d['capacity']),reports={w['id']:{'x':1} for w in d['worlds']})]+d['inspections']:
        reports=sorted({r for t in ins['reports'].values() for r,v in t.items() if F(v)});best=None
        for policy in itertools.product(allsets,repeat=len(reports)):
            mapping=dict(zip(reports,policy));obj=F(ins['cost']);ok=True
            for w in d['worlds']:
                for r,p in ins['reports'][w['id']].items():
                    if not F(p):continue
                    chosen=mapping[r]; repair=[x for x in a if x['id'] in chosen]; rem=set(w['unrepaired_failures'])-chosen
                    if any(F(ins['resources'][j])+sum(F(x['repair_resources'][j]) for x in repair)>F(c) for j,c in enumerate(d['capacity'])) or len(rem)>d.get('max_failed',len(a)):ok=False;break
                    loss=sum(F(x['failure_loss']) for x in a if x['id'] in rem)+F(d.get('system_loss',0))*(len(rem)>=d.get('system_threshold',len(a)));obj+=F(w['probability'])*F(p)*(sum(F(x['repair_cost']) for x in repair)+loss)
                if not ok:break
            if ok:best=obj if best is None else min(best,obj)
        out[ins['id']]=best
    return out
class MaintenanceTests(unittest.TestCase):
    def test_shared_crew(self):
        r=solve(example());self.assertEqual({x['id']:x['expected_total'] for x in r['plans']},{'none':6,'shared_crew':10,'separate_sensor':F(7,2),'perfect_sensor':1});self.assertEqual(r['best_inspection'],'perfect_sensor')
    def test_hard_limit(self):
        d=example();d['max_failed']=0;r=solve(d);self.assertFalse(r['plans'][0]['feasible']);self.assertFalse(r['plans'][2]['feasible']);self.assertEqual(r['best_inspection'],'perfect_sensor')
    def test_infeasible(self):
        d=example();d['max_failed']=0;d['capacity']=[0,1];self.assertEqual(solve(d)['status'],'INFEASIBLE_IN_DECLARED_MENU')
    def test_overcapacity(self):
        d=example();d['inspections'][0]['resources']=[2,0];self.assertEqual(solve(d)['plans'][1]['reason'],'INSPECTION_EXCEEDS_CAPACITY')
    def test_posterior(self):
        r=solve(example())['plans'][2]['policy'][0];self.assertEqual(r['posterior'],{'a':F(3,4),'b':F(1,4)});self.assertEqual(r['conditional_expected_outage_loss'],F(5,2))
    def test_dependence(self):
        d=example();d['inspections']=[];d['capacity']=[0,0];d['system_loss']=20;d['system_threshold']=2
        a=solve(d)['expected_optimum'];d['worlds'][0]['unrepaired_failures']=[];d['worlds'][1]['unrepaired_failures']=['A','B'];b=solve(d)['expected_optimum'];self.assertEqual((a,b),(10,20))
    def test_no_failures(self):
        d=example();d['worlds'][0]['unrepaired_failures']=[];d['worlds'][1]['unrepaired_failures']=[];self.assertEqual(solve(d)['expected_optimum'],0)
    def test_invalid(self):
        variants=[]
        d=example();d['worlds'][0]['probability']='1/3';variants.append(d)
        d=example();d['inspections'][0]['reports']['a']['a']='1/2';variants.append(d)
        d=example();d['assets'][0]['repair_cost']=True;variants.append(d)
        d=example();d['worlds'][0]['unrepaired_failures']=['A','A'];variants.append(d)
        d=example();d['inspections'][0]['id']='none';variants.append(d)
        for d in variants:
            with self.assertRaises(ValueError):solve(d)
    def test_generated_policy_enum(self):
        rng=random.Random(300)
        for _ in range(60):
            d=example();d['capacity']=[rng.randrange(3),rng.randrange(3)];d['system_loss']=rng.randrange(6);d['system_threshold']=rng.randint(1,2);d['max_failed']=rng.randrange(3)
            for a in d['assets']:a['repair_cost']=rng.randrange(4);a['failure_loss']=rng.randrange(8)
            for w in d['worlds']:w['unrepaired_failures']=[x for x in ['A','B'] if rng.randrange(2)]
            r=solve(d);self.assertEqual({p['id']:p['expected_total'] if p['feasible'] else None for p in r['plans']},reference(d))
    def test_production_coupling(self):
        d=json.loads((P/'examples/production-coupled.json').read_text());r=solve(d);self.assertEqual(r['expected_optimum'],1);self.assertEqual(r['plans'][0]['policy'][0]['repair'],['B']);self.assertEqual(r['plans'][0]['expected_total'],2);self.assertEqual(r['plans'][1]['expected_total'],3)
    def test_residual_table_rejects_missing_and_double_count(self):
        d=json.loads((P/'examples/production-coupled.json').read_text());del d['residual_loss']['A,B']
        with self.assertRaises(ValueError):solve(d)
        d=json.loads((P/'examples/production-coupled.json').read_text());d['assets'][0]['failure_loss']=1
        with self.assertRaises(ValueError):solve(d)
    def test_residual_table_baseline(self):
        d=json.loads((P/'examples/production-coupled.json').read_text());d['residual_loss']['']=1
        with self.assertRaises(ValueError):solve(d)
if __name__=='__main__':unittest.main()
