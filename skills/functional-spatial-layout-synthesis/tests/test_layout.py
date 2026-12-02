import unittest,sys,pathlib,json,random,itertools
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from layout import run

def example(n):return json.loads((pathlib.Path(__file__).resolve().parents[1]/'examples'/n).read_text())
class LayoutTests(unittest.TestCase):
 def test_workstations(self):
  r=run(example('workstations.json'));self.assertEqual(r['objective'],30);self.assertEqual(r['feasible_layouts'],2);self.assertEqual(r['placements']['station']['origin'],[1,1])
 def test_narrow(self):self.assertEqual(run(example('wide-passage.json'))['status'],'NO_FEASIBLE_OFFERED_LAYOUT')
 def test_clear(self):
  r=run(example('wide-clear.json'));self.assertEqual(r['objective'],9);self.assertEqual(len(r['routes'][0]['anchors']),10)
 def test_zero_weight_obligation(self):
  d=example('wide-passage.json');d['routes'][0][2]=0;self.assertEqual(run(d)['status'],'NO_FEASIBLE_OFFERED_LAYOUT')
 def test_bad_port(self):
  d=example('workstations.json');d['objects'][0]['placements'][0]['port']=[2,4]
  with self.assertRaises(ValueError):run(d)
 def test_bad_footprint(self):
  d=example('wide-passage.json');d['footprint']=0
  with self.assertRaises(ValueError):run(d)
 def test_overlap_objects(self):
  d=example('workstations.json');d['objects']=[{'name':'x','placements':[{'origin':[1,1],'size':[1,1],'port':[0,1]}]},{'name':'y','placements':[{'origin':[1,1],'size':[1,1],'port':[1,0]}]}];d['routes']=[['x','y',1]];self.assertEqual(run(d)['status'],'NO_FEASIBLE_OFFERED_LAYOUT')
 def test_generated_independent_graph_distance(self):
  rng=random.Random(120)
  for _ in range(60):
   k=rng.choice([1,2]);W=5;H=5;left=(0,0);right=(W-k,H-k);fp=lambda p:{(p[0]+i,p[1]+j) for i in range(k) for j in range(k)}
   cells={(i,j) for i in range(W) for j in range(H)};obs={p for p in cells-fp(left)-fp(right) if rng.random()<.25};valid={p for p in cells if fp(p)<=cells-obs};D={left:0}
   # synchronous Bellman relaxation rather than BFS
   for _ in valid:
    old=D.copy()
    for a in valid:
     for b in old:
      if abs(a[0]-b[0])+abs(a[1]-b[1])==1:D[a]=min(D.get(a,999),old[b]+1)
   r=run({'size':[W,H],'footprint':k,'obstacles':list(map(list,obs)),'fixed_ports':{'a':list(left),'b':list(right)},'objects':[],'routes':[['a','b',1]]});self.assertEqual(r.get('objective'),D.get(right))
if __name__=='__main__':unittest.main()
