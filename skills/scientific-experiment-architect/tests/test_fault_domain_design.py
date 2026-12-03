import copy, itertools, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from fault_domain_design import analyze
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/fault-domains.json').read_text())
class FaultDomains(unittest.TestCase):
    def test_independent_domains_required(self):
        r=analyze(EX);self.assertEqual(r['status'],'OPTIMAL_IN_MODEL');self.assertEqual(r['effort'],4);self.assertEqual(r['minimum_domain_distance'],3)
    def test_shared_domain_collision(self):
        x=copy.deepcopy(EX);x['probes']=x['probes'][:3]
        for w in x['worlds']:w['readings'].pop('d')
        r=analyze(x);self.assertEqual(r['status'],'NO_FEASIBLE_DESIGN');z=r['collision'];self.assertLessEqual(len(z['left_corrupted_domains']),1);self.assertLessEqual(len(z['right_corrupted_domains']),1)
        for side in ('left','right'):
            w=next(w for w in x['worlds'] if w['id']==z[side]);bad={p['domain'] for p in x['probes'] if p['id'] in z['transcript'] and z['transcript'][p['id']]!=w['readings'][p['id']]};self.assertEqual(bad,set(z[side+'_corrupted_domains']))
    def test_budget_obstruction(self):
        x=copy.deepcopy(EX);x['budget']=3;self.assertEqual(analyze(x)['status'],'NO_FEASIBLE_DESIGN')
    def test_same_target_not_required(self):
        x=copy.deepcopy(EX);x['worlds'][1]['target']='A';r=analyze(x);self.assertEqual(r['selected'],[]);self.assertEqual(r['effort'],0)
    def test_exact_against_enumeration(self):
        for vals in itertools.product('01',repeat=4):
            x=copy.deepcopy(EX);x['worlds'][1]['readings']=dict(zip('abcd',vals));best=[]
            for k in range(5):
                for S in itertools.combinations(x['probes'],k):
                    cost=sum(p['effort'] for p in S);d=len({p['domain'] for p in S if x['worlds'][0]['readings'][p['id']]!=x['worlds'][1]['readings'][p['id']]})
                    if cost<=x['budget'] and d>=3:best.append(cost)
            r=analyze(x);self.assertEqual(r.get('effort'),min(best) if best else None)
    def test_reject_incomplete_readings(self):
        x=copy.deepcopy(EX);del x['worlds'][1]['readings']['a'];self.assertRaises(ValueError,analyze,x)
