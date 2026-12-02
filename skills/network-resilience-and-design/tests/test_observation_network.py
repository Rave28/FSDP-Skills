import json,sys,unittest,random,itertools,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from observation_network import solve

def fixture():return json.loads((ROOT/'examples/outage-observation.json').read_text())
class TestObservation(unittest.TestCase):
    def test_information_gap(self):
        r=solve(fixture());self.assertEqual(r['partial']['baseline']['worst_flow'],0);self.assertEqual(r['full']['baseline']['worst_flow'],2);self.assertEqual(r['partial']['minimum_count_target_witness']['upgrades'],['direct_path']);self.assertEqual(r['full']['minimum_count_target_witness']['upgrades'],[])
    def test_fine_partition(self):
        d=fixture();d['observation']={s:s for s in d['scenarios']};r=solve(d);self.assertEqual(r['partial']['best']['worst_flow'],r['full']['best']['worst_flow']);self.assertEqual(r['partial']['minimum_count_target_witness']['upgrades'],[])
    def test_no_budget(self):
        d=fixture();d['max_upgrades']=0;r=solve(d);self.assertEqual(r['partial']['status'],'TARGET_INFEASIBLE_WITHIN_MENU');self.assertEqual(r['full']['status'],'TARGET_ATTAINABLE')
    def test_missing_observation(self):
        d=fixture();d['observation'].pop('loss_A')
        with self.assertRaises(ValueError):solve(d)
    def test_cut_oracle(self):
        rng=random.Random(123)
        for _ in range(60):
            d=fixture();d['max_upgrades']=0
            for e in d['edges']:e['capacity']=rng.randrange(4)
            r=solve(d);bad=set().union(*map(set,d['scenarios'].values()));edges=d['edges'];vals=[]
            for mask in range(1<<d['nodes']):
                if not mask&1 or mask&(1<<3):continue
                vals.append(sum(e['capacity'] for e in edges if e['id'] not in bad and mask>>e['u']&1 and not mask>>e['v']&1))
            self.assertEqual(r['partial']['best']['worst_flow'],min(vals));self.assertLessEqual(r['partial']['best']['worst_flow'],r['full']['best']['worst_flow'])
