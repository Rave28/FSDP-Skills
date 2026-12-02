import json,sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import repair_cuts as r
class TestPreserved(unittest.TestCase):
    def load(self,n):return json.loads((ROOT/'examples'/n).read_text())
    def test_all_original_network_examples(self):
        for p in sorted((ROOT/'examples').glob('*.json')):
            d=json.loads(p.read_text())
            if not isinstance(d,dict) or 'nodes' not in d:continue
            x=r.solve(d);self.assertTrue(r.verify(d,x),p.name)
            y=copy.deepcopy(x);y['model_sha256']='0'*64;self.assertFalse(r.verify(d,y))
    def test_original_chain(self):
        x=r.solve(self.load('chain.json'));self.assertEqual(x['objective'],2)
    def test_original_forbidden(self):
        self.assertEqual(r.solve(self.load('chain-forbidden.json'))['status'],'INFEASIBLE_IN_MODEL')
    def test_original_dual_blocks(self):
        p=self.load('two-triangles.json');x=r.solve(p);self.assertEqual(x['objective'],4);self.assertEqual(r.dual_bound(p,self.load('triangle-dual.json')),3);self.assertEqual(r.block_dual_bound(p,self.load('triangle-block-dual.json')),4)
