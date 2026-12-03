import copy, json, sys, unittest
from pathlib import Path
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from contrast_pairs import analyze
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/independent-contrasts.json').read_text())
class ContrastPairs(unittest.TestCase):
    def test_joint_independence(self):
        r=analyze(EX);self.assertEqual(r['status'],'OPTIMAL_IN_MODEL');self.assertEqual(r['planned_count'],2);self.assertEqual(set(r['planned_rows']),{'d','e'})
    def test_marginal_feasible_joint_infeasible(self):
        x=copy.deepcopy(EX);x['rows']=x['rows'][:3];r=analyze(x);self.assertEqual(r['status'],'INFEASIBLE_IN_MODEL');self.assertIn([1,0],r['coverage_profiles']);self.assertIn([0,1],r['coverage_profiles']);self.assertNotIn([1,1],r['coverage_profiles'])
    def test_shared_ancestry_across_pairs_rejected(self):
        x=copy.deepcopy(EX);x['rows'][4]['groups'].append('g1');self.assertEqual(analyze(x)['status'],'INFEASIBLE_IN_MODEL')
    def test_zero_quotas(self):
        x=copy.deepcopy(EX);x['quotas']=dict.fromkeys(x['quotas'],0);self.assertEqual(analyze(x)['planned_count'],0)
    def test_against_direct_pairs(self):
        for n in range(3,6):
            x=copy.deepcopy(EX);x['rows']=x['rows'][:n];rows=x['rows'];t=[];u=[]
            for a,b in combinations(rows,2):
                if a['target']!=b['target'] and a['nuisance']==b['nuisance']:t.append((a,b))
                if a['target']==b['target'] and a['nuisance']!=b['nuisance']:u.append((a,b))
            costs=[sum(z['kind']=='planned' for z in p+q) for p in t for q in u if not {g for z in p for g in z['groups']}&{g for z in q for g in z['groups']}]
            self.assertEqual(analyze(x).get('planned_count'),min(costs) if costs else None)
    def test_duplicate_id(self):
        x=copy.deepcopy(EX);x['rows'].append(x['rows'][0]);self.assertRaises(ValueError,analyze,x)
