import json,sys,unittest,random,itertools,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from joint_resources import solve

def fixture():return json.loads((ROOT/'examples/joint-resources.json').read_text())

def brute(d):
    best=None
    for mask in range(1<<len(d['actions'])):
        acts=[a for i,a in enumerate(d['actions']) if mask>>i&1];ids={a['id'] for a in acts}
        if any(set(p)<=ids for p in d.get('forbidden_pairs',[])) or any(a in ids and b not in ids for a,b in d.get('requires',[])):continue
        cost=sum(a['weight'] for a in acts)
        for opts in itertools.product(*(t['options'] for t in d['tasks'])):
            if all(sum(o['use'].get(r,0) for o in opts)<=cap+sum(a['increments'].get(r,0) for a in acts) for r,cap in d['resources'].items()):
                best=cost if best is None else min(best,cost)
    return best
class TestJoint(unittest.TestCase):
    def test_joint_failure_and_repair(self):
        d=fixture(); r=solve(d); self.assertEqual(r['objective'],1);self.assertEqual(r['selected'],['extra_teacher']);self.assertFalse(r['baseline_feasible']);self.assertEqual(len(r['assignment']),2)
    def test_no_offered_repair(self):
        d=fixture();d['actions']=[];self.assertEqual(solve(d)['status'],'INFEASIBLE_IN_MENU')
    def test_prerequisite(self):
        d=fixture();d['requires']=[['extra_teacher','extra_room']];self.assertEqual(solve(d)['objective'],2)
    def test_limit(self):
        d=fixture();d['max_transitions']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_bad_resource(self):
        d=fixture();d['tasks'][0]['options'][0]['use']['unknown']=1
        with self.assertRaises(ValueError):solve(d)
    def test_random_exhaustive(self):
        rng=random.Random(111)
        for _ in range(60):
            d={'resources':{'a':rng.randrange(3),'b':rng.randrange(3)},'tasks':[{'id':str(i),'options':[{'id':str(j),'use':{'a':rng.randrange(3),'b':rng.randrange(3)}} for j in range(2)]} for i in range(3)],'actions':[{'id':'a','weight':2,'increments':{'a':2}},{'id':'b','weight':1,'increments':{'b':2}}]}
            r=solve(d); self.assertEqual(r.get('objective'),brute(d))
            if 'objective' in r:
                acts=[a for a in d['actions'] if a['id'] in r['selected']];opts=[next(o for o in t['options'] if o['id']==r['assignment'][t['id']]) for t in d['tasks']]
                for k,v in d['resources'].items():self.assertLessEqual(sum(o['use'].get(k,0) for o in opts),v+sum(a['increments'].get(k,0) for a in acts))
