import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from graph_worlds import run

class TestWorlds(unittest.TestCase):
 def model(self):
  return {"arguments":["a","b"],"target":"a","semantics":"preferred","worlds":{"one":[],"two":[["b","a"]],"three":[["a","b"],["b","a"]]},"observations":{"x":{"one":"0","two":"1","three":"1"},"y":{"one":"0","two":"0","three":"1"}}}
 def test_joint_minimum(self):
  z=run(self.model());self.assertEqual(z['minimum_observations'],2);self.assertEqual(z['worlds']['three']['verdict'],'CREDULOUS_ONLY')
 def test_impossible(self):
  d=self.model();d['observations']={};z=run(d);self.assertEqual(z['status'],'UNRESOLVED_IN_MENU');self.assertTrue(z['unresolved_pairs'])
 def test_nonvacuity(self):
  d=self.model();d['semantics']='stable';d['worlds']={'one':[['a','a'],['b','b']]};d['observations']={};z=run(d);self.assertEqual(z['worlds']['one']['verdict'],'NO_EXTENSIONS');self.assertFalse(z['robust_skeptical'])
 def test_already_identified(self):
  d=self.model();d['worlds']={'one':[], 'two':[['a','b']]};d['observations']={};self.assertEqual(run(d)['minimum_observations'],0)
 def test_missing_readout(self):
  d=self.model();del d['observations']['x']['one'];self.assertRaises(ValueError,run,d)
 def test_reference_all_two_node_graphs(self):
  import itertools
  pairs=list(itertools.product(['a','b'],repeat=2));worlds={str(mask):[list(p) for i,p in enumerate(pairs) if mask>>i&1] for mask in range(16)}
  for sem in ['grounded','preferred','complete','stable']:
   z=run({'arguments':['a','b'],'target':'a','semantics':sem,'worlds':worlds,'observations':{}})
   for name,edges in worlds.items():
    E=set(map(tuple,edges));N={'a','b'};ss=[set(),{'a'},{'b'},N];cf=[s for s in ss if not any(x in s and y in s for x,y in E)]
    defend=lambda s:{x for x in N if all(any((v,y) in E for v in s) for y,w in E if w==x)}
    ad=[s for s in cf if s<=defend(s)];co=[s for s in ad if s==defend(s)]
    ext={'grounded':[min(co,key=len)],'preferred':[s for s in ad if not any(s<t for t in ad)],'complete':co,'stable':[s for s in cf if all(any((v,y) in E for v in s) for y in N-s)]}[sem]
    exp='NO_EXTENSIONS' if not ext else 'SKEPTICAL' if all('a' in s for s in ext) else 'CREDULOUS_ONLY' if any('a' in s for s in ext) else 'REJECTED'
    self.assertEqual(z['worlds'][name]['verdict'],exp)

if __name__=="__main__": unittest.main()
