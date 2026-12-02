import json,sys,unittest,itertools,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import phased_habitat as p
ROOT=Path(__file__).resolve().parents[1]
class TestHabitat(unittest.TestCase):
 def load(self,n='stepping-refuges'):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
 def test_phased(self):
  r=p.solve(self.load());self.assertEqual(r['offered_designs'],16);self.assertEqual(r['robust_feasible'],9);self.assertEqual(len(r['pareto_front']),1);a=r['pareto_front'][0];self.assertEqual(a['equal_vector_count'],2);self.assertEqual(a['witness']['terminal_worst_totals'],['7','7']);self.assertEqual(a['witness']['starts']['B'],0);self.assertEqual(a['witness']['starts']['C'],2)
 def test_total_not_connectivity(self):
  r=p.solve(self.load())['checked_schedule'];self.assertFalse(r['feasible']);self.assertTrue(all(x['reason']=='connected' for x in r['violations']));self.assertEqual(r['paths']['nominal'][0]['total'],['2','2']);self.assertEqual(r['paths']['nominal'][0]['largest_connected'],['1','1'])
 def test_tradeoff(self):
  r=p.solve(self.load('one-season-tradeoff'));self.assertEqual(r['robust_feasible'],3);self.assertEqual({tuple(x['witness']['terminal_worst_totals']) for x in r['pareto_front']},{('6','5'),('5','6')})
 def test_protected(self):
  d=self.load();d['patches'][0]['starts']=[None,0];self.assertRaises(ValueError,p.solve,d)
 def test_missing_durations(self):
  d=self.load();del d['scenarios'][0]['durations']['C'];self.assertRaises(ValueError,p.solve,d)
 def test_graph_recount(self):
  rng=random.Random(16)
  for n in range(1,8):
   for _ in range(30):
    v=[rng.randrange(4) for i in range(n)];adj=[set() for _ in v]
    for i,j in itertools.combinations(range(n),2):
     if rng.randrange(2):adj[i].add(j);adj[j].add(i)
    # Independent connectivity through repeated closure for every positive seed.
    candidates=[0]
    for i,a in enumerate(v):
     if not a:continue
     seen={i}
     while True:
      nxt=seen|{j for k in seen for j in adj[k] if v[j]>0}
      if nxt==seen:break
      seen=nxt
     candidates.append(sum(v[j] for j in seen))
    self.assertEqual(p.largest(v,adj),max(candidates))
