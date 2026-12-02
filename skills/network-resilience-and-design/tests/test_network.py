import unittest,sys,json,random,itertools
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from network import solve,maxflow

def example(name='two-paths'):return json.loads((ROOT/'examples'/f'{name}.json').read_text())
def cuts(n,edges,c,s,t):
    return min(sum(v for (i,j),v in zip(edges,c) if i in U and j not in U) for bits in itertools.product([0,1],repeat=n) if bits[s] and not bits[t] for U in [{i for i,b in enumerate(bits) if b}])
def independent(d,subset,failed):
    e=d['edges'];v=[F(0) if x['id'] in failed else F(x['capacity'])+sum(F(d['upgrades'][k].get(x['id'],0)) for k in subset) for x in e]
    return cuts(d['nodes'],[(x['u'],x['v']) for x in e],v,d['source'],d['sink'])
class TestNetwork(unittest.TestCase):
    def test_two_paths(self):
        o=solve(example());self.assertEqual(o['baseline']['worst_flow'],2);self.assertEqual(o['best']['worst_flow'],3);self.assertEqual(o['minimum_count_target_witness']['upgrades'],['A','B'])
    def test_insufficient(self):self.assertEqual(solve(example('insufficient-budget'))['status'],'TARGET_INFEASIBLE_WITHIN_MENU')
    def test_zero_upgrades(self):
        d=example();d['upgrades']={};d['max_upgrades']=0;d['target']=2;self.assertEqual(solve(d)['minimum_count_target_witness']['upgrades'],[])
    def test_parallel_antiparallel(self):
        r=maxflow(2,[(0,1),(1,0),(0,1)],[F(1,2),F(4),F(2,3)],0,1);self.assertEqual(r['flow_value'],F(7,6));self.assertEqual(r['flow'],[F(1,2),0,F(2,3)])
    def test_disconnected(self):self.assertEqual(maxflow(3,[(0,1)],[F(1)],0,2)['flow_value'],0)
    def test_all_cuts(self):
        rng=random.Random(1302)
        for _ in range(100):
            n=rng.randrange(2,7);e=[tuple(rng.sample(range(n),2)) for _ in range(rng.randrange(1,12))];c=[F(rng.randrange(8),rng.randrange(1,4)) for _ in e]
            r=maxflow(n,e,c,0,n-1);self.assertEqual(r['flow_value'],cuts(n,e,c,0,n-1));self.assertEqual(r['cut_capacity'],r['flow_value'])
    def test_common_design_enumeration(self):
        rng=random.Random(1303)
        for _ in range(40):
            d=example();d['target']=rng.randrange(5);d['max_upgrades']=rng.randrange(3)
            for x in d['edges']:x['capacity']=rng.randrange(4)
            for x in d['upgrades'].values():
                for k in x:x[k]=rng.randrange(1,4)
            points=[(min(independent(d,S,f) for f in d['scenarios'].values()),len(S)) for k in range(d['max_upgrades']+1) for S in itertools.combinations(d['upgrades'],k)]
            o=solve(d);self.assertEqual(o['best']['worst_flow'],max(x[0] for x in points));hit=[k for v,k in points if v>=d['target']];self.assertEqual(len(o['minimum_count_target_witness']['upgrades']) if hit else o['minimum_count_target_witness'],min(hit) if hit else None)
    def test_limit(self):
        d=example();d['upgrades']={str(i):{'sa':1} for i in range(12)};d['max_upgrades']=12;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_failed_upgrade_zero(self):
        d=example();d['scenarios']={'all':['sa','sb']};self.assertEqual(solve(d)['best']['worst_flow'],0)
    def test_validation(self):
        for c in ['loop','negative','unknown','duplicate','bool','empty']:
            d=example()
            if c=='loop':d['edges'][0]['v']=0
            if c=='negative':d['edges'][0]['capacity']=-1
            if c=='unknown':d['scenarios']['loss_A']=['wrong']
            if c=='duplicate':d['edges'][1]['id']='sa'
            if c=='bool':d['max_upgrades']=True
            if c=='empty':d['scenarios']={}
            with self.assertRaises(ValueError,msg=c):solve(d)
if __name__=='__main__':unittest.main()
