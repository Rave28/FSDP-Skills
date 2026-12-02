import json,random,sys,unittest
from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from topology import solve,complex_from,analyze,apply
E=Path(__file__).resolve().parents[1]/'examples'
def example(n):return json.loads((E/n).read_text())
def betti(o):return [d['betti'] for d in o['dimensions']]
def gf2_rank(rows):
 # Independent row-oriented elimination; not the bit-column routine.
 if not rows:return 0
 rows=[r[:] for r in rows];n=len(rows[0]);rank=0
 for j in range(n):
  i=next((i for i in range(rank,len(rows)) if rows[i][j]),None)
  if i is None:continue
  rows[i],rows[rank]=rows[rank],rows[i]
  for k in range(rank+1,len(rows)):
   if rows[k][j]:rows[k]=[a^b for a,b in zip(rows[k],rows[rank])]
  rank+=1
 return rank
class TestTopology(unittest.TestCase):
 def test_triangle(self):
  o=solve(example('filled-cycle.json'));self.assertEqual(o['source'][1]['betti'],1);self.assertEqual(o['target'][1]['betti'],0);self.assertEqual(o['induced_map'][1]['kernel_generators'][0]['filling_chain_in_target'],[['a','b','c']])
 def test_surface(self):self.assertEqual(betti(solve(example('tetrahedron-surface.json'))),[1,0,1,0])
 def test_filled_tetra(self):self.assertEqual(betti(solve({'mode':'homology','facets':[['a','b','c','d']]})),[1,0,0,0])
 def test_empty(self):self.assertEqual(betti(solve({'mode':'homology','facets':[]})),[0,0,0,0])
 def test_disconnected(self):self.assertEqual(betti(solve({'mode':'homology','facets':[['a','b'],['c']]})),[2,0,0,0])
 def test_cycle_survives(self):
  d=example('filled-cycle.json');d['target_facets']=d['source_facets']+[['c','d']];self.assertEqual(solve(d)['induced_map'][1]['image_rank'],1)
 def test_merging_components(self):
  d={'mode':'inclusion','source_facets':[['a'],['b']],'target_facets':[['a','b']]};o=solve(d)['induced_map'][0];self.assertEqual(o['kernel_dimension'],1);self.assertEqual(o['kernel_generators'][0]['filling_chain_in_target'],[['a','b']])
 def test_bad_inclusion(self):
  d=example('filled-cycle.json');d['target_facets']=[['a']]
  with self.assertRaises(ValueError):solve(d)
 def test_affine(self):
  o=solve(example('affine.json'));self.assertEqual(o['map_determinant'],-6);self.assertEqual(o['mapped_signed_volume'],-6);self.assertEqual(o['orientation'],'REVERSED')
 def test_singular(self):
  d=example('affine.json');d['linear_map']=[[1,0],[0,0]];self.assertEqual(solve(d)['orientation'],'DEGENERATE')
 def test_duplicate_vertex(self):
  with self.assertRaises(ValueError):solve({'mode':'homology','facets':[['a','a']]})
 def test_facet_order_invariance(self):
  d=example('tetrahedron-surface.json');o=solve(d);d['facets']=[x[::-1] for x in d['facets'][::-1]];self.assertEqual(solve(d),o)
 def test_generated_ranks(self):
  rng=random.Random(5002); labels=list('abcdef');faces=list(combinations(labels,3))+list(combinations(labels,2))
  for _ in range(80):
   facets=[list(f) for f in rng.sample(faces,rng.randint(0,10))]; K=complex_from(facets);_,_,o=analyze(K);rank=[0]
   for k in range(1,4):rank.append(gf2_rank([[int(set(f)<=set(g)) for g in K[k]] for f in K[k-1]]))
   rank.append(0);self.assertEqual([v['betti'] for v in o],[len(K[k])-rank[k]-rank[k+1] for k in range(4)]);self.assertEqual(sum((-1)**k*len(K[k]) for k in range(4)),sum((-1)**k*o[k]['betti'] for k in range(4)))
 def test_dual_witness(self):
  o=solve(example('tetrahedron-surface.json'));g=o['dimensions'][2]['generators'][0];self.assertEqual(len({tuple(x) for x in g['cycle']} & {tuple(x) for x in g['dual_cocycle']})%2,1)
if __name__=='__main__':unittest.main()
